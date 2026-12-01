"""Бизнес-логика предметной области (без обращения к БД — легко тестировать)."""
def _skills(raw: str) -> set[str]:
    return {s.strip().lower() for s in raw.split(",") if s.strip()}


def match_score(required: str, skills: str) -> int:
    """Процент требуемых навыков вакансии, которыми владеет кандидат (0..100)."""
    req = _skills(required)
    if not req:
        return 0
    return round(100 * len(req & _skills(skills)) / len(req))


def rank_candidates(required: str, candidates: list[tuple[int, str]]) -> list[tuple[int, int]]:
    """[(id, skills)] -> [(id, score)] по убыванию score, при равенстве — по id."""
    scored = [(cid, match_score(required, skills)) for cid, skills in candidates]
    return sorted(scored, key=lambda x: (-x[1], x[0]))
