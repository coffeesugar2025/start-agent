from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.outbox_event import OutboxEvent


class OutboxRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        *,
        tenant_id: UUID,
        event_key: str,
        event_type: str,
        aggregate_type: str,
        aggregate_id: UUID,
        payload: dict,
        execution_id: UUID | None = None,
        schema_version: int = 1,
    ) -> OutboxEvent:

        event = OutboxEvent(
            tenant_id=tenant_id,
            event_key=event_key,
            event_type=event_type,
            aggregate_type=aggregate_type,
            aggregate_id=aggregate_id,
            execution_id=execution_id,
            payload=payload,
            schema_version=schema_version,
        )

        self.session.add(event)

        await self.session.flush()

        return event

    async def get_by_id(
        self,
        event_id: UUID,
    ) -> OutboxEvent | None:

        return await self.session.get(
            OutboxEvent,
            event_id,
        )