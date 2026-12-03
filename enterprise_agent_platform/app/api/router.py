from fastapi import APIRouter

from app.api import health, tenants


api_router = APIRouter()

api_router.include_router(
    health.router,
    tags=["Health"],
)

api_router.include_router(
    tenants.router,
)