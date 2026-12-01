"""Результат рефакторинга: константы, маленькие функции, понятные имена, явный тип результата."""
from collections import Counter
from typing import Literal, NamedTuple, NotRequired, TypedDict

NDFL_RATE = 0.13
REMOTE_FACTOR = 0.9  # удалёнка: средняя зарплата в отчёте на 10% ниже
SENIOR_FROM = 300_000
MIDDLE_FROM = 150_000
UNKNOWN = "unknown"


class VacancyRow(TypedDict):
    id: int
    status: str
    salary_min: int
    salary_max: int
    remote: NotRequired[bool]


class Summary(NamedTuple):
    rows: list[dict]
    payroll: float
    grades: dict[str, int]


def grade_for(avg_salary: float) -> str:
    if avg_salary > SENIOR_FROM:
        return "senior"
    if avg_salary > MIDDLE_FROM:
        return "middle"
    return "junior"


def average_salary(row: VacancyRow) -> float | None:
    """Середина вилки с учётом удалёнки; None, если вилка не заполнена."""
    low, high = sorted((row["salary_min"], row["salary_max"]))
    if low <= 0:
        return None
    avg = (low + high) / 2
    return avg * REMOTE_FACTOR if row.get("remote") is True else avg


def describe(row: VacancyRow, avg: float | None) -> dict:
    if avg is None:
        return {"id": row["id"], "grade": UNKNOWN, "tax": 0, "net": 0}
    tax = avg * NDFL_RATE
    return {"id": row["id"], "grade": grade_for(avg), "tax": round(tax, 2), "net": round(avg - tax, 2)}


def classify_vacancies(rows: list[VacancyRow],
                       order_by: Literal["tax", "id"] | None = None) -> Summary:
    """Для открытых вакансий: грейд, НДФЛ и «на руки»; плюс фонд оплаты и число вакансий по грейдам."""
    result, payroll, grades = [], 0.0, Counter()
    for row in rows:
        if row["status"] != "open":
            continue
        avg = average_salary(row)
        item = describe(row, avg)
        result.append(item)
        grades[item["grade"]] += 1
        payroll += avg or 0
    if order_by == "tax":
        result.sort(key=lambda item: item["tax"], reverse=True)
    elif order_by == "id":
        result.sort(key=lambda item: item["id"])
    return Summary(result, round(payroll, 2), dict(grades))
