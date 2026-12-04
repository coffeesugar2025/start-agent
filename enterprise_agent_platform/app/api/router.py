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

from fastapi import APIRouter

from app.api import agents
from app.api import health
from app.api import tenants


api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(tenants.router)
api_router.include_router(agents.router)
from app.api import tasks

api_router.include_router(tasks.router)