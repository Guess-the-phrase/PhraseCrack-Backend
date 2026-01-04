from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional

from app.domain.models.game import Game


@dataclass
class InMemoryGameRepository:
    _games: Dict[int, Game] = field(default_factory=dict)

    def create(self, game_id: int, phrase: str) -> Game:
        tokens = Game.tokenize(phrase)
        game = Game(game_id=int(game_id), phrase=phrase, tokens=tokens)
        self._games[game_id] = game
        return game

    def get(self, game_id: int) -> Optional[Game]:
        return self._games.get(game_id)

    def save(self, game: Game) -> None:
        self._games[game.game_id] = game


