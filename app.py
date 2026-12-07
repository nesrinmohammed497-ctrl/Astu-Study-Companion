
import os

from dotenv import load_dotenv
from google import genai

from fastapi import FastAPI, HTTPException, UploadFile, File
from llama_index.core import SimpleDirectoryReader
import uuid
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from llama_index.core import (
    StorageContext,
    load_index_from_storage
)
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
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
    description="RAG-powered study assistant",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# STEP 3: Load the saved RAG index
embed_model = HuggingFaceEmbedding(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

if not os.path.exists("storage"):
    raise RuntimeError(
        "Storage folder not found. Run update_index.py first."
    )

storage_context = StorageContext.from_defaults(
    persist_dir="storage"
)

index = load_index_from_storage(
    storage_context,
    embed_model=embed_model
)


# STEP 4: Define question format
class Question(BaseModel):
    question: str


# STEP 5: Create home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to ASTU Study Companion API!"
    }


# STEP 6: Create question endpoint
@app.post("/ask")
def ask_question(data: Question):

    query = data.question.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        retriever = index.as_retriever(
            similarity_top_k=3
        )

        results = retriever.retrieve(query)

        if not results:
            return {
                "answer": "The study materials do not contain enough information.",
                "sources": []
            }

        context = ""
        sources = []

        for i, result in enumerate(results, start=1):

            filename = result.node.metadata.get(
                "file_name", "Unknown file"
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
            detail=f"Failed to generate answer: {str(error)}"
        )

# STEP 8: Upload study documents
@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    filename = file.filename or ""
    extension = os.path.splitext(filename)[1].lower()

    # Allow only PDF and TXT files
    if extension not in [".pdf", ".txt"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported."
        )

    contents = await file.read()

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

    os.makedirs("data", exist_ok=True)

    # Create a unique filename
    original_name = os.path.basename(filename)
    saved_name = f"{uuid.uuid4().hex}_{original_name}"
    file_path = os.path.join("data", saved_name)

    try:
        # Save uploaded file
        with open(file_path, "wb") as f:
            f.write(contents)

        # Read the document
        documents = SimpleDirectoryReader(
            input_files=[file_path]
        ).load_data()

        if not documents:
            raise ValueError("No readable content found.")

        # Add document to existing index
        for document in documents:
            index.insert(document)

        # Save updated index
        index.storage_context.persist(
            persist_dir="storage"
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
            detail=f"Document processing failed: {str(error)}"
        )











security = HTTPBearer(auto_error=False)


class RegisterRequest(BaseModel):
    username: str
    password: str


class LoginRequest(BaseModel):
    username: str
    password: str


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
        raise HTTPException(status_code=400, detail=message)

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