import hmac
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from .. import conf
from ..storage import SessionFactory


def get_session() -> Iterator[Session]:
    session = SessionFactory()
    try:
        yield session
    finally:
        session.close()


def check_key(x_api_key: Annotated[str, Header()] = "") -> None:
    # сравниваю байты: compare_digest на str с кириллицей бросает TypeError
    if not hmac.compare_digest(x_api_key.encode(), conf.API_KEY.encode()):
        raise HTTPException(401, "invalid or missing X-API-Key")


DB = Annotated[Session, Depends(get_session)]
WRITE = [Depends(check_key)]
