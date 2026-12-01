from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .conf import DB_URL


class Base(DeclarativeBase):
    pass


def build_engine(url: str):
    if not url.startswith("sqlite"):
        return create_engine(url, pool_pre_ping=True, pool_size=5)
    eng = create_engine(url, connect_args={"check_same_thread": False})

    # SQLite по умолчанию не проверяет внешние ключи — включаю, чтобы вести себя как PostgreSQL
    @event.listens_for(eng, "connect")
    def _fk_on(dbapi_conn, _):
        dbapi_conn.execute("PRAGMA foreign_keys=ON")

    return eng


engine = build_engine(DB_URL)
SessionFactory = sessionmaker(bind=engine, expire_on_commit=False)
