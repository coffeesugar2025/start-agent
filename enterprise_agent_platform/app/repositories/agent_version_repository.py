import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.agent_version import AgentVersion


class AgentVersionRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        agent_definition_id: uuid.UUID,
        version: str,
        config: dict,
        config_hash: str,
        changelog: str | None = None,
    ) -> AgentVersion:

        agent_version = AgentVersion(
            agent_definition_id=agent_definition_id,
            version=version,
            status="draft",
            config=config,
            config_schema_version=1,
            config_hash=config_hash,
            changelog=changelog,
            is_default=False,
        )

        self.session.add(agent_version)
        await self.session.flush()

        return agent_version

    async def get_by_id(
        self,
        agent_definition_id: uuid.UUID,
        version_id: uuid.UUID,
    ) -> AgentVersion | None:

        statement = select(AgentVersion).where(
            AgentVersion.id == version_id,
            AgentVersion.agent_definition_id
                == agent_definition_id,
        )

        return await self.session.scalar(statement)

    async def get_by_version(
        self,
        agent_definition_id: uuid.UUID,
        version: str,
    ) -> AgentVersion | None:

        statement = select(AgentVersion).where(
            AgentVersion.agent_definition_id
                == agent_definition_id,
            AgentVersion.version == version,
        )

        return await self.session.scalar(statement)

    async def get_default(
        self,
        agent_definition_id: uuid.UUID,
    ) -> AgentVersion | None:

        statement = select(AgentVersion).where(
            AgentVersion.agent_definition_id
                == agent_definition_id,
            AgentVersion.status == "published",
            AgentVersion.is_default.is_(True),
        )

        return await self.session.scalar(statement)

    async def list_by_agent(
        self,
        agent_definition_id: uuid.UUID,
        offset: int = 0,
        limit: int = 20,
    ) -> list[AgentVersion]:

        statement = (
            select(AgentVersion)
            .where(
                AgentVersion.agent_definition_id
                    == agent_definition_id,
            )
            .order_by(
                AgentVersion.created_at.desc()
            )
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.scalars(statement)

        return list(result.all())
from sqlalchemy import func


async def count_by_agent(
    self,
    agent_definition_id: uuid.UUID,
) -> int:

    statement = (
        select(func.count())
        .select_from(AgentVersion)
        .where(
            AgentVersion.agent_definition_id
                == agent_definition_id,
        )
    )

    return await self.session.scalar(statement) or 0