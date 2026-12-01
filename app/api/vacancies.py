from typing import Annotated

from fastapi import APIRouter, Query, Response

from .. import repository as repo
from ..models import Vacancy
from ..schemas import CandidateIn, CandidateOut, RankItem, VacancyIn, VacancyOut
from ..services import rank_candidates
from .deps import DB, WRITE

router = APIRouter(prefix="/vacancies")
MAX_PAGE = 200


@router.get("", response_model=list[VacancyOut], tags=["vacancies"])
def list_vacancies(db: DB, limit: Annotated[int, Query(ge=1, le=MAX_PAGE)] = 50,
                   offset: Annotated[int, Query(ge=0)] = 0):
    return repo.vacancies_page(db, limit, offset)


@router.post("", response_model=VacancyOut, status_code=201, tags=["vacancies"], dependencies=WRITE)
def create_vacancy(data: VacancyIn, db: DB):
    repo.require_department(db, data.department_id)
    return repo.save(db, Vacancy(**data.model_dump()))


@router.get("/{vacancy_id}", response_model=VacancyOut, tags=["vacancies"])
def read_vacancy(vacancy_id: int, db: DB):
    return repo.vacancy_or_404(db, vacancy_id)


@router.put("/{vacancy_id}", response_model=VacancyOut, tags=["vacancies"], dependencies=WRITE)
def update_vacancy(vacancy_id: int, data: VacancyIn, db: DB):
    vac = repo.vacancy_or_404(db, vacancy_id)
    repo.require_department(db, data.department_id)
    for name, value in data.model_dump().items():
        setattr(vac, name, value)
    db.commit()
    return vac


@router.delete("/{vacancy_id}", status_code=204, tags=["vacancies"], dependencies=WRITE)
def delete_vacancy(vacancy_id: int, db: DB):
    db.delete(repo.vacancy_or_404(db, vacancy_id))
    db.commit()
    return Response(status_code=204)


@router.get("/{vacancy_id}/candidates", response_model=list[CandidateOut], tags=["candidates"])
def list_candidates(vacancy_id: int, db: DB):
    return repo.vacancy_or_404(db, vacancy_id).candidates


@router.post("/{vacancy_id}/candidates", response_model=CandidateOut, status_code=201,
             tags=["candidates"], dependencies=WRITE)
def apply(vacancy_id: int, data: CandidateIn, db: DB):
    return repo.add_candidate(db, repo.vacancy_or_404(db, vacancy_id), data.model_dump())


@router.get("/{vacancy_id}/ranking", response_model=list[RankItem], tags=["vacancies"])
def ranking(vacancy_id: int, db: DB):
    """Кандидаты по доле требуемых навыков, которые у них есть."""
    vac = repo.vacancy_or_404(db, vacancy_id)
    ranked = rank_candidates(vac.required_skills, [(c.id, c.skills) for c in vac.candidates])
    return [RankItem(candidate_id=cid, score=score) for cid, score in ranked]
