from fastapi import APIRouter

from app.api.routes import admin, groups, health, people

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(groups.router, prefix="/groups", tags=["groups"])
api_router.include_router(people.router, prefix="/people", tags=["people"])
