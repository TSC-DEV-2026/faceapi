from collections.abc import Generator
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import constant_time_equals, hash_api_key
from app.db.session import SessionLocal
from app.models.client import Client
from app.repositories.client_repository import ClientRepository


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


DbSession = Annotated[Session, Depends(get_db)]


def require_admin(
    x_admin_key: Annotated[str | None, Header(alias="X-Admin-Key")] = None,
) -> None:
    settings = get_settings()
    if not x_admin_key or not constant_time_equals(x_admin_key, settings.admin_api_key):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Admin key inválida")


AdminAuth = Annotated[None, Depends(require_admin)]


def get_current_client(
    db: DbSession,
    x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
) -> Client:
    if not x_api_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="X-API-Key obrigatória")
    client = ClientRepository(db).get_by_key_hash(hash_api_key(x_api_key))
    if client is None or not client.active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="API key inválida ou cliente inativo")
    return client


CurrentClient = Annotated[Client, Depends(get_current_client)]
