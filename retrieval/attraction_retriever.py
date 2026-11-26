"""
Retrieve attraction records by attraction ID.
"""
import psycopg2
from config.settings import POSTGRES_CONFIG

conn = psycopg2.connect(**POSTGRES_CONFIG)


def retrieve_attractions_by_ids(attraction_ids):
    """
    Retrieve attraction records for a list of attraction IDs.

    Args:
        attraction_ids (list[str]): List of attraction IDs.

    Returns:
        list[dict]: List of attraction records.
    """
    if not attraction_ids:
        return []

    cur = conn.cursor()

    placeholders = ",".join(["%s"] * len(attraction_ids))

    query = f"""
        SELECT *
        FROM attractions
        WHERE id IN ({placeholders})
    """

    cur.execute(query, attraction_ids)

    columns = [desc[0] for desc in cur.description]
    rows = [
        dict(zip(columns, row))
        for row in cur.fetchall()
    ]

    cur.close()
    conn.close()

    return rows