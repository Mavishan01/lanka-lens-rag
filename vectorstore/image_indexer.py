"""
Builds CLIP image embeddings for attraction photos and stores them in Chroma.
Expects images referenced in data/processed/*.json to exist under
data/images/<category>/<filename>.

Usage:
    python vectorstore/image_indexer.py
"""
import glob
import os
import sys

# Add project root and scripts folder to path
PROJECT_ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, os.path.join(PROJECT_ROOT, "scripts"))
from data_utils import load_records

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
    image = Image.open(path).convert("RGB")
    inputs = clip_processor(images=image, return_tensors="pt")
    
    with torch.no_grad():
        # Get the vision model output and then project
        vision_outputs = clip_model.vision_model(**inputs)
        image_embeds = vision_outputs[1]          # pooled output
        image_embeds = clip_model.visual_projection(image_embeds)
        
        # Normalize
        image_embeds = image_embeds / image_embeds.norm(dim=-1, keepdim=True)
        
    return image_embeds.squeeze().tolist()


def index_all():
    for path in glob.glob("data/processed/*.json"):
        records = load_records(path)
        for record in records:
            category = record["category"]
            for i, filename in enumerate(record.get("images", [])):
                img_path = os.path.join("data", "images", category, filename)
                if not os.path.exists(img_path):
                    print(f"WARNING: missing image file {img_path}, skipping")
                    continue
                vec = embed_image(img_path)
                image_collection.add(
                    ids=[f"{record['id']}_img{i+1}"],
                    embeddings=[vec],
                    metadatas=[{
                        "attraction_id": record["id"],
                        "path": img_path,
                        "caption": record.get("name", "")
                    }]
                )
        print(f"Indexed images referenced in {path}")


if __name__ == "__main__":
    index_all()
