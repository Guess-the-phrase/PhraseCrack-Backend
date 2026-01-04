from app.domain.models.game import Game
from app.domain.utils.normalize import normalize_word
from app.domain.utils.similarity import similarity_percent


def test_normalize_word_strips_edge_punctuation_and_lowercases():
    assert normalize_word(" Phrase! ") == "phrase"
    assert normalize_word("don't") == "don't"
    assert normalize_word("--hello--") == "hello"


def test_similarity_percent_range():
    assert similarity_percent("a", "a") == 100
    assert 0 <= similarity_percent("a", "b") <= 100


def test_game_matching_positions_multi_match_and_punctuation():
    game = Game(game_id=1, phrase="ha phrase! ha", tokens=Game.tokenize("ha phrase! ha"))
    assert game.matching_positions("ha") == [0, 2]
    assert game.matching_positions("phrase") == [1]  # matches "phrase!"


