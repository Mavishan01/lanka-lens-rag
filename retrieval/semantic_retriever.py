"""Semantic retrieval against the Chroma text collection."""
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from config.settings import CHROMA_TEXT_DIR, TEXT_EMBEDDING_MODEL

embedding_fn = HuggingFaceEmbeddings(model_name=TEXT_EMBEDDING_MODEL)

text_store = Chroma(
    collection_name="attraction_text", 
    embedding_function=embedding_fn, 
    persist_directory=CHROMA_TEXT_DIR
)

def semantic_retrieve(query_text: str, k: int = 5, category_filter: str | None = None):
    filt = {"category": category_filter} if category_filter else None
    
    return text_store.similarity_search_with_score(query_text, k=k, filter=filt)
