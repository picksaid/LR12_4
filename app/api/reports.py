from fastapi import APIRouter

from .. import repository as repo
from .deps import DB

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/top")
def top_vacancies(db: DB):
    """Десять вакансий с наибольшим числом откликов."""
    return repo.top_vacancies(db)
