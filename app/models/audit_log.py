from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AuditLog(Base):
    """Rastreio de enroll / identify por cliente (API key)."""

    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    client_id: Mapped[int] = mapped_column(
        ForeignKey("clients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # Snapshot de quem chamou (tenant da X-API-Key)
    client_slug: Mapped[str] = mapped_column(String(80), nullable=False)
    api_key_prefix: Mapped[str] = mapped_column(String(16), nullable=False)

    action: Mapped[str] = mapped_column(String(32), nullable=False, index=True)  # enroll | identify
    group_id: Mapped[int | None] = mapped_column(
        ForeignKey("groups.id", ondelete="SET NULL"), nullable=True, index=True
    )

    # Pessoa envolvida (cadastrada ou reconhecida)
    person_id: Mapped[int | None] = mapped_column(
        ForeignKey("people.id", ondelete="SET NULL"), nullable=True, index=True
    )
    external_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    person_name: Mapped[str | None] = mapped_column(String(200), nullable=True)

    # Enroll
    photos_received: Mapped[int | None] = mapped_column(Integer, nullable=True)
    photos_used: Mapped[int | None] = mapped_column(Integer, nullable=True)
    enroll_updated: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    # Identify / match
    matched: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    score: Mapped[float | None] = mapped_column(Float, nullable=True)
    second_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    margin_ok: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    threshold: Mapped[float | None] = mapped_column(Float, nullable=True)
    base_size: Mapped[int | None] = mapped_column(Integer, nullable=True)

    status: Mapped[str] = mapped_column(String(16), nullable=False, default="ok")  # ok | error
    detail: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )
