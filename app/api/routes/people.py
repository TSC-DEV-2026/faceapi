from fastapi import APIRouter, HTTPException, Path, status

from app.api.dependencies import CurrentClient, DbSession
from app.core.images import decode_base64_image
from app.schemas import EnrollRequest, IdentifyOut, IdentifyRequest, PersonListOut, PersonOut
from app.services.identify_service import IdentifyService
from app.services.people_service import PeopleService

router = APIRouter()


def _decode_photo(payload: IdentifyRequest) -> bytes:
    try:
        data, _filename, _ct = decode_base64_image(payload.photo)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return data


@router.get(
    "",
    response_model=PersonListOut,
    summary="Listar pessoas",
    description="Lista as pessoas cadastradas neste cliente.",
)
def list_people(client: CurrentClient, db: DbSession):
    return PeopleService(db).list(client)


@router.post(
    "/enroll/{group_id}",
    response_model=PersonOut,
    status_code=201,
    summary="Cadastrar pessoa",
    description="Cadastra ou atualiza uma pessoa no grupo informado (URL).",
)
def enroll_person(
    client: CurrentClient,
    db: DbSession,
    payload: EnrollRequest,
    group_id: int = Path(ge=1),
):
    blobs: list[bytes] = []
    for i, b64 in enumerate(payload.photos):
        try:
            data, _filename, _ct = decode_base64_image(b64)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"photos[{i}]: {exc}",
            ) from exc
        blobs.append(data)
    return PeopleService(db).enroll(
        client,
        group_id=group_id,
        external_id=payload.external_id,
        name=payload.name,
        photos=blobs,
    )


@router.post(
    "/identify",
    response_model=IdentifyOut,
    summary="Identificar (todos os grupos)",
    description="Identifica na base inteira do cliente.",
)
def identify_all(client: CurrentClient, db: DbSession, payload: IdentifyRequest):
    return IdentifyService(db).identify(client, _decode_photo(payload), group_id=None)


@router.post(
    "/identify/groups/{group_id}",
    response_model=IdentifyOut,
    summary="Identificar (um grupo)",
    description="Identifica somente entre pessoas ativas do grupo informado na URL.",
)
def identify_in_group(
    client: CurrentClient,
    db: DbSession,
    payload: IdentifyRequest,
    group_id: int = Path(ge=1),
):
    return IdentifyService(db).identify(client, _decode_photo(payload), group_id=group_id)


@router.post(
    "/{person_id}/deactivate",
    response_model=PersonOut,
    summary="Desativar pessoa",
)
def deactivate_person(
    client: CurrentClient,
    db: DbSession,
    person_id: int = Path(ge=1),
):
    return PeopleService(db).deactivate(client, person_id)


@router.post(
    "/{person_id}/activate",
    response_model=PersonOut,
    summary="Reativar pessoa",
)
def activate_person(
    client: CurrentClient,
    db: DbSession,
    person_id: int = Path(ge=1),
):
    return PeopleService(db).activate(client, person_id)
