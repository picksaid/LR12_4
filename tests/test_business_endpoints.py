from tests.conftest import AUTH


def test_ranking_orders_by_skills(http, vacancy):
    vid = vacancy(required_skills="python, sql, docker")["id"]
    people = [("Анна", "python"), ("Борис", "Python, SQL, Docker"), ("Вера", "java")]
    ids = []
    for i, (name, skills) in enumerate(people):
        body = {"full_name": name, "email": f"u{i}@example.com", "skills": skills}
        ids.append(http.post(f"/vacancies/{vid}/candidates", json=body, headers=AUTH).json()["id"])
    ranking = http.get(f"/vacancies/{vid}/ranking").json()
    assert ranking == [
        {"candidate_id": ids[1], "score": 100},
        {"candidate_id": ids[0], "score": 33},
        {"candidate_id": ids[2], "score": 0},
    ]


def test_ranking_unknown_vacancy(http):
    assert http.get("/vacancies/9999/ranking").status_code == 404
