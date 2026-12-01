# ЛР 12. Разработка приложения с помощью ИИ

Выполнил: Борисов Михаил Юрьевич, группа 221331.
Вариант 4: HR-система: отделы, вакансии, кандидаты.

## О проекте

REST API на FastAPI + SQLAlchemy 2.0. Отдел (`Department`) → вакансии (`Vacancy`) → кандидаты (`Candidate`).
Изменяющие запросы требуют заголовок `X-API-Key`. Схема создаётся миграциями Alembic; в Docker — PostgreSQL 16,
локально — SQLite. Для каждой вакансии считается рейтинг кандидатов по совпадению навыков.

## Выполненные задания

| № | Задание | Где |
|---|---|---|
| 1 | CRUD с валидацией Pydantic | `app/api/`, `app/schemas.py` |
| 2 | Тесты и покрытие | `tests/` |
| 3 | Рефакторинг плохого кода | `bad_code/`, `docs/ai_notes.md` |
| 4 | Docker + PostgreSQL, настройки из окружения | `Dockerfile`, `docker-compose.yml`, `.env.example` |
| 5 | Объяснение бизнес-логики (рейтинг кандидатов) | `app/services.py`, `docs/ai_notes.md` |
| 6 | Документация | `README.md`, Swagger на `/docs` |
| 7 | Миграции: связи, индексы | `migrations/versions/0001_init.py` |
| 8 | Поиск и исправление уязвимостей | `app/api/deps.py`, `docs/ai_notes.md` |
| 9 | SQL-отчёт: топ-10 вакансий по откликам | `app/reports.sql` |
| 10 | Regex: ИНН физлица | `regex_check.py` |

## API

| Метод | Путь | Нужен ключ |
|---|---|---|
| GET | `/health` | — |
| GET / POST | `/departments` | POST |
| GET / POST | `/vacancies` (`limit`, `offset`) | POST |
| GET / PUT / DELETE | `/vacancies/{id}` | PUT, DELETE |
| GET / POST | `/vacancies/{id}/candidates` | POST |
| GET | `/vacancies/{id}/ranking` | — |
| GET | `/reports/top` | — |

## Структура

```
app/
  main.py          # приложение и роутеры
  __main__.py      # python -m app: миграции, затем uvicorn
  api/             # departments.py, vacancies.py, reports.py, deps.py (сессия, проверка ключа)
  repository.py    # запросы к БД
  services.py      # рейтинг кандидатов
  models.py, schemas.py, storage.py, conf.py, reports.sql
migrations/        # Alembic
bad_code/          # задание 3
docs/ai_notes.md   # задания 3, 5, 8, 9
```

## Как запустить (Docker)

```bash
git clone https://github.com/picksaid/LR12_4.git
cd LR12_4
cp .env.example .env
docker compose up -d --build
```

Swagger — http://localhost:8000/docs. Контейнер запускается командой `python -m app`: сначала
`alembic upgrade head`, потом uvicorn.

```bash
curl -X POST localhost:8000/departments -H "X-API-Key: dev-key" -H "Content-Type: application/json" \
  -d '{"name":"Разработка"}'
```

## Локально (SQLite)

```bash
pip install -r requirements.txt
python -m app
```

## Проверка

```bash
pytest
python regex_check.py
```

Каждый тест получает свою SQLite-базу во временной папке.

Итог прогона: 39 passed, покрытие `app` — 93%.
