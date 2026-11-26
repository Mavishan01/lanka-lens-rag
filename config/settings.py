"""
Central configuration. Copy .env.example to .env and fill in real values;
this file reads from environment variables so secrets never get committed.
"""

import os

POSTGRES_CONFIG = {
    "host": os.getenv("PG_HOST", "localhost"),
    "port": os.getenv("PG_PORT", "5432"),
    "dbname": os.getenv("PG_DBNAME", "sl_tourism"),
    "user": os.getenv("PG_USER", "postgres"),
    "password": os.getenv("PG_PASSWORD", "postgres"),
}

CHROMA_TEXT_DIR = os.getenv("CHROMA_TEXT_DIR", "vectorstore/chroma_text")
CHROMA_IMAGE_DIR = os.getenv("CHROMA_IMAGE_DIR", "vectorstore/chroma_images")

TEXT_EMBEDDING_MODEL = os.getenv("TEXT_EMBEDDING_MODEL", "all-MiniLM-L6-v2")
CLIP_MODEL = os.getenv("CLIP_MODEL", "openai/clip-vit-base-patch32")

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
