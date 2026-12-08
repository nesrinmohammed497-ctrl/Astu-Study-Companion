
import os
import uuid

from dotenv import load_dotenv
from google import genai

from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Depends
)
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from llama_index.core import (
    SimpleDirectoryReader,
    StorageContext,
    VectorStoreIndex,
    load_index_from_storage
)
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

from auth import register_user, login_user, get_user_from_token


# STEP 1: Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)


# STEP 2: Initialize FastAPI
app = FastAPI(
    title="ASTU Study Companion API",
    description="Private RAG-powered study assistant",
    version="1.0.0"
)

FRONTEND_URL = os.getenv("FRONTEND_URL", "").rstrip("/")

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:8501",
]

if FRONTEND_URL:
    ALLOWED_ORIGINS.append(FRONTEND_URL)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# STEP 3: Authentication
security = HTTPBearer(auto_error=False)


class RegisterRequest(BaseModel):
    username: str
    password: str


class LoginRequest(BaseModel):
    username: str
    password: str


class Question(BaseModel):
    question: str


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if not credentials:
        raise HTTPException(
            status_code=401,
            detail="Please log in first."
        )

    user_id = get_user_from_token(credentials.credentials)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session."
        )

    return user_id


@app.post("/register")
def register(request: RegisterRequest):

    success, message = register_user(
        request.username,
        request.password
    )

    if not success:
        raise HTTPException(
            status_code=400,
            detail=message
        )

    return {"message": message}


@app.post("/login")
def login(request: LoginRequest):

    token = login_user(
        request.username,
        request.password
    )

    if token is None:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password."
        )

    return {
        "message": "Login successful!",
        "access_token": token,
        "token_type": "bearer"
    }


@app.get("/me")
def get_me(user_id: int = Depends(get_current_user)):

    return {
        "message": "You are authenticated!",
        "user_id": user_id
    }


# STEP 4: Initialize embedding model
embed_model = HuggingFaceEmbedding(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# STEP 5: Create separate folders and indexes for each user
def get_user_paths(user_id):

    user_folder = os.path.join("users", str(user_id))

    data_folder = os.path.join(user_folder, "data")
    storage_folder = os.path.join(user_folder, "storage")

    os.makedirs(data_folder, exist_ok=True)

    return data_folder, storage_folder


def get_user_index(user_id):

    data_folder, storage_folder = get_user_paths(user_id)

    if not os.path.exists(storage_folder):
        return None

    storage_context = StorageContext.from_defaults(
        persist_dir=storage_folder
    )

    index = load_index_from_storage(
        storage_context,
        embed_model=embed_model
    )

    return index


# STEP 6: Home endpoint
@app.get("/")
def home():

    return {
        "message": "Welcome to ASTU Study Companion API!"
    }


# STEP 7: Ask questions using only the logged-in student's documents
@app.post("/ask")
def ask_question(
    data: Question,
    user_id: int = Depends(get_current_user)
):

    query = data.question.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:

        index = get_user_index(user_id)

        if index is None:
            return {
                "question": query,
                "answer": "You have not uploaded any study materials yet.",
                "sources": []
            }

        retriever = index.as_retriever(
            similarity_top_k=3
        )

        results = retriever.retrieve(query)

        if not results:
            return {
                "question": query,
                "answer": "The study materials do not contain enough information.",
                "sources": []
            }

        context = ""
        sources = []

        for i, result in enumerate(results, start=1):

            filename = result.node.metadata.get(
                "file_name",
                "Unknown file"
            )

            context += (
                f"\n[Source {i}] File: {filename}\n"
                f"{result.node.text}\n"
            )

            sources.append({
                "source": filename,
                "text": result.node.text,
                "similarity": round(result.score, 4)
                if result.score is not None else None
            })

        prompt = f"""
You are ASTU Study Companion.

Answer the student's question using ONLY
the information in the context.

Rules:
1. Explain clearly and simply.
2. Never invent information.
3. If the context is insufficient, say so.
4. Cite supporting sources using [Source 1],
   [Source 2], etc.

CONTEXT:
{context}

QUESTION:
{query}

ANSWER:
"""

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return {
            "question": query,
            "answer": response.text,
            "sources": sources
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail="Unable to generate an answer. Please try again."        )


# STEP 8: Upload documents to the logged-in student's folder
@app.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    user_id: int = Depends(get_current_user)
):

    filename = file.filename or ""
    extension = os.path.splitext(filename)[1].lower()

    if extension not in [".pdf", ".txt"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported."
        )

    contents = await file.read(20 * 1024 * 1024 + 1)

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    if len(contents) > 20 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File size must not exceed 20 MB."
        )

    data_folder, storage_folder = get_user_paths(user_id)

    original_name = os.path.basename(filename)
    saved_name = f"{uuid.uuid4().hex}_{original_name}"

    file_path = os.path.join(data_folder, saved_name)

    try:

        with open(file_path, "wb") as f:
            f.write(contents)

        documents = SimpleDirectoryReader(
            input_files=[file_path]
        ).load_data()

        if not documents:
            raise ValueError("No readable content found.")

        # Load this student's existing index
        index = get_user_index(user_id)

        if index is None:

            # Create the student's first index
            index = VectorStoreIndex.from_documents(
                documents,
                embed_model=embed_model
            )

        else:

            # Add documents only to this student's index
            for document in documents:
                index.insert(document)

        # Save this student's index
        index.storage_context.persist(
            persist_dir=storage_folder
        )

        return {
            "message": "Document uploaded and indexed successfully!",
            "filename": original_name,
            "documents_processed": len(documents)
        }

    except Exception as error:

        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=500,
            detail="Document processing failed. Please check the file and try again."        )
