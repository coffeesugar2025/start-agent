import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession


from app.repositories.agent_repository import AgentRepository
from app.core.exceptions import (
    AgentDisabledError,
    AgentVersionNotFoundError,
    AgentVersionNotPublishedError,
    DefaultAgentVersionNotFoundError,
)
from app.repositories.agent_version_repository import (
    AgentVersionRepository,
)


async def resolve(
    self,
    tenant_id: uuid.UUID,
    agent_id: uuid.UUID,
    version: str | None = None,
):

    agent = await self.get_agent(
        tenant_id=tenant_id,
        agent_id=agent_id,
    )

    if not agent.is_enabled:
        raise AgentDisabledError("Agent is disabled")

    version_repository = AgentVersionRepository(
        self.session
    )

    if version is None:

        agent_version = (
            await version_repository.get_default(
                agent_definition_id=agent.id
            )
        )

        if agent_version is None:
            raise DefaultAgentVersionNotFoundError(
                "No default published version"
            )

    else:

        agent_version = (
            await version_repository.get_by_version(
                agent_definition_id=agent.id,
                version=version,
            )
        )

        if agent_version is None:
            raise AgentVersionNotFoundError(
                "Agent version not found"
            )

    if agent_version.status != "published":
        raise AgentVersionNotPublishedError(
            "Agent version is not published"
        )

    return {
        "agent": agent,
        "version": agent_version,
    }

class AgentRegistryService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.agent_repository = AgentRepository(session)

    async def register_agent(
        self,
        tenant_id: uuid.UUID,
        name: str,
        slug: str,
        description: str | None = None,
        category: str = "general",
    ):

        try:
            async with self.session.begin():

                existing = await self.agent_repository.get_by_slug(
                    tenant_id=tenant_id,
                    slug=slug,
                )

                if existing is not None:
                    raise AgentAlreadyExistsError(
                        "Agent slug already exists"
                    )

                agent = await self.agent_repository.create(
                    tenant_id=tenant_id,
                    name=name,
                    slug=slug,
                    description=description,
                    category=category,
                )

                return agent

        except IntegrityError as exc:
            raise AgentAlreadyExistsError(
                "Agent slug already exists"
            ) from exc

    async def get_agent(
        self,
        tenant_id: uuid.UUID,
        agent_id: uuid.UUID,
    ):

        agent = await self.agent_repository.get_by_id(
            tenant_id=tenant_id,
            agent_id=agent_id,
        )

        if agent is None:
            raise AgentNotFoundError("Agent not found")

        return agent

    async def list_agents(
        self,
        tenant_id: uuid.UUID,
        offset: int = 0,
        limit: int = 20,
    ):

        agents = await self.agent_repository.list_by_tenant(
            tenant_id=tenant_id,
            offset=offset,
            limit=limit,
        )

        total = await self.agent_repository.count_by_tenant(
            tenant_id=tenant_id,
        )

        return {
            "items": agents,
            "total": total,
            "offset": offset,
            "limit": limit,
        }

    async def disable_agent(
        self,
        tenant_id: uuid.UUID,
        agent_id: uuid.UUID,
    ):

        async with self.session.begin():

            agent = await self.agent_repository.get_by_id(
                tenant_id=tenant_id,
                agent_id=agent_id,
            )

            if agent is None:
                raise AgentNotFoundError("Agent not found")

            agent.is_enabled = False

            await self.session.flush()

            return agent

    async def enable_agent(
        self,
        tenant_id: uuid.UUID,
        agent_id: uuid.UUID,
    ):

        async with self.session.begin():

            agent = await self.agent_repository.get_by_id(
                tenant_id=tenant_id,
                agent_id=agent_id,
            )

            if agent is None:
                raise AgentNotFoundError("Agent not found")

            agent.is_enabled = True

            await self.session.flush()

            return agent

async def list_versions(
    self,
    tenant_id: uuid.UUID,
    agent_id: uuid.UUID,
    offset: int = 0,
    limit: int = 20,
):

    agent = await self.get_agent(
        tenant_id=tenant_id,
        agent_id=agent_id,
    )

    repository = AgentVersionRepository(self.session)

    versions = await repository.list_by_agent(
        agent_definition_id=agent.id,
        offset=offset,
        limit=limit,
    )
    total = await repository.count_by_agent(agent.id)

    return {
        "items": versions,
        "total": total,
        "offset": offset,
        "limit": limit,
    }
    # return versions