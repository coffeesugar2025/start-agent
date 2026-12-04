import uuid
from unittest.mock import AsyncMock

import pytest

from app.core.exceptions import (
    AgentDisabledError,
    AgentNotFoundError,
    DefaultAgentVersionNotFoundError,
)
from app.services.agent_registry_service import AgentRegistryService


@pytest.mark.asyncio
async def test_get_agent_not_found():

    session = AsyncMock()
    service = AgentRegistryService(session)

    service.agent_repository.get_by_id = AsyncMock(
        return_value=None
    )

    with pytest.raises(AgentNotFoundError):
        await service.get_agent(
            tenant_id=uuid.uuid4(),
            agent_id=uuid.uuid4(),
        )


@pytest.mark.asyncio
async def test_resolve_disabled_agent():

    session = AsyncMock()
    service = AgentRegistryService(session)

    agent = type(
        "Agent",
        (),
        {
            "id": uuid.uuid4(),
            "is_enabled": False,
        },
    )()

    service.get_agent = AsyncMock(
        return_value=agent
    )

    with pytest.raises(AgentDisabledError):
        await service.resolve(
            tenant_id=uuid.uuid4(),
            agent_id=agent.id,
        )


@pytest.mark.asyncio
async def test_default_version_not_found():

    session = AsyncMock()
    service = AgentRegistryService(session)

    agent = type(
        "Agent",
        (),
        {
            "id": uuid.uuid4(),
            "is_enabled": True,
        },
    )()

    service.get_agent = AsyncMock(
        return_value=agent
    )

    from app.repositories.agent_version_repository import (
        AgentVersionRepository,
    )

    original = AgentVersionRepository.get_default

    async def fake_get_default(self, agent_definition_id):
        return None

    AgentVersionRepository.get_default = fake_get_default

    try:
        with pytest.raises(DefaultAgentVersionNotFoundError):
            await service.resolve(
                tenant_id=uuid.uuid4(),
                agent_id=agent.id,
            )
    finally:
        AgentVersionRepository.get_default = original