from functools import lru_cache

from app.domain.repositories.game_repo import InMemoryGameRepository
from app.domain.services.game_service import GameService


@lru_cache(maxsize=1)
def get_game_service() -> GameService:
    repo = InMemoryGameRepository()
    return GameService(repo=repo)


