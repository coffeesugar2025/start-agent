import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.database import get_db_session
from app.dependencies.tenant import get_current_tenant_id
from app.schemas.agent import (
    AgentDefinitionCreate,
    AgentDefinitionResponse, AgentVersionResponse,
)
from app.services.agent_registry_service import AgentRegistryService

router = APIRouter(
    prefix="/agents",
    tags=["Agents"],
)


@router.post(
    "",
    response_model=AgentDefinitionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_agent(
    payload: AgentDefinitionCreate,
    tenant_id: uuid.UUID = Depends(get_current_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):

    service = AgentRegistryService(session)

    return await service.register_agent(
        tenant_id=tenant_id,
        name=payload.name,
        slug=payload.slug,
        description=payload.description,
        category=payload.category,
    )
def get_agent_registry(
    session: AsyncSession = Depends(get_db_session),
) -> AgentRegistryService:

    return AgentRegistryService(session)

from app.schemas.agent import AgentListResponse


@router.get(
    "",
    response_model=AgentListResponse,
)
async def list_agents(
    offset: int = 0,
    limit: int = 20,
    tenant_id: uuid.UUID = Depends(get_current_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):

    limit = min(max(limit, 1), 100)
    offset = max(offset, 0)

    service = AgentRegistryService(session)

    return await service.list_agents(
        tenant_id=tenant_id,
        offset=offset,
        limit=limit,
    )

@router.get(
    "/{agent_id}",
    response_model=AgentDefinitionResponse,
)
async def get_agent(
    agent_id: uuid.UUID,
    tenant_id: uuid.UUID = Depends(get_current_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):

    service = AgentRegistryService(session)

    return await service.get_agent(
        tenant_id=tenant_id,
        agent_id=agent_id,
    )

@router.post(
    "/{agent_id}/enable",
    response_model=AgentDefinitionResponse,
)
async def enable_agent(
    agent_id: uuid.UUID,
    tenant_id: uuid.UUID = Depends(get_current_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):

    service = AgentRegistryService(session)

    return await service.enable_agent(
        tenant_id=tenant_id,
        agent_id=agent_id,
    )


@router.post(
    "/{agent_id}/disable",
    response_model=AgentDefinitionResponse,
)
async def disable_agent(
    agent_id: uuid.UUID,
    tenant_id: uuid.UUID = Depends(get_current_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):

    service = AgentRegistryService(session)

    return await service.disable_agent(
        tenant_id=tenant_id,
        agent_id=agent_id,
    )

from app.schemas.agent import AgentVersionListResponse


@router.get(
    "/{agent_id}/versions",
    response_model=AgentVersionListResponse,
)
async def list_agent_versions(
    agent_id: uuid.UUID,
    offset: int = 0,
    limit: int = 20,
    tenant_id: uuid.UUID = Depends(get_current_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):

    limit = min(max(limit, 1), 100)
    offset = max(offset, 0)

    service = AgentRegistryService(session)

    return await service.list_versions(
        tenant_id=tenant_id,
        agent_id=agent_id,
        offset=offset,
        limit=limit,
    )

@router.get(
    "/{agent_id}/versions/default",
    response_model=AgentVersionResponse,
)
async def get_default_agent_version(
    agent_id: uuid.UUID,
    tenant_id: uuid.UUID = Depends(get_current_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):

    service = AgentRegistryService(session)

    result = await service.resolve(
        tenant_id=tenant_id,
        agent_id=agent_id,
        version=None,
    )

    return result["version"]

from fastapi import Query


@router.get(
    "/{agent_id}/resolve",
    response_model=AgentVersionResponse,
)
async def resolve_agent(
    agent_id: uuid.UUID,
    version: str | None = Query(default=None),
    tenant_id: uuid.UUID = Depends(get_current_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):

    service = AgentRegistryService(session)

    result = await service.resolve(
        tenant_id=tenant_id,
        agent_id=agent_id,
        version=version,
    )

    return result["version"]