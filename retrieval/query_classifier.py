"""
Rule-based query classifier: structured / semantic / image / hybrid.
 
Keywords are grouped by the *intent* they signal, not just randomly listed --
this makes it easy to extend later (e.g. add a "comparison" group) without
losing track of why a phrase is in one list vs the other.
 
Matching uses word boundaries (not plain substring) so "fee" doesn't match
inside "coffee", and "near" doesn't match inside "nearly" as a false positive.
"""

import re

STRUCTURED_KEYWORDS = [
    # quantity / superlative comparisons
    "highest", "lowest", "tallest", "shortest", "biggest", "smallest", "largest",
    "longest", "deepest", "most popular", "most visited",
    # counting / listing
    "how many", "how much", "how far", "how long", "list all", "list of",
    "show me all", "which of", "compare", "comparison", "versus",
    # cost / fees
    "cheapest", "most expensive", "free entry", "entrance fee", "entry fee",
    "fee", "cost", "price", "ticket price", "budget",
    # location / distance
    "near", "nearest", "closest", "distance", "km from", "kilometers from",
    "where is", "location of", "coordinates", "district", "region", "province",
    # numeric range / filtering
    "under", "over", "above", "below", "between", "at least", "no more than",
    # physical attributes stored as facts
    "height", "elevation", "meters", "area", "size of",
    # timing / logistics (these map to structured fields like best_season)
    "opening hours", "best time to visit", "best season", "when to visit",
    # accessibility / conservation as filterable facts
    "wheelchair accessible", "accessibility", "conservation status",
    "endangered", "protected status", "unesco", "world heritage",
]
 
SEMANTIC_KEYWORDS = [
    # direct descriptive requests
    "tell me about", "describe", "what is it like", "what's it like",
    "give me an overview", "overview of",
    # history / culture / meaning
    "history of", "historical significance", "cultural significance",
    "significance", "religious significance", "spiritual", "culture",
    "story behind", "legend", "myth", "folklore", "origin of",
    # experience / atmosphere
    "atmosphere", "vibe", "feel of", "experience", "what to expect",
    "worth visiting", "should i visit", "hidden gem",
    # "why" style narrative questions
    "why is", "why visit", "what makes", "unique about", "special about",
]

def _contains_phrase(text: str, phrase: str) -> bool:
    """Word-boundary match so short keywords (e.g. 'fee', 'near') don't
    false-positive inside unrelated words (e.g. 'coffee', 'nearly')."""
    pattern = r"\b" + re.escape(phrase) + r"\b"
    return re.search(pattern, text) is not None

def classify_query(query: str, image_path: str | None = None) -> str:
    q = query.lower()
    has_image      = image_path is not None

    if has_image:
        return "image"
    
    has_structured = any(_contains_phrase(q, k) for k in STRUCTURED_KEYWORDS)
    has_semantic = any(_contains_phrase(q, k) for k in SEMANTIC_KEYWORDS)
    
    if has_structured and not has_semantic:
        return "structured"
    if has_semantic and not has_structured:
        return "semantic"
    return "hybrid"
