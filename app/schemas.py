from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class DepartmentIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)


class DepartmentOut(DepartmentIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class VacancyIn(BaseModel):
    department_id: int = Field(gt=0)
    title: str = Field(min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=5000)
    salary_min: int = Field(ge=0)
    salary_max: int = Field(ge=0)
    status: str = Field(pattern='^(open|closed|draft)$')
    required_skills: str = Field(min_length=1, max_length=500)

    @model_validator(mode="after")
    def check_salary_fork(self):
        # вилка «от 200 до 100» — ошибка ввода, а не данные
        if self.salary_min > self.salary_max:
            raise ValueError("salary_min must not exceed salary_max")
        return self


class VacancyOut(VacancyIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class CandidateIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str = Field(pattern=r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
    skills: str = Field(default='', max_length=500)
    status: str = Field(default='new', pattern='^(new|interview|offer|rejected)$')


class CandidateOut(CandidateIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    vacancy_id: int
    created_at: datetime


class RankItem(BaseModel):
    candidate_id: int
    score: int = Field(ge=0, le=100)
