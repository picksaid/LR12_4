from contextlib import asynccontextmanager

from fastapi import FastAPI

from .api import departments, reports, vacancies
from .storage import Base, engine


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # для запуска без Docker на SQLite; в контейнере схему создаёт alembic (python -m app)
    if engine.url.get_backend_name() == "sqlite":
        Base.metadata.create_all(engine)
    yield


app = FastAPI(title="HR API", description="Отделы, вакансии, кандидаты", version="1.0.0", lifespan=lifespan)
app.include_router(departments.router)
app.include_router(vacancies.router)
app.include_router(reports.router)


@app.get("/health", tags=["service"])
def health():
    return {"status": "ok"}
