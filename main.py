
import os

from dotenv import load_dotenv
from google import genai

from llama_index.core import (
    SimpleDirectoryReader,
    VectorStoreIndex,
    StorageContext,
    load_index_from_storage,
)
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

# STEP 1: Load API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)

# STEP 2: Load embedding model
embed_model = HuggingFaceEmbedding(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# STEP 3: Create or load the index
PERSIST_DIR = "storage"

if not os.path.exists(PERSIST_DIR):

    print("Creating index from documents...")

    documents = SimpleDirectoryReader("data").load_data()

    index = VectorStoreIndex.from_documents(
        documents,
        embed_model=embed_model
    )

    index.storage_context.persist(
        persist_dir=PERSIST_DIR
    )

    print("Index created and saved!")

else:

    print("Loading saved index...")

    storage_context = StorageContext.from_defaults(
        persist_dir=PERSIST_DIR
    )

    index = load_index_from_storage(
        storage_context,
        embed_model=embed_model
    )

    print("Saved index loaded!")

# STEP 4: Ask a question
query = input("\nAsk a question: ")

# STEP 5: Retrieve relevant information
retriever = index.as_retriever(similarity_top_k=3)

results = retriever.retrieve(query)

context = ""

print("\n========== RETRIEVED SOURCES ==========")

for i, result in enumerate(results, start=1):

    filename = result.node.metadata.get(
        "file_name", "Unknown file"
    )

    print(f"\nSource {i}: {filename}")
    print("Similarity:", round(result.score, 4))
    print("Text:", result.node.text)

    context += (
        f"\n[Source {i}] File: {filename}\n"
        f"{result.node.text}\n"
    )

# STEP 6: Generate answer
prompt = f"""
You are an AI Study Companion.

Answer the student's question using ONLY
the information in the provided context.

Rules:
1. Explain answers clearly and simply.
2. Do not invent information.
3. If the context does not contain the answer,
   say that the study materials do not provide
   enough information.
4. Include source references such as [Source 1].
5. Only cite sources that support your answer.

CONTEXT:
{context}

STUDENT QUESTION:
{query}

ANSWER:
"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt
)

# STEP 7: Display answer
print("\n========== ASTU STUDY COMPANION ==========")
print(response.text)
print("==========================================")
