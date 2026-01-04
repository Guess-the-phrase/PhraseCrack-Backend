# PhraseCrack-Backend

Backend service for PhraseCrack, a semantic word-guessing game where player guesses are evaluated against a hidden phrase using transformer-based embeddings and similarity scoring.

Architecture: a thin FastAPI HTTP layer (`app/api`) delegates all game rules to a domain layer (`app/domain`) with explicit models/services, and serves the **daily game** keyed by a numeric `gameId` (Day 1, Day 2, …) via an in-memory repository wired through dependency injection.

## Game contract (high level)

This backend follows the contract in `BACKEND-BEHAVIOR.md`:

- **Daily numeric `gameId` (no UUIDs)**: each day maps to one numeric identifier (`1`, `2`, `3`, ...).
- **Same daily game for everyone**: the backend does **not** store per-user progress.
  - The client stores which positions are revealed locally.
- **Token positions**: 0-based indexes after splitting the phrase by spaces.
- **Endpoints**:
  - `POST /game/start` returns:
    - `gameId: number`
    - `words: [{ position, size }]` where `size` is the character length of the token
  - `POST /game/{gameId}/try` always returns `similarity` (`0..100`)
    - If correct: returns `isCorrect: true`, `similarity`, and `reveals: [{ position, word }]`
    - If incorrect: returns `isCorrect: false` and `similarity`
  - `GET /game/{gameId}/phrase` returns the full phrase (debug/admin/optional)

## Run (uv)

Prereq: install `uv`.

```bash
cd /Users/usuario/Documents/github/PhraseCrack-Backend
uv sync
uv run python main.py
```

## Run (python venv + pip)

```bash
cd /Users/usuario/Documents/github/PhraseCrack-Backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Tests

```bash
cd /Users/usuario/Documents/github/PhraseCrack-Backend
pip install -r requirements-dev.txt
pytest -q
```

## Directory structure

```text
phrasecrack-backend/
├── app/
│   ├── main.py                 # FastAPI app creation + router wiring
│   ├── api/                    # HTTP layer (FastAPI only)
│   │   ├── deps.py             # Dependency injection (game service)
│   │   ├── routes/
│   │   │   └── game.py         # /game/* endpoints
│   │   └── schemas/
│   │       └── game.py         # Request/response DTOs
│   └── domain/                 # Business rules (no FastAPI here)
│       ├── models/
│       │   └── game.py         # Game (daily gameId, tokenization, matching)
│       ├── services/
│       │   └── game_service.py # Start game, try word, daily phrase selection
│       ├── repositories/
│       │   └── game_repo.py    # GameRepository (in-memory for now)
│       ├── utils/
│       │   ├── normalize.py    # word normalization
│       │   └── similarity.py   # similarity scoring
│       └── constants.py        # bullets, regex, limits
└── tests/
    ├── api/
    │   └── test_game.py
    └── domain/
        └── test_game.py
```

