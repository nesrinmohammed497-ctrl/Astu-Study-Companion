
import os
import shutil

from llama_index.core import (
    SimpleDirectoryReader,
    VectorStoreIndex
)
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

# STEP 1: Load documents
documents = SimpleDirectoryReader(
    "data",
    recursive=True
).load_data()

if not documents:
    raise ValueError("No documents found in the data folder!")

print("Documents loaded:", len(documents))

# STEP 2: Load embedding model
embed_model = HuggingFaceEmbedding(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# STEP 3: Remove old index
if os.path.exists("storage"):
    shutil.rmtree("storage")

# STEP 4: Create new index
index = VectorStoreIndex.from_documents(
    documents,
    embed_model=embed_model
)

# STEP 5: Save index
index.storage_context.persist(
    persist_dir="storage"
)

print("\nIndex successfully updated!")
