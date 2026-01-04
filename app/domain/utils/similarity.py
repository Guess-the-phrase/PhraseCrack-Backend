from __future__ import annotations

from difflib import SequenceMatcher


def similarity_percent(a: str, b: str) -> int:
    """
    Returns an integer in 0..100, where higher means closer.
    """
    a = a or ""
    b = b or ""
    if a == "" and b == "":
        return 100
    if a == "" or b == "":
        return 0
    ratio = SequenceMatcher(None, a, b).ratio()
    return int(round(ratio * 100))


