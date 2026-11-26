"""
Converts filled-in CSV templates (one per category) into JSON files
matching the format expected by the Postgres loader and the Chroma text indexer.

Usage:
    python csv_to_json.py waterfalls_template.csv waterfalls.json
    python csv_to_json.py national_parks_template.csv national_parks.json
    python csv_to_json.py beaches_template.csv beaches.json
    python csv_to_json.py historical_sites_template.csv historical_sites.json
"""

import csv
import json
import sys

# Fields that are category-specific list fields (comma-separated in CSV -> list in JSON)
LIST_FIELDS = {"key_species", "activities", "traditional_activities", "facilities"}

# Fields that are booleans in the CSV (TRUE/FALSE text -> Python bool)
BOOL_FIELDS = {"unesco_status"}

# Fields that should be numbers if present
NUMERIC_FIELDS = {
    "latitude", "longitude", "entrance_fee_lkr", "height_m", "area_sq_km"
}

# Columns that describe images (image1, image1_caption, image2, image2_caption, ...)
def extract_images(row):
    images = []
    i = 1
    while f"image{i}" in row:
        path = row.get(f"image{i}", "").strip()
        if path:
            images.append(path)
        i += 1
    return images


def clean_value(key, value):
    value = (value or "").strip()
    if value == "":
        return None
    if key in LIST_FIELDS:
        return [v.strip() for v in value.split(",") if v.strip()]
    if key in BOOL_FIELDS:
        return value.upper() == "TRUE"
    if key in NUMERIC_FIELDS:
        try:
            return float(value) if "." in value else int(value)
        except ValueError:
            return value  # leave as string if it doesn't parse (e.g. "30 USD (foreign)")
    return value


def convert(csv_path, json_path):
    records = []
    skipped = 0

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Skip incomplete template rows (no name filled in yet)
            if not row.get("name", "").strip():
                skipped += 1
                continue

            record = {}
            for key, value in row.items():
                if key is None or key.startswith("image"):
                    continue
                cleaned = clean_value(key, value)
                if cleaned is not None:
                    record[key] = cleaned

            images = extract_images(row)
            if images:
                record["images"] = images

            records.append(record)

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)

    print(f"Converted {len(records)} records -> {json_path} (skipped {skipped} empty template rows)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python csv_to_json.py <input.csv> <output.json>")
        sys.exit(1)
    convert(sys.argv[1], sys.argv[2])
