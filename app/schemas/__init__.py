from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ClientCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)


class ClientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    name: str
    slug: str
    api_key_prefix: str
    active: bool
    match_threshold: float | None = Field(validation_alias="cosine_threshold")
    revision: int = Field(validation_alias="registry_version")
    created_at: datetime


class ClientCreated(ClientOut):
    """Inclui a API key — só nesta resposta de criação."""

    api_key: str


class GroupCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)


class GroupOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    client_id: int
    name: str
    slug: str
    created_at: datetime


class GroupListOut(BaseModel):
    items: list[GroupOut]
    total: int


class PersonOut(BaseModel):
    id: int
    group_id: int
    external_id: str
    name: str
    active: bool
    ready: bool = False
    created_at: datetime

    model_config = {"from_attributes": True}


class PersonListOut(BaseModel):
    items: list[PersonOut]
    total: int


class EnrollRequest(BaseModel):
    external_id: str = Field(min_length=1, max_length=120)
    name: str = Field(min_length=1, max_length=200)
    photos: list[str] = Field(min_length=1, description="Lista de imagens em base64 (ou data URL)")


class IdentifyRequest(BaseModel):
    photo: str = Field(min_length=1, description="Imagem em base64 (ou data URL)")


class IdentifyOut(BaseModel):
    matched: bool
    person_id: int | None = None
    external_id: str | None = None
    name: str | None = None
    score: float
    second_score: float | None = None
    margin_ok: bool
    threshold: float
    client_id: int
    group_id: int | None = None
    base_size: int


class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    client_id: int
    client_slug: str
    api_key_prefix: str
    action: str
    group_id: int | None = None
    person_id: int | None = None
    external_id: str | None = None
    person_name: str | None = None
    photos_received: int | None = None
    photos_used: int | None = None
    enroll_updated: bool | None = None
    matched: bool | None = None
    score: float | None = None
    second_score: float | None = None
    margin_ok: bool | None = None
    threshold: float | None = None
    base_size: int | None = None
    status: str
    detail: str | None = None
    created_at: datetime


class AuditLogListOut(BaseModel):
    items: list[AuditLogOut]
    total: int


class HealthOut(BaseModel):
    status: str
    database: str
    vision: str
