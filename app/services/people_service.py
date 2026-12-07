from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.face.embedder import embedding_from_bytes
from app.face.fusion import fuse_embeddings
from app.face import registry_cache
from app.models.client import Client
from app.models.person import Person
from app.repositories.client_repository import ClientRepository
from app.repositories.person_repository import FaceEmbeddingRepository, PersonRepository
from app.schemas import PersonListOut, PersonOut
from app.services.audit_log_service import AuditLogService
from app.services.group_service import GroupService

# Limite só em memória (request); nada é persistido como imagem.
_MAX_PHOTO_BYTES = 10 * 1024 * 1024


class PeopleService:
    def __init__(self, db: Session):
        self.db = db
        self.people = PersonRepository(db)
        self.embeddings = FaceEmbeddingRepository(db)
        self.clients = ClientRepository(db)
        self.groups = GroupService(db)
        self.audit = AuditLogService(db)
        self.settings = get_settings()

    def _to_out(self, person: Person) -> PersonOut:
        return PersonOut(
            id=person.id,
            group_id=person.group_id,
            external_id=person.external_id,
            name=person.name,
            active=person.active,
            ready=person.embedding is not None,
            created_at=person.created_at,
        )

    def list(self, client: Client) -> PersonListOut:
        items = [self._to_out(p) for p in self.people.list(client.id, active_only=False)]
        return PersonListOut(items=items, total=len(items))

    def enroll(
        self,
        client: Client,
        *,
        group_id: int,
        external_id: str,
        name: str,
        photos: list[bytes],
    ) -> PersonOut:
        if not photos:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="envie ao menos uma foto")

        group = self.groups.require_owned(client, group_id)

        external_id = external_id.strip()
        name = name.strip()
        if not external_id or not name:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="external_id e name obrigatórios")

        person = self.people.get_by_external(client.id, group.id, external_id)
        enroll_updated = person is not None
        if person is None:
            person = self.people.create(
                Person(
                    client_id=client.id,
                    group_id=group.id,
                    external_id=external_id,
                    name=name,
                    active=True,
                )
            )
        else:
            person.name = name
            person.active = True
            person = self.people.save(person)

        vectors = []
        last_err: Exception | None = None
        for data in photos:
            try:
                if not data:
                    raise ValueError("imagem vazia")
                if len(data) > _MAX_PHOTO_BYTES:
                    raise ValueError("imagem excede 10 MB")
                vectors.append(embedding_from_bytes(data))
            except Exception as exc:  # noqa: BLE001
                last_err = exc
                continue

        if not vectors:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"nenhuma foto utilizável: {last_err}",
            )

        fused = fuse_embeddings(vectors)
        vector = [float(x) for x in fused.tolist()]
        if len(vector) != self.settings.embedding_dim:
            raise HTTPException(status_code=500, detail="falha ao processar cadastro")

        self.embeddings.upsert(
            person_id=person.id,
            client_id=client.id,
            vector=vector,
            dim=self.settings.embedding_dim,
            model_name=self.settings.embedding_model_name,
            model_version=self.settings.embedding_model_version,
        )
        self.clients.bump_registry_version(client)
        registry_cache.invalidate(client.id)

        person = self.people.get(person.id, client.id)
        assert person is not None
        self.audit.log_enroll(
            client,
            group_id=group.id,
            person_id=person.id,
            external_id=person.external_id,
            person_name=person.name,
            photos_received=len(photos),
            photos_used=len(vectors),
            enroll_updated=enroll_updated,
        )
        return self._to_out(person)

    def deactivate(self, client: Client, person_id: int) -> PersonOut:
        return self._set_active(client, person_id, False)

    def activate(self, client: Client, person_id: int) -> PersonOut:
        return self._set_active(client, person_id, True)

    def _set_active(self, client: Client, person_id: int, active: bool) -> PersonOut:
        person = self.people.get(person_id, client.id)
        if person is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="pessoa não encontrada")
        person.active = active
        person = self.people.save(person)
        self.clients.bump_registry_version(client)
        registry_cache.invalidate(client.id)
        return self._to_out(person)
