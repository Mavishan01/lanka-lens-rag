"""
Validates a converted JSON file before you run the Postgres loader.
Catches the mistakes that are easy to make by hand: missing required fields,
duplicate IDs, wrong category tags, and bad coordinate ranges.

Usage:
    python validate_json.py waterfalls.json
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from data_utils import load_records

REQUIRED_BASE_FIELDS = ["id", "name", "category"]

# Fields that exist in the schema and are enriched over time. Missing ones are
# warnings, not hard failures -- the record still loads fine without them.
CATEGORY_RECOMMENDED_FIELDS = {
    "adventure" : ["duration", "safety_level"],
    "beach": ["activities", "water_condition"],
    "cultural_village" : ["community_type", "traditional_activities"],
    "historical_site": ["era", "unesco_status", "religion"],
    "national_park": ["area_sq_km", "key_species"],
    "urban_activity" : ["facilities"],
    "viewpoint" : [],
    "waterfall": ["height_m"],   
}

KNOWN_CATEGORIES = list(CATEGORY_RECOMMENDED_FIELDS.keys())


def validate(path):
    records = load_records(path)

    errors = []
    warnings = []
    seen_ids = set()

    for idx, record in enumerate(records):
        loc = f"record #{idx} (id={record.get('id', '?')})"

        # Required base fields -- these are hard failures, the record can't load without them
        for field in REQUIRED_BASE_FIELDS:
            if not record.get(field):
                errors.append(f"{loc}: missing required field '{field}'")

        # Duplicate ID check -- hard failure (would break the DB primary key / silently skip on conflict)
        rid = record.get("id")
        if rid:
            if rid in seen_ids:
                errors.append(f"{loc}: duplicate id '{rid}'")
            seen_ids.add(rid)

        # Category check -- hard failure, since an unknown category means the record
        # goes into 'attractions' but never gets a details-table entry
        category = record.get("category")
        if category not in KNOWN_CATEGORIES:
            errors.append(f"{loc}: unknown category '{category}' — expected one of {KNOWN_CATEGORIES}")
        else:
            # Recommended enrichment fields -- warnings only, record still loads fine
            for field in CATEGORY_RECOMMENDED_FIELDS[category]:
                if record.get(field) in (None, "", []):
                    warnings.append(f"{loc}: missing recommended field '{field}' for category '{category}' (record will still load)")

        # Coordinate sanity check (Sri Lanka roughly lat 5.9-9.9, lon 79.6-81.9)
        lat, lon = record.get("latitude"), record.get("longitude")
        if lat is not None and not (5.0 <= lat <= 10.5):
            errors.append(f"{loc}: latitude {lat} looks outside Sri Lanka's range")
        if lon is not None and not (79.0 <= lon <= 82.5):
            errors.append(f"{loc}: longitude {lon} looks outside Sri Lanka's range")

        # Description length check (too short won't embed meaningfully) -- warning only
        desc = record.get("description", "")
        if desc and len(desc.split()) < 20:
            warnings.append(f"{loc}: description is short ({len(desc.split())} words) — 100+ words embeds better")

        # Images check -- warning only
        if not record.get("images"):
            warnings.append(f"{loc}: no images listed — reduces image-search coverage for this entry")

    print(f"Checked {len(records)} records from {path}")
    if warnings:
        print(f"\n{len(warnings)} recommendation(s) (record still loads fine):")
        for w in warnings:
            print(f"  - {w}")
    if errors:
        print(f"\nFound {len(errors)} blocking issue(s):")
        for e in errors:
            print(f"  - {e}")
    else:
        print("\nNo blocking issues — ready to load.")

    return len(errors) == 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python validate_json.py <file.json>")
        sys.exit(1)
    ok = validate(sys.argv[1])
    sys.exit(0 if ok else 1)
