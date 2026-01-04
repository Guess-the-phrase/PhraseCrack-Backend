from __future__ import annotations

import re

_EDGE_PUNCT_RE = re.compile(r"^[^\w]+|[^\w]+$")


def normalize_word(word: str) -> str:
    """
    Recommended normalization per contract:
    - Lowercase
    - Trim whitespace
    - Strip punctuation on both ends (keep interior ' / - intact)
    """
    w = (word or "").strip().lower()
    if w == "":
        return ""
    # Strip punctuation/symbols at both ends; keep interior punctuation intact.
    # Example: "phrase!" -> "phrase", "don't" stays "don't".
    w = _EDGE_PUNCT_RE.sub("", w)
    return w


