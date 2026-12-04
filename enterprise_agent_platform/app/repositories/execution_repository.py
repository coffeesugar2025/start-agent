import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.task_execution import TaskExecution


class ExecutionRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(
        self,
        execution_id: uuid.UUID,
    ) -> TaskExecution | None:
        result = await self.session.execute(
            select(TaskExecution).where(
                TaskExecution.id == execution_id
            )
        )
        return result.scalar_one_or_none()

    async def get_for_update(
        self,
        execution_id: uuid.UUID,
    ) -> TaskExecution | None:
        result = await self.session.execute(
            select(TaskExecution)
            .where(TaskExecution.id == execution_id)
            .with_for_update()
        )
        return result.scalar_one_or_none()

    async def get_next_sequence(
        self,
        task_id: uuid.UUID,
    ) -> int:
        result = await self.session.execute(
            select(
                func.coalesce(
                    func.max(TaskExecution.sequence_no),
                    0,
                )
            ).where(
                TaskExecution.task_id == task_id
            )
        )

        return result.scalar_one() + 1

    async def create(
        self,
        execution: TaskExecution,
    ) -> TaskExecution:
        self.session.add(execution)
        await self.session.flush()
        return execution