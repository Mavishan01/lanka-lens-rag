"""
Builds text embeddings for attraction descriptions and stores them in Chroma.
Run after data/processed/*.json files exist and pass validation.

Usage:
    python vectorstore/text_indexer.py
"""
import glob
import sys
import os

# Add project root and scripts folder to path
PROJECT_ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, os.path.join(PROJECT_ROOT, "scripts"))
from data_utils import load_records

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from config.settings import CHROMA_TEXT_DIR, TEXT_EMBEDDING_MODEL

embedding_fn = HuggingFaceEmbeddings(model_name=TEXT_EMBEDDING_MODEL)

text_store = Chroma(
    collection_name="attraction_text",
    embedding_function=embedding_fn,
    persist_directory=CHROMA_TEXT_DIR
)


def index_all():
    for path in glob.glob("data/processed/*.json"):
        records = load_records(path)
        for record in records:
            desc = record.get("description")
            if not desc:
                continue
            text_store.add_texts(
                texts=[desc],
                metadatas=[{
                    "attraction_id": record["id"],
                    "name": record["name"],
                    "category": record["category"],
                    "district": record.get("district", "")
                }],
                ids=[record["id"]]
            )
        print(f"Indexed descriptions from {path}")
    # text_store.persist()


if __name__ == "__main__":
    index_all()
