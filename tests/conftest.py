import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.api.deps import get_session
from app.main import app
from app.storage import Base, build_engine

AUTH = {"X-API-Key": "dev-key"}

VACANCY = {
    "title": "Python-разработчик",
    "description": "Backend",
    "salary_min": 100_000,
    "salary_max": 200_000,
    "status": "open",
    "required_skills": "python, sql, docker",
}


@pytest.fixture()
def http(tmp_path):
    # отдельный файл SQLite на каждый тест: внешние ключи включены, как в рабочей конфигурации
    engine = build_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)

    def session():
        s = factory()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_session] = session
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture()
def dept(http):
    return http.post("/departments", json={"name": "Разработка"}, headers=AUTH).json()["id"]


@pytest.fixture()
def vacancy(http, dept):
    def create(**changes):
        resp = http.post("/vacancies", json={**VACANCY, "department_id": dept, **changes}, headers=AUTH)
        assert resp.status_code == 201, resp.text
        return resp.json()

    return create
