from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


class AuditLogRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, row: AuditLog) -> AuditLog:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list(
        self,
        *,
        client_id: int | None = None,
        action: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[AuditLog]:
        q = self.db.query(AuditLog)
        if client_id is not None:
            q = q.filter(AuditLog.client_id == client_id)
        if action:
            q = q.filter(AuditLog.action == action)
        return (
            q.order_by(AuditLog.id.desc())
            .offset(max(0, offset))
            .limit(min(max(1, limit), 200))
            .all()
        )

    def count(self, *, client_id: int | None = None, action: str | None = None) -> int:
        q = self.db.query(AuditLog)
        if client_id is not None:
            q = q.filter(AuditLog.client_id == client_id)
        if action:
            q = q.filter(AuditLog.action == action)
        return int(q.count())
