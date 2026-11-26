"""
Loads validated JSON files (from data/processed/) into PostgreSQL.
Run after: scripts/validate_json.py confirms no blocking issues.

Usage:
    python db/postgres_loader.py
"""

import glob
import sys
import os

# Add project root and scripts folder to path
PROJECT_ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, os.path.join(PROJECT_ROOT, "scripts"))

from data_utils import load_records
import psycopg2
from config.settings import POSTGRES_CONFIG

conn = psycopg2.connect(**POSTGRES_CONFIG)
cur = conn.cursor()


def insert_attraction(record):
    # Insert core attraction record
    cur.execute("""
        INSERT INTO attractions (
            id, name, category, district, latitude, longitude,
            entrance_fee_lkr, best_season, accessibility
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (id) DO NOTHING
    """, (
        record["id"],
        record["name"],
        record["category"],
        record.get("district"),
        record.get("latitude"),
        record.get("longitude"),
        record.get("entrance_fee_lkr"),
        record.get("best_season"),
        record.get("accessibility"),
    ))

    category = record["category"]

    # Insert into category-specific detail table
    if category == "waterfall":
        cur.execute("""
            INSERT INTO waterfall_details (attraction_id, height_m)
            VALUES (%s, %s)
            ON CONFLICT (attraction_id) DO NOTHING
        """, (record["id"], record.get("height_m")))

    elif category == "national_park":
        cur.execute("""
            INSERT INTO national_park_details (
                attraction_id, area_sq_km, key_species, conservation_status
            )
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (attraction_id) DO NOTHING
        """, (
            record["id"],
            record.get("area_sq_km"),
            record.get("key_species"),
            record.get("conservation_status"),
        ))

    elif category == "beach":
        cur.execute("""
            INSERT INTO beach_details (attraction_id, activities, water_condition)
            VALUES (%s, %s, %s)
            ON CONFLICT (attraction_id) DO NOTHING
        """, (
            record["id"],
            record.get("activities"),
            record.get("water_condition"),
        ))

    elif category == "historical_site":
        cur.execute("""
            INSERT INTO historical_site_details (
                attraction_id, era, unesco_status, religion
            )
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (attraction_id) DO NOTHING
        """, (
            record["id"],
            record.get("era"),
            record.get("unesco_status"),
            record.get("religion"),
        ))

    elif category == "cultural_village":
        cur.execute("""
            INSERT INTO cultural_village_details (
                attraction_id, community_type, traditional_activities
            )
            VALUES (%s, %s, %s)
            ON CONFLICT (attraction_id) DO NOTHING
        """, (
            record["id"],
            record.get("community_type"),
            record.get("traditional_activities"),
        ))

    elif category == "urban_activity":
        cur.execute("""
            INSERT INTO urban_activity_details (attraction_id, facilities)
            VALUES (%s, %s)
            ON CONFLICT (attraction_id) DO NOTHING
        """, (record["id"], record.get("facilities")))

    elif category == "adventure":
        cur.execute("""
            INSERT INTO adventure_details (attraction_id, duration, safety_level)
            VALUES (%s, %s, %s)
            ON CONFLICT (attraction_id) DO NOTHING
        """, (
            record["id"],
            record.get("duration"),
            record.get("safety_level"),
        ))

    elif category == "viewpoint":
        # viewpoint_details has only attraction_id
        cur.execute("""
            INSERT INTO viewpoint_details (attraction_id)
            VALUES (%s)
            ON CONFLICT (attraction_id) DO NOTHING
        """, (record["id"],))

    # Insert associated images
    for i, img_path in enumerate(record.get("images", [])):
        cur.execute("""
            INSERT INTO images (image_id, attraction_id, file_path, caption)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (image_id) DO NOTHING
        """, (
            f"{record['id']}_img{i+1}",
            record["id"],
            img_path,
            record.get("name", ""),
        ))


def load_from_json_file(path):
    records = load_records(path)
    for record in records:
        insert_attraction(record)
    conn.commit()
    print(f"Loaded {len(records)} attractions from {path}")


if __name__ == "__main__":
    for path in glob.glob("data/processed/*.json"):
        load_from_json_file(path)
    cur.close()
    conn.close()
