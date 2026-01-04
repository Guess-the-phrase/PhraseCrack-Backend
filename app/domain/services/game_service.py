from __future__ import annotations

from datetime import date, datetime, timezone
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from app.domain.models.game import Game
from app.domain.repositories.game_repo import InMemoryGameRepository
from app.domain.utils.normalize import normalize_word
from app.domain.utils.similarity import similarity_percent


@dataclass
class GameService:
    repo: InMemoryGameRepository
    phrases: List[str] = field(
        default_factory=lambda: [
            "This is a funny phrase!",
            "FastAPI makes APIs enjoyable.",
            "PhraseCrack is surprisingly addictive!",
        ]
    )
    # Day 1 = this date. Override in tests/deployments as needed.
    epoch: date = field(default_factory=lambda: date(2026, 1, 1))
    today_provider: Callable[[], date] = field(
        default_factory=lambda: (lambda: datetime.now(timezone.utc).date())
    )

    def start_game(self) -> Game:
        game_id = self._today_game_id()
        existing = self.repo.get(game_id)
        if existing is not None:
            return existing

        phrase = self._phrase_for_game_id(game_id)
        return self.repo.create(game_id=game_id, phrase=phrase)

    def get_phrase(self, game_id: int) -> Optional[str]:
        game = self.repo.get(game_id)
        return None if game is None else game.phrase

    def try_word(self, game_id: int, word: str) -> Optional[Dict[str, Any]]:
        game = self.repo.get(game_id)
        if game is None:
            return None

        positions = game.matching_positions(word)
        similarity = int(self._best_similarity(game=game, guess=word))
        if positions:
            return {
                "isCorrect": True,
                "similarity": similarity,
                "reveals": [{"position": p, "word": game.tokens[p]} for p in positions],
            }

        return {"isCorrect": False, "similarity": similarity}

    def _today_game_id(self) -> int:
        today = self.today_provider()
        delta = (today - self.epoch).days
        # Day 1 => gameId 1
        return int(delta) + 1

    def _phrase_for_game_id(self, game_id: int) -> str:
        # Deterministic mapping from gameId to a phrase.
        if not self.phrases:
            return "PhraseCrack"
        idx = (int(game_id) - 1) % len(self.phrases)
        return self.phrases[idx]

    def _best_similarity(self, game: Game, guess: str) -> int:
        guess_norm = normalize_word(guess)
        best = 0
        for tok in game.tokens:
            best = max(best, similarity_percent(guess_norm, normalize_word(tok)))
        return int(best)


