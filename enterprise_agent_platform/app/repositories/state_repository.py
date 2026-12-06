from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.state_thread import (
    AgentStateThread,
)


class StateRepository:

    def __init__(
        self,
        session: AsyncSession,
    ):
        self.session = session

    async def create_thread(
        self,
        thread: AgentStateThread,
    ) -> AgentStateThread:

        self.session.add(thread)

        await self.session.flush()

        return thread

    async def get_by_execution(
        self,
        tenant_id,
        execution_id,
    ) -> AgentStateThread | None:

        statement = select(
            AgentStateThread
        ).where(
            AgentStateThread.tenant_id == tenant_id,
            AgentStateThread.execution_id == execution_id,
        )

        result = await self.session.execute(
            statement
        )

        return result.scalar_one_or_none()

    async def get_by_thread_id(
        self,
        tenant_id,
        thread_id: str,
    ) -> AgentStateThread | None:

        statement = select(
            AgentStateThread
        ).where(
            AgentStateThread.tenant_id == tenant_id,
            AgentStateThread.thread_id == thread_id,
        )

        result = await self.session.execute(
            statement
        )

        return result.scalar_one_or_none()