from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.models.client import Client
from app.repositories.audit_log_repository import AuditLogRepository
from app.schemas import AuditLogListOut, AuditLogOut


class AuditLogService:
    def __init__(self, db: Session):
        self.repo = AuditLogRepository(db)

    def list_for_admin(
        self,
        *,
        client_id: int | None = None,
        action: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> AuditLogListOut:
        if action is not None and action not in ("enroll", "identify"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="action deve ser enroll ou identify",
            )
        items = self.repo.list(client_id=client_id, action=action, limit=limit, offset=offset)
        total = self.repo.count(client_id=client_id, action=action)
        return AuditLogListOut(
            items=[AuditLogOut.model_validate(row) for row in items],
            total=total,
        )

    def log_enroll(
        self,
        client: Client,
        *,
        group_id: int,
        person_id: int,
        external_id: str,
        person_name: str,
        photos_received: int,
        photos_used: int,
        enroll_updated: bool,
    ) -> None:
        self._safe_create(
            AuditLog(
                client_id=client.id,
                client_slug=client.slug,
                api_key_prefix=client.api_key_prefix,
                action="enroll",
                group_id=group_id,
                person_id=person_id,
                external_id=external_id,
                person_name=person_name,
                photos_received=photos_received,
                photos_used=photos_used,
                enroll_updated=enroll_updated,
                status="ok",
                detail="pessoa atualizada" if enroll_updated else "pessoa cadastrada",
            )
        )

    def log_identify(
        self,
        client: Client,
        *,
        group_id: int | None,
        matched: bool,
        person_id: int | None,
        external_id: str | None,
        person_name: str | None,
        score: float,
        second_score: float | None,
        margin_ok: bool,
        threshold: float,
        base_size: int,
    ) -> None:
        if matched:
            detail = f"match {person_name or external_id} score={score:.4f}"
        else:
            detail = f"sem match score={score:.4f} margin_ok={margin_ok}"
        self._safe_create(
            AuditLog(
                client_id=client.id,
                client_slug=client.slug,
                api_key_prefix=client.api_key_prefix,
                action="identify",
                group_id=group_id,
                person_id=person_id,
                external_id=external_id,
                person_name=person_name,
                matched=matched,
                score=score,
                second_score=second_score,
                margin_ok=margin_ok,
                threshold=threshold,
                base_size=base_size,
                status="ok",
                detail=detail,
            )
        )

    def _safe_create(self, row: AuditLog) -> None:
        """Log não deve derrubar enroll/identify."""
        try:
            self.repo.create(row)
        except Exception as exc:  # noqa: BLE001
            from app.core.logger import get_logger

            get_logger("app.audit").warning("falha ao gravar log: %s", exc)
