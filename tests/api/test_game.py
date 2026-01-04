from datetime import date

from fastapi.testclient import TestClient

from app.api.deps import get_game_service
from app.domain.repositories.game_repo import InMemoryGameRepository
from app.domain.services.game_service import GameService
from app.main import create_app


def make_client_with_phrase(phrase: str) -> TestClient:
    app = create_app()
    repo = InMemoryGameRepository()
    epoch = date(2026, 1, 1)
    service = GameService(repo=repo, phrases=[phrase], epoch=epoch, today_provider=lambda: epoch)
    app.dependency_overrides[get_game_service] = lambda: service
    return TestClient(app)


def test_start_game_shape_and_word_metadata():
    client = make_client_with_phrase("This is a funny phrase!")
    res = client.post("/game/start")
    assert res.status_code == 200
    data = res.json()

    assert data["gameId"] == 1
    assert len(data["words"]) == 5
    assert data["words"][0] == {"position": 0, "size": 4}  # "This"
    assert data["words"][1] == {"position": 1, "size": 2}  # "is"


def test_phrase_endpoint_200_and_404():
    client = make_client_with_phrase("This is a funny phrase!")
    start = client.post("/game/start").json()
    gid = start["gameId"]

    ok = client.get(f"/game/{gid}/phrase")
    assert ok.status_code == 200
    assert ok.json() == {"phrase": "This is a funny phrase!"}

    missing = client.get(f"/game/{gid + 1}/phrase")
    assert missing.status_code == 404
    assert missing.json() == {"error": "Game not found"}


def test_try_missing_word_400_instead_of_422():
    client = make_client_with_phrase("This is a funny phrase!")
    gid = client.post("/game/start").json()["gameId"]

    res1 = client.post(f"/game/{gid}/try", json={})
    assert res1.status_code == 400
    assert res1.json() == {"error": "Missing word"}

    res2 = client.post(f"/game/{gid}/try")
    assert res2.status_code == 400
    assert res2.json() == {"error": "Missing word"}


def test_try_word_correct_reveals_positions_and_original_token():
    client = make_client_with_phrase("This is a funny phrase!")
    gid = client.post("/game/start").json()["gameId"]

    # punctuation normalization: "phrase!" should match "phrase"
    res = client.post(f"/game/{gid}/try", json={"word": "phrase"})
    assert res.status_code == 200
    assert res.json() == {
        "isCorrect": True,
        "similarity": 100,
        "reveals": [{"position": 4, "word": "phrase!"}],
    }


def test_try_word_incorrect_similarity():
    client = make_client_with_phrase("This is a funny phrase!")
    gid = client.post("/game/start").json()["gameId"]

    res = client.post(f"/game/{gid}/try", json={"word": "zzzzz"})
    assert res.status_code == 200
    body = res.json()
    assert body["isCorrect"] is False
    assert isinstance(body["similarity"], int)
    assert 0 <= body["similarity"] <= 100


def test_try_word_404_when_game_missing():
    client = make_client_with_phrase("This is a funny phrase!")
    gid = client.post("/game/start").json()["gameId"]
    res = client.post(f"/game/{gid + 1}/try", json={"word": "funny"})
    assert res.status_code == 404
    assert res.json() == {"error": "Game not found"}


def test_try_word_reveals_all_positions_when_word_repeats():
    client = make_client_with_phrase("ha ha ha")
    gid = client.post("/game/start").json()["gameId"]

    res = client.post(f"/game/{gid}/try", json={"word": "ha"})
    assert res.status_code == 200
    assert res.json() == {
        "isCorrect": True,
        "similarity": 100,
        "reveals": [
            {"position": 0, "word": "ha"},
            {"position": 1, "word": "ha"},
            {"position": 2, "word": "ha"},
        ],
    }


