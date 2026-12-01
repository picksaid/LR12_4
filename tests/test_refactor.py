import pytest

from bad_code.legacy import proc
from bad_code.refactored import classify_vacancies

ROWS = [
    {"id": 1, "status": "open", "salary_min": 100000, "salary_max": 200000},
    {"id": 2, "status": "open", "salary_min": 400000, "salary_max": 500000, "remote": True},
    {"id": 3, "status": "open", "salary_min": 10000, "salary_max": 20000},
    {"id": 4, "status": "closed", "salary_min": 1, "salary_max": 1},
    {"id": 5, "status": "open", "salary_min": 0, "salary_max": 100},
    {"id": 6, "status": "open", "salary_min": 380000, "salary_max": 250000},
    {"id": 7, "status": "draft", "salary_min": 50000, "salary_max": 90000},
]


@pytest.mark.parametrize("order", [None, "tax", "id"])
def test_same_behaviour(order):
    rows, payroll, grades = proc(ROWS, order)
    assert tuple(classify_vacancies(ROWS, order)) == (rows, payroll, grades)


def test_summary_values():
    summary = classify_vacancies(ROWS, "tax")
    assert summary.grades == {"junior": 2, "senior": 2, "unknown": 1}
    assert summary.rows[0]["id"] == 2  # 405 000 после поправки на удалёнку — самый большой налог
    assert summary.payroll == 150000 + 405000 + 15000 + 315000
