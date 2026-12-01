"""python -m app: применить миграции и запустить API (так стартует контейнер)."""
from pathlib import Path

import uvicorn
from alembic import command
from alembic.config import Config

from . import conf

ALEMBIC_INI = Path(__file__).resolve().parent.parent / "alembic.ini"


def main() -> None:
    command.upgrade(Config(str(ALEMBIC_INI)), "head")
    uvicorn.run("app.main:app", host=conf.HOST, port=conf.PORT)


if __name__ == "__main__":
    main()
