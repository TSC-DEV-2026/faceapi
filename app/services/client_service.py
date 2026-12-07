from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import generate_api_key, hash_api_key
from app.models.client import Client
from app.repositories.client_repository import ClientRepository
from app.schemas import ClientCreate, ClientCreated, ClientOut
from app.services.group_service import GroupService, slugify


def _slugify(name: str, *, max_len: int = 80) -> str:
    """Slug de cliente — reutiliza a mesma normalização dos grupos."""
    out = slugify(name, max_len=max_len)
    return "client" if out == "group" else out


class ClientService:
    def __init__(self, db: Session):
        self.repo = ClientRepository(db)

    def _unique_slug(self, name: str) -> str:
        base = _slugify(name)
        candidate = base
        n = 2
        while self.repo.get_by_slug(candidate):
            suffix = f"-{n}"
            candidate = f"{base[: 80 - len(suffix)]}{suffix}"
            n += 1
            if n > 10_000:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="não foi possível gerar slug único",
                )
        return candidate

    def create(self, payload: ClientCreate) -> ClientCreated:
        name = payload.name.strip()
        if not name:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="name obrigatório")
        raw = generate_api_key()
        client = Client(
            name=name,
            slug=self._unique_slug(name),
            api_key_hash=hash_api_key(raw),
            api_key_prefix=raw[:12],
            active=True,
            cosine_threshold=None,
            registry_version=0,
        )
        client = self.repo.create(client)
        GroupService(self.repo.db).create_default_for_client(client)
        data = ClientOut.model_validate(client).model_dump()
        return ClientCreated(**data, api_key=raw)

    def list(self) -> list[ClientOut]:
        return [ClientOut.model_validate(c) for c in self.repo.list()]

    def set_active(self, client_id: int, active: bool) -> ClientOut:
        client = self.repo.get(client_id)
        if client is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="cliente não encontrado")
        client.active = active
        return ClientOut.model_validate(self.repo.save(client))

    def rotate_api_key(self, client_id: int) -> ClientCreated:
        """Gera nova API key; a anterior deixa de funcionar imediatamente."""
        client = self.repo.get(client_id)
        if client is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="cliente não encontrado")
        raw = generate_api_key()
        client.api_key_hash = hash_api_key(raw)
        client.api_key_prefix = raw[:12]
        client = self.repo.save(client)
        data = ClientOut.model_validate(client).model_dump()
        return ClientCreated(**data, api_key=raw)
