"""
Shared helper for loading attraction records from a JSON file, regardless of
whether it's a plain list or wrapped in a structure like:
    { "knowledge_base": { "destinations": [...] } }
"""

import json


def load_records(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    # Case 1: already a plain list of records
    if isinstance(data, list):
        return data

    # Case 2: dict wrapper -- look for the actual list of records inside it
    if isinstance(data, dict):
        # Common shape from this project: {"knowledge_base": {"destinations": [...]}}
        if "knowledge_base" in data and isinstance(data["knowledge_base"], dict):
            inner = data["knowledge_base"]
            if "destinations" in inner and isinstance(inner["destinations"], list):
                return inner["destinations"]

        # Also handle a flatter shape: {"destinations": [...]}
        if "destinations" in data and isinstance(data["destinations"], list):
            return data["destinations"]

        # Fallback: find the first value in the dict that is a list of dicts
        for value in data.values():
            if isinstance(value, list) and (len(value) == 0 or isinstance(value[0], dict)):
                return value

    raise ValueError(
        f"Could not find a list of records in {path}. "
        f"Expected either a plain JSON array, or a dict containing a 'destinations' list."
    )
