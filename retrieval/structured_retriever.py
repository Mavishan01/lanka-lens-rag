"""Structured retrieval against PostgreSQL."""
import psycopg2
from config.settings import POSTGRES_CONFIG

conn = psycopg2.connect(**POSTGRES_CONFIG)


def structured_retrieve(filters: dict):
    cur = conn.cursor()
    query = "SELECT a.* FROM attractions a WHERE 1=1"
    params = []
    if filters.get("category"):
        query += " AND a.category = %s"; params.append(filters["category"])
    if filters.get("district"):
        query += " AND a.district = %s"; params.append(filters["district"])
    cur.execute(query, params)
    cols = [desc[0] for desc in cur.description]
    rows = [dict(zip(cols, row)) for row in cur.fetchall()]
    cur.close()
    return rows


def extract_filters(query: str) -> dict:
    """Very simple keyword-based filter extraction. Replace with an LLM-based
    parser later if you need more robust parsing."""
    filters = {}
    q = query.lower()
    for cat in ["waterfall", "national_park", "beach", "historical_site", "cultural_village", "urban_activity", "adventure", "viewpoint"]:
        if cat.replace("_", " ") in q or cat in q:
            filters["category"] = cat
    return filters

# district is not extracted here in extract_filters