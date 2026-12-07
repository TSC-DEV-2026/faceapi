from fastapi import APIRouter, Path, Query

from app.api.dependencies import AdminAuth, DbSession
from app.schemas import AuditLogListOut, ClientCreate, ClientCreated, ClientOut
from app.services.audit_log_service import AuditLogService
from app.services.client_service import ClientService

router = APIRouter()


@router.post(
    "/clients",
    response_model=ClientCreated,
    status_code=201,
    summary="Criar cliente",
    description="Cria um cliente a partir do nome. Slug e limiar de match são definidos automaticamente.",
)
def create_client(_: AdminAuth, db: DbSession, payload: ClientCreate):
    return ClientService(db).create(payload)


@router.get(
    "/clients",
    response_model=list[ClientOut],
    summary="Listar clientes",
)
def list_clients(_: AdminAuth, db: DbSession):
    return ClientService(db).list()


@router.post(
    "/clients/{client_id}/deactivate",
    response_model=ClientOut,
    summary="Desativar cliente",
)
def deactivate_client(_: AdminAuth, db: DbSession, client_id: int = Path(ge=1)):
    return ClientService(db).set_active(client_id, False)


@router.post(
    "/clients/{client_id}/activate",
    response_model=ClientOut,
    summary="Reativar cliente",
)
def activate_client(_: AdminAuth, db: DbSession, client_id: int = Path(ge=1)):
    return ClientService(db).set_active(client_id, True)


@router.post(
    "/clients/{client_id}/rotate-key",
    response_model=ClientCreated,
    summary="Rotacionar API key",
)
def rotate_client_key(_: AdminAuth, db: DbSession, client_id: int = Path(ge=1)):
    return ClientService(db).rotate_api_key(client_id)


@router.get(
    "/logs",
    response_model=AuditLogListOut,
    summary="Logs de auditoria",
    description="Lista o histórico de enroll/identify (somente admin).",
)
def list_audit_logs(
    _: AdminAuth,
    db: DbSession,
    client_id: int | None = Query(default=None, ge=1, description="Filtrar por cliente"),
    action: str | None = Query(default=None, description="Filtrar: enroll ou identify"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    return AuditLogService(db).list_for_admin(
        client_id=client_id,
        action=action,
        limit=limit,
        offset=offset,
    )
