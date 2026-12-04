import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.task_attempt import TaskAttempt


class AttemptRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(
        self,
        attempt_id: uuid.UUID,
    ) -> TaskAttempt | None:
        result = await self.session.execute(
            select(TaskAttempt).where(
                TaskAttempt.id == attempt_id
            )
        )
        return result.scalar_one_or_none()

    async def get_for_update(
        self,
        attempt_id: uuid.UUID,
    ) -> TaskAttempt | None:
        result = await self.session.execute(
            select(TaskAttempt)
            .where(TaskAttempt.id == attempt_id)
            .with_for_update()
        )
        return result.scalar_one_or_none()

    async def get_next_attempt_no(
        self,
        execution_id: uuid.UUID,
    ) -> int:
        result = await self.session.execute(
            select(
                func.coalesce(
                    func.max(TaskAttempt.attempt_no),
                    0,
                )
            ).where(
                TaskAttempt.execution_id == execution_id
            )
        )

        return result.scalar_one() + 1

    async def create(
        self,
        attempt: TaskAttempt,
    ) -> TaskAttempt:
        self.session.add(attempt)
        await self.session.flush()
        return attempt