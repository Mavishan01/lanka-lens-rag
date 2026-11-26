"""Runs structured + semantic + image retrieval in parallel and merges results."""
import concurrent.futures
from retrieval.structured_retriever import structured_retrieve
from retrieval.semantic_retriever import semantic_retrieve
from retrieval.image_retriever import image_retrieve


def hybrid_retrieve(query_text, filters=None, query_image_path=None):
    with concurrent.futures.ThreadPoolExecutor() as ex:
        f_struct = ex.submit(structured_retrieve, filters or {})
        f_sem = ex.submit(semantic_retrieve, query_text)
        f_img = ex.submit(image_retrieve, query_image_path, query_text)
        return {
            "structured": f_struct.result(),
            "semantic": f_sem.result(),
            "images": f_img.result(),
        }
