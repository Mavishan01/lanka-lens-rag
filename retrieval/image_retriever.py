"""Image similarity retrieval against the Chroma image collection (CLIP)."""
import torch
import chromadb
from PIL import Image
from transformers import CLIPModel, CLIPProcessor
from config.settings import CHROMA_IMAGE_DIR, CLIP_MODEL

clip_model = CLIPModel.from_pretrained(CLIP_MODEL)
clip_processor = CLIPProcessor.from_pretrained(CLIP_MODEL)

client = chromadb.PersistentClient(path=CHROMA_IMAGE_DIR)
image_collection = client.get_or_create_collection("attraction_images")


def embed_image(path):
    print(f"[IMAGE SEARCH] embed_image() called with image: {path}")

    image = Image.open(path).convert("RGB")
    inputs = clip_processor(images=image, return_tensors="pt")
    with torch.no_grad():
        outputs = clip_model.get_image_features(**inputs)

        # Handle both tensor and BaseModelOutputWithPooling
        if hasattr(outputs, "pooler_output"):
            feats = outputs.pooler_output
        else:
            feats = outputs

        # Normalize
        feats = feats / feats.norm(dim=-1, keepdim=True)

    return feats.squeeze().tolist()


def embed_text_for_image_search(text):
    print(f"[TEXT SEARCH] embed_text_for_image_search() called with text: '{text}'")
    
    inputs = clip_processor(text=[text], return_tensors="pt", padding=True)
    with torch.no_grad():
        # Get the text model output and then project
        text_outputs = clip_model.text_model(**inputs)
        text_embeds = text_outputs[1]  # pooled output (last_hidden_state, pooler_output, ...)
        text_embeds = clip_model.text_projection(text_embeds)
        
        # Normalize
        text_embeds = text_embeds / text_embeds.norm(dim=-1, keepdim=True)
    
    return text_embeds.squeeze().tolist()


def image_retrieve(query_image_path=None, query_text=None, k: int = 5):
    vec = embed_image(query_image_path) if query_image_path else embed_text_for_image_search(query_text)
    
    results = image_collection.query(query_embeddings=[vec], n_results=k)
    print("=== Chroma Image Search Results ===")
    print("Keys in result:", results.keys())
    print(f"IDs       : {results['ids'][0]}")
    print(f"Distances : {results['distances'][0]}")
    print(f"Metadatas : {results.get('metadatas', [None])[0]}")

    return results
    # return image_collection.query(query_embeddings=[vec], n_results=k)
