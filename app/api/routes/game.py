from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, Body, Depends
from fastapi.responses import JSONResponse

from app.api.deps import get_game_service
from app.api.schemas.game import StartGameResponse
from app.domain.services.game_service import GameService

router = APIRouter(prefix="/game", tags=["game"])


@router.post("/start", response_model=StartGameResponse)
def start_game(service: GameService = Depends(get_game_service)) -> Dict[str, Any]:
    game = service.start_game()
    return {
        "gameId": game.game_id,
        "words": [
            {"position": i, "size": len(tok)} for i, tok in enumerate(game.tokens)
        ],
    }


@router.get("/{gameId}/phrase")
def reveal_phrase(gameId: int, service: GameService = Depends(get_game_service)) -> JSONResponse:
    phrase = service.get_phrase(gameId)
    if phrase is None:
        return JSONResponse(status_code=404, content={"error": "Game not found"})
    return JSONResponse(status_code=200, content={"phrase": phrase})


@router.post("/{gameId}/try")
def try_word(
    gameId: int,
    payload: Dict[str, Any] = Body(default_factory=dict),
    service: GameService = Depends(get_game_service),
) -> JSONResponse:
    word = payload.get("word")
    if word is None or (isinstance(word, str) and word.strip() == ""):
        return JSONResponse(status_code=400, content={"error": "Missing word"})
    if not isinstance(word, str):
        return JSONResponse(status_code=400, content={"error": "Missing word"})

    result = service.try_word(game_id=gameId, word=word)
    if result is None:
        return JSONResponse(status_code=404, content={"error": "Game not found"})

    if result["isCorrect"]:
        return JSONResponse(
            status_code=200,
            content={
                "isCorrect": True,
                "similarity": result["similarity"],
                "reveals": result["reveals"],
            },
        )
    return JSONResponse(
        status_code=200,
        content={"isCorrect": False, "similarity": result["similarity"]},
    )


