from fastapi import APIRouter

from app.api.dependencies import CurrentClient, DbSession
from app.schemas import GroupCreate, GroupListOut, GroupOut
from app.services.group_service import GroupService

router = APIRouter()


@router.get(
    "",
    response_model=GroupListOut,
    summary="Listar grupos",
    description="Lista os grupos do cliente autenticado.",
)
def list_groups(client: CurrentClient, db: DbSession):
    return GroupService(db).list(client)


@router.post(
    "",
    response_model=GroupOut,
    status_code=201,
    summary="Criar grupo",
    description="Cria um novo grupo para o cliente.",
)
def create_group(client: CurrentClient, db: DbSession, payload: GroupCreate):
    return GroupService(db).create(client, payload)
