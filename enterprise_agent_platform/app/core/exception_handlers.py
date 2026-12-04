from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    AgentAlreadyExistsError,
    AgentDisabledError,
    AgentNotFoundError,
    AgentVersionNotFoundError,
    AgentVersionNotPublishedError,
    DefaultAgentVersionNotFoundError,
)


def register_exception_handlers(app: FastAPI):

    @app.exception_handler(AgentNotFoundError)
    async def agent_not_found_handler(
        request: Request,
        exc: AgentNotFoundError,
    ):
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc)},
        )

    @app.exception_handler(AgentVersionNotFoundError)
    async def version_not_found_handler(
        request: Request,
        exc: AgentVersionNotFoundError,
    ):
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc)},
        )

    @app.exception_handler(AgentAlreadyExistsError)
    async def agent_conflict_handler(
        request: Request,
        exc: AgentAlreadyExistsError,
    ):
        return JSONResponse(
            status_code=409,
            content={"detail": str(exc)},
        )

    @app.exception_handler(AgentDisabledError)
    async def agent_disabled_handler(
        request: Request,
        exc: AgentDisabledError,
    ):
        return JSONResponse(
            status_code=409,
            content={"detail": str(exc)},
        )

    @app.exception_handler(AgentVersionNotPublishedError)
    async def version_not_published_handler(
        request: Request,
        exc: AgentVersionNotPublishedError,
    ):
        return JSONResponse(
            status_code=409,
            content={"detail": str(exc)},
        )

    @app.exception_handler(DefaultAgentVersionNotFoundError)
    async def default_version_not_found_handler(
        request: Request,
        exc: DefaultAgentVersionNotFoundError,
    ):
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc)},
        )