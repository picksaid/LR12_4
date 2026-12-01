"""Запросы к БД, которые нужны эндпоинтам. Здесь же — проверки существования."""
from pathlib import Path

from fastapi import HTTPException
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .models import Candidate, Department, Vacancy

TOP_SQL = text(Path(__file__).with_name("reports.sql").read_text(encoding="utf-8"))


def departments(s: Session) -> list[Department]:
    return list(s.scalars(select(Department).order_by(Department.id)))


def add_department(s: Session, name: str) -> Department:
    dep = Department(name=name)
    s.add(dep)
    try:
        s.commit()
    except IntegrityError:
        s.rollback()
        raise HTTPException(409, "department already exists") from None
    return dep


def require_department(s: Session, department_id: int) -> None:
    if s.get(Department, department_id) is None:
        raise HTTPException(422, f"department {department_id} not found")


def vacancy_or_404(s: Session, vacancy_id: int) -> Vacancy:
    vac = s.get(Vacancy, vacancy_id)
    if vac is None:
        raise HTTPException(404, f"vacancy {vacancy_id} not found")
    return vac


def vacancies_page(s: Session, limit: int, offset: int) -> list[Vacancy]:
    return list(s.scalars(select(Vacancy).order_by(Vacancy.id).offset(offset).limit(limit)))


def save(s: Session, obj):
    s.add(obj)
    s.commit()
    return obj


def add_candidate(s: Session, vacancy: Vacancy, fields: dict) -> Candidate:
    return save(s, Candidate(vacancy_id=vacancy.id, **fields))


def top_vacancies(s: Session) -> list[dict]:
    return [dict(row) for row in s.execute(TOP_SQL).mappings()]
