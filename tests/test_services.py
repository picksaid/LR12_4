from app.services import match_score, rank_candidates


def test_match_score():
    assert match_score("python, sql, docker", "Python, SQL") == 67
    assert match_score("python", "java") == 0
    assert match_score("", "python") == 0


def test_ranking():
    ranked = rank_candidates("a, b", [(1, "a"), (2, "a, b"), (3, "c")])
    assert ranked == [(2, 100), (1, 50), (3, 0)]
