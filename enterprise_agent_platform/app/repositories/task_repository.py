import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.agent_task import AgentTask


class TaskRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        tenant_id: uuid.UUID,
        agent_definition_id: uuid.UUID,
        agent_version_id: uuid.UUID,
        name: str,
        task_input: dict,
        request_hash: str,
        idempotency_key: str | None = None,
    ) -> AgentTask:

        task = AgentTask(
            tenant_id=tenant_id,
            agent_definition_id=agent_definition_id,
            agent_version_id=agent_version_id,
            name=name,
            status="pending",
            input=task_input,
            request_hash=request_hash,
            idempotency_key=idempotency_key,
        )

        self.session.add(task)

        await self.session.flush()

        return task

    async def get_by_id(
        self,
        tenant_id: uuid.UUID,
        task_id: uuid.UUID,
        for_update: bool = False,
    ) -> AgentTask | None:

        statement = select(AgentTask).where(
            AgentTask.id == task_id,
            AgentTask.tenant_id == tenant_id,
        )

        if for_update:
            statement = statement.with_for_update()

        return await self.session.scalar(statement)

    async def get_by_idempotency_key(
        self,
        tenant_id: uuid.UUID,
        idempotency_key: str,
    ) -> AgentTask | None:

        statement = select(AgentTask).where(
            AgentTask.tenant_id == tenant_id,
            AgentTask.idempotency_key == idempotency_key,
        )

        return await self.session.scalar(statement)

    async def list_by_tenant(
        self,
        tenant_id: uuid.UUID,
        offset: int = 0,
        limit: int = 20,
    ) -> list[AgentTask]:

        statement = (
            select(AgentTask)
            .where(
                AgentTask.tenant_id == tenant_id
            )
            .order_by(
                AgentTask.created_at.desc()
            )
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
            .select_from(AgentTask)
            .where(
                AgentTask.tenant_id == tenant_id
            )
        )

        return await self.session.scalar(statement) or 0