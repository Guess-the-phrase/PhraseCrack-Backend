from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class WordMetaDTO(BaseModel):
    position: int
    size: int


class StartGameResponse(BaseModel):
    gameId: int
    words: List[WordMetaDTO]


class RevealDTO(BaseModel):
    position: int
    word: str


class TryWordCorrectResponse(BaseModel):
    isCorrect: bool = Field(default=True)
    similarity: int
    reveals: List[RevealDTO]


class TryWordIncorrectResponse(BaseModel):
    isCorrect: bool = Field(default=False)
    similarity: int


class PhraseResponse(BaseModel):
    phrase: str


class ErrorResponse(BaseModel):
    error: str


class TryWordRequest(BaseModel):
    # Optional to avoid FastAPI returning 422 for missing field; we map to 400 ourselves.
    word: Optional[str] = None


