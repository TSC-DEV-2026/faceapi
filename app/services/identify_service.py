from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.face.embedder import embedding_from_bytes
from app.face.matcher import RegistryEntry, match_embeddings
from app.face import registry_cache
from app.models.client import Client
from app.repositories.client_repository import ClientRepository
from app.repositories.person_repository import FaceEmbeddingRepository
from app.schemas import IdentifyOut
from app.services.audit_log_service import AuditLogService
from app.services.group_service import GroupService


class IdentifyService:
    def __init__(self, db: Session):
        self.db = db
        self.embeddings = FaceEmbeddingRepository(db)
        self.clients = ClientRepository(db)
        self.groups = GroupService(db)
        self.audit = AuditLogService(db)
        self.settings = get_settings()

    def _threshold(self, client: Client) -> float:
        if client.cosine_threshold is not None:
            return float(client.cosine_threshold)
        return self.settings.default_cosine_threshold

    def _registry(self, client: Client, group_id: int | None) -> list[RegistryEntry]:
        cached = registry_cache.get(client.id, client.registry_version, group_id)
        if cached is not None:
            return cached

        rows = self.embeddings.list_active_registry(client.id, group_id=group_id)
        registry: list[RegistryEntry] = [
            (person.id, person.external_id, person.name, emb.embedding) for person, emb in rows
        ]
        registry_cache.put(client.id, client.registry_version, registry, group_id)
        return registry

    def identify(
        self,
        client: Client,
        photo_bytes: bytes,
        *,
        group_id: int | None = None,
    ) -> IdentifyOut:
        # Recarrega client para pegar registry_version atual
        fresh = self.clients.get(client.id)
        if fresh is None or not fresh.active:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="cliente inativo")

        if group_id is not None:
            self.groups.require_owned(fresh, group_id)

        try:
            query = embedding_from_bytes(photo_bytes)
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"rosto não detectado: {exc}",
            ) from exc

        registry = self._registry(fresh, group_id)
        threshold = self._threshold(fresh)
        result = match_embeddings(
            query,
            registry,
            threshold=threshold,
            margin=self.settings.match_margin,
        )
        matched = result.person_id is not None
        out = IdentifyOut(
            matched=matched,
            person_id=result.person_id,
            external_id=result.external_id,
            name=result.name,
            score=result.cosine,
            second_score=result.second_cosine,
            margin_ok=result.margin_ok,
            threshold=threshold,
            client_id=fresh.id,
            group_id=group_id,
            base_size=len(registry),
        )
        self.audit.log_identify(
            fresh,
            group_id=group_id,
            matched=matched,
            person_id=result.person_id,
            external_id=result.external_id,
            person_name=result.name,
            score=result.cosine,
            second_score=result.second_cosine,
            margin_ok=result.margin_ok,
            threshold=threshold,
            base_size=len(registry),
        )
        return out
