import pytest

from tests.conftest import AUTH, VACANCY

IVAN = {"full_name": "Иван Петров", "email": "ivan@example.com", "skills": "Python, SQL", "status": "new"}


class TestVacancies:
    def test_create_get_list(self, http, vacancy, dept):
        v = vacancy()
        assert http.get(f"/vacancies/{v['id']}").json() == v
        assert v["department_id"] == dept
        assert [x["id"] for x in http.get("/vacancies").json()] == [v["id"]]

    def test_update(self, http, vacancy, dept):
        v = vacancy()
        new = {**VACANCY, "department_id": dept, "title": "Senior Python", "salary_max": 300_000, "description": None}
        resp = http.put(f"/vacancies/{v['id']}", json=new, headers=AUTH)
        assert resp.status_code == 200
        assert resp.json()["title"] == "Senior Python" and resp.json()["description"] is None

    def test_delete_cascades_candidates(self, http, vacancy):
        vid = vacancy()["id"]
        http.post(f"/vacancies/{vid}/candidates", json=IVAN, headers=AUTH)
        assert http.delete(f"/vacancies/{vid}", headers=AUTH).status_code == 204
        assert http.get(f"/vacancies/{vid}/candidates").status_code == 404

    @pytest.mark.parametrize("method", ["get", "put", "delete"])
    def test_unknown_id(self, http, dept, method):
        extra = {"json": {**VACANCY, "department_id": dept}} if method == "put" else {}
        assert getattr(http, method)("/vacancies/9999", headers=AUTH, **extra).status_code == 404

    @pytest.mark.parametrize("bad", [
        {"title": "x"},
        {"salary_min": -1},
        {"salary_min": 300_000, "salary_max": 200_000},
        {"status": "archived"},
        {"required_skills": ""},
    ])
    def test_validation(self, http, dept, bad):
        resp = http.post("/vacancies", json={**VACANCY, "department_id": dept, **bad}, headers=AUTH)
        assert resp.status_code == 422

    def test_department_must_exist(self, http, vacancy):
        assert http.post("/vacancies", json={**VACANCY, "department_id": 404}, headers=AUTH).status_code == 422
        vid = vacancy()["id"]
        assert http.put(f"/vacancies/{vid}", json={**VACANCY, "department_id": 404}, headers=AUTH).status_code == 422

    def test_paging(self, http, vacancy):
        ids = [vacancy(title=f"Вакансия {i}")["id"] for i in range(5)]
        got = [v["id"] for v in http.get("/vacancies", params={"limit": 2, "offset": 3}).json()]
        assert got == ids[3:5]
        assert http.get("/vacancies", params={"limit": 201}).status_code == 422


class TestAccess:
    @pytest.mark.parametrize("headers", [{}, {"X-API-Key": "nope"}, {"X-API-Key": "ключ".encode()}])
    def test_writes_need_key(self, http, dept, headers):
        resp = http.post("/vacancies", json={**VACANCY, "department_id": dept}, headers=headers)
        assert resp.status_code == 401

    def test_reads_are_public(self, http):
        assert http.get("/vacancies").status_code == 200
        assert http.get("/health").json() == {"status": "ok"}


def test_department_unique(http, dept):
    assert http.post("/departments", json={"name": "Разработка"}, headers=AUTH).status_code == 409
    assert [d["name"] for d in http.get("/departments").json()] == ["Разработка"]


def test_candidates(http, vacancy):
    vid = vacancy()["id"]
    resp = http.post(f"/vacancies/{vid}/candidates", json=IVAN, headers=AUTH)
    assert resp.status_code == 201 and resp.json()["vacancy_id"] == vid
    assert http.post(f"/vacancies/{vid}/candidates", json={**IVAN, "email": "bad"}, headers=AUTH).status_code == 422
    assert http.post("/vacancies/9999/candidates", json=IVAN, headers=AUTH).status_code == 404
    assert len(http.get(f"/vacancies/{vid}/candidates").json()) == 1


def test_top_report(http, vacancy):
    first, second = vacancy(title="Тестировщик")["id"], vacancy(title="Аналитик")["id"]
    for i in range(2):
        http.post(f"/vacancies/{second}/candidates", json={**IVAN, "email": f"a{i}@x.ru"}, headers=AUTH)
    http.post(f"/vacancies/{first}/candidates", json={**IVAN, "status": "offer"}, headers=AUTH)
    rows = http.get("/reports/top").json()
    assert [(r["title"], r["candidates"], r["offers"]) for r in rows] == [("Аналитик", 2, 0), ("Тестировщик", 1, 1)]
