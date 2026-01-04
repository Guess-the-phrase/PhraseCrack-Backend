from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from app.domain.utils.normalize import normalize_word


@dataclass
class Game:
    game_id: int
    phrase: str
    tokens: List[str]

    @staticmethod
    def tokenize(phrase: str) -> List[str]:
        # Contract: positions are 0-based "word indexes" within the phrase split by spaces.
        return phrase.split()

    def matching_positions(self, guess: str) -> List[int]:
        g = normalize_word(guess)
        if g == "":
            return []
        matches: List[int] = []
        for i, tok in enumerate(self.tokens):
            if normalize_word(tok) == g:
                matches.append(i)
        return matches


