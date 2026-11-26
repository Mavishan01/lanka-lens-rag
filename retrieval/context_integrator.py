"""Merges structured rows, semantic hits, and image hits into one context block."""

import os

def integrate_context(structured_rows, semantic_hits, image_hits):
    merged = {}

    # 1. Structured facts
    for row in structured_rows or []:
        aid = row["id"]
        merged.setdefault(aid, {})["facts"] = row

    # 2. Semantic descriptions
    for doc, score in semantic_hits or []:
        aid = doc.metadata.get("attraction_id") or doc.metadata.get("name")
        merged.setdefault(aid, {})["description"] = doc.page_content

    # 3. Image paths
    if image_hits and image_hits.get("metadatas"):
        for meta in image_hits["metadatas"][0]:
            aid = meta.get("attraction_id")
            if not aid:
                continue
            path = meta.get("path") or meta.get("file_path")
            if path:
                merged.setdefault(aid, {}).setdefault("images", []).append(path)

    # 4. Build clean readable blocks
    blocks = []
    for aid, data in merged.items():
        facts = data.get("facts", {})
        name = facts.get("name", aid)
        category = facts.get("category", "")
        district = facts.get("district", "")
        fee = facts.get("entrance_fee_lkr")
        season = facts.get("best_season", "")
        accessibility = facts.get("accessibility", "")

        block = f"### {name} ({aid})\n"
        if category:
            block += f"- Category: {category}\n"
        if district:
            block += f"- District: {district}\n"
        if fee is not None:
            block += f"- Entrance fee: LKR {fee}\n"
        if season:
            block += f"- Best season: {season}\n"
        if accessibility:
            block += f"- Accessibility: {accessibility}\n"

        if "description" in data:
            block += f"- Description: {data['description']}\n"

        if "images" in data:
            # only show the file names, not full paths
            image_names = [os.path.basename(p) for p in data["images"]]
            block += f"- Related images: {', '.join(image_names)}\n"

        blocks.append(block)

    return "\n\n".join(blocks)