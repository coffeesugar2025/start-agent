from contextlib import asynccontextmanager

from fastapi import FastAPI
from app.messaging.redis_client import create_redis_client
from app.api.router import api_router
from app.core.config import settings
from app.core.logging import setup_logging
from app.database.session import close_database


@asynccontextmanager
async def lifespan(app: FastAPI):

    setup_logging()

    yield

    await close_database()

    redis_client = create_redis_client()

    app.state.redis = redis_client

    try:
        yield
    finally:
        await redis_client.aclose()


app = FastAPI(
    title=settings.app_name,

    description=(
        "Enterprise AI Agent Platform"
    ),

    version="0.1.0",

    debug=settings.debug,

    lifespan=lifespan,
)


app.include_router(
    api_router,
    prefix=settings.api_v1_prefix,
)

from app.core.exception_handlers import (
    register_exception_handlers,
)

register_exception_handlers(app)

@app.get("/")
async def root():

    return {
        "name": settings.app_name,
        "environment": settings.app_env,
        "status": "running",
    }