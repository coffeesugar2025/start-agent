import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.agent_definition import AgentDefinition


class AgentRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        tenant_id: uuid.UUID,
        name: str,
        slug: str,
        description: str | None,
        category: str,
    ) -> AgentDefinition:

        agent = AgentDefinition(
            tenant_id=tenant_id,
            name=name,
            slug=slug,
            description=description,
            category=category,
        )

        self.session.add(agent)
        await self.session.flush()

        return agent

    async def get_by_id(
        self,
        tenant_id: uuid.UUID,
        agent_id: uuid.UUID,
    ) -> AgentDefinition | None:

        statement = select(AgentDefinition).where(
            AgentDefinition.id == agent_id,
            AgentDefinition.tenant_id == tenant_id,
        )

        return await self.session.scalar(statement)

    async def get_by_slug(
        self,
        tenant_id: uuid.UUID,
        slug: str,
    ) -> AgentDefinition | None:

        statement = select(AgentDefinition).where(
            AgentDefinition.tenant_id == tenant_id,
            AgentDefinition.slug == slug,
        )

        return await self.session.scalar(statement)

    async def list_by_tenant(
        self,
        tenant_id: uuid.UUID,
        offset: int = 0,
        limit: int = 20,
    ) -> list[AgentDefinition]:

        statement = (
            select(AgentDefinition)
            .where(
                AgentDefinition.tenant_id == tenant_id
            )
            .order_by(AgentDefinition.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.scalars(statement)

        return list(result.all())

    async def count_by_tenant(
        self,
        tenant_id: uuid.UUID,
    ) -> int:

        statement = (
            select(func.count())
            .select_from(AgentDefinition)
            .where(
                AgentDefinition.tenant_id == tenant_id
            )
        )

        return await self.session.scalar(statement) or 0