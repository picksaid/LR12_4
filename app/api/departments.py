from fastapi import APIRouter

from .. import repository as repo
from ..schemas import DepartmentIn, DepartmentOut
from .deps import DB, WRITE

router = APIRouter(prefix="/departments", tags=["departments"])


@router.get("", response_model=list[DepartmentOut])
def list_departments(db: DB):
    return repo.departments(db)


@router.post("", response_model=DepartmentOut, status_code=201, dependencies=WRITE)
def create_department(data: DepartmentIn, db: DB):
    return repo.add_department(db, data.name)
