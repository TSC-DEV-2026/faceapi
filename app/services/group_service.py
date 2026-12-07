from __future__ import annotations

import re
import unicodedata

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.client import Client
from app.models.group import Group
from app.repositories.group_repository import GroupRepository
from app.schemas import GroupCreate, GroupListOut, GroupOut

DEFAULT_GROUP_NAME = "Geral"


def slugify(name: str, *, max_len: int = 80) -> str:
    text = unicodedata.normalize("NFKD", name)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    if not text:
        text = "group"
    return (text[:max_len].rstrip("-") or "group")


class GroupService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = GroupRepository(db)

    def _unique_slug(self, client_id: int, name: str) -> str:
        base = slugify(name)
        candidate = base
        n = 2
        while self.repo.get_by_slug(client_id, candidate):
            suffix = f"-{n}"
            candidate = f"{base[: 80 - len(suffix)]}{suffix}"
            n += 1
            if n > 10_000:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="não foi possível gerar slug único para o grupo",
                )
        return candidate

    def create_default_for_client(self, client: Client) -> Group:
        """Chamado na criação do cliente — um grupo padrão por tenant."""
        return self.repo.create(
            Group(
                client_id=client.id,
                name=DEFAULT_GROUP_NAME,
                slug=self._unique_slug(client.id, DEFAULT_GROUP_NAME),
            )
        )

    def create(self, client: Client, payload: GroupCreate) -> GroupOut:
        name = payload.name.strip()
        if not name:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="name obrigatório")
        group = self.repo.create(
            Group(
                client_id=client.id,
                name=name,
                slug=self._unique_slug(client.id, name),
            )
        )
        return GroupOut.model_validate(group)

    def list(self, client: Client) -> GroupListOut:
        items = [GroupOut.model_validate(g) for g in self.repo.list(client.id)]
        return GroupListOut(items=items, total=len(items))

    def require_owned(self, client: Client, group_id: int) -> Group:
        group = self.repo.get(group_id, client.id)
        if group is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="grupo não encontrado")
        return group
