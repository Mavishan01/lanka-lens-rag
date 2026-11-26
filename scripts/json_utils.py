"""
Handles different JSON export shapes so scripts don't break depending on
whether the file is a plain list, or wrapped in a "destinations" / "knowledge_base" key.

Supported shapes:
    [ {...}, {...} ]
    { "destinations": [ {...}, {...} ] }
    { "knowledge_base": { "destinations": [ {...}, {...} ] } }
"""


def extract_records(data):
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        if "destinations" in data and isinstance(data["destinations"], list):
            return data["destinations"]

        if "knowledge_base" in data and isinstance(data["knowledge_base"], dict):
            kb = data["knowledge_base"]
            if "destinations" in kb and isinstance(kb["destinations"], list):
                return kb["destinations"]

        # Fallback: if there's exactly one list value anywhere in the dict, use it
        list_values = [v for v in data.values() if isinstance(v, list)]
        if len(list_values) == 1:
            return list_values[0]

        raise ValueError(
            "Could not find a list of records in this JSON file. "
            "Expected a plain list, a 'destinations' key, or a 'knowledge_base.destinations' key. "
            f"Top-level keys found: {list(data.keys())}"
        )

    raise ValueError(f"Unexpected JSON top-level type: {type(data)}")
