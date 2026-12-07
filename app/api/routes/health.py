from fastapi import APIRouter, HTTPException, status
from sqlalchemy import text

from app.api.dependencies import DbSession
from app.face.insightface_app import is_face_app_ready
from app.schemas import HealthOut

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthOut,
    summary="Health check",
    description="Verifica API, Postgres e motor facial.",
)
def health(db: DbSession):
    db_status = "ok"
    try:
        db.execute(text("SELECT 1"))
    except Exception:  # noqa: BLE001
        db_status = "error"

    vision_status = "ok" if is_face_app_ready() else "cold"

    if db_status != "ok":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=HealthOut(status="unavailable", database=db_status, vision=vision_status).model_dump(),
        )
    return HealthOut(status="ok", database=db_status, vision=vision_status)
