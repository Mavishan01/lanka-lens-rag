import psycopg2
import sys
import os
from pathlib import Path

SQL_FILE = Path("db/schema.sql")

# Add project root and scripts folder to path
PROJECT_ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, os.path.join(PROJECT_ROOT, "scripts"))

from config.settings import POSTGRES_CONFIG

def run_schema_from_file():
    if not SQL_FILE.exists():
        raise FileNotFoundError(f"Schema file not found: {SQL_FILE}")

    sql_text = SQL_FILE.read_text(encoding="utf-8")

    conn = psycopg2.connect(**POSTGRES_CONFIG)
    conn.autocommit = True  # required for CREATE TABLE, DROP, etc.
    cur = conn.cursor()

    cur.execute(sql_text)

    cur.close()
    conn.close()
    print(f"Schema created successfully from {SQL_FILE}")


if __name__ == "__main__":
    run_schema_from_file()