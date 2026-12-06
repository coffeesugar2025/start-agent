from uuid import UUID

from app.repositories.outbox_repository import OutboxRepository


class OutboxService:

    def __init__(
        self,
        repository: OutboxRepository,
    ):
        self.repository = repository

    async def record_execution_requested(
        self,
        *,
        tenant_id: UUID,
        task_id: UUID,
        execution_id: UUID,
        correlation_id: UUID,
    ):

        event_key = f"execution-requested:{execution_id}"

        payload = {
            "task_id": str(task_id),
            "execution_id": str(execution_id),
            "correlation_id": str(correlation_id),
        }

        return await self.repository.create(
            tenant_id=tenant_id,
            event_key=event_key,
            event_type="EXECUTION_REQUESTED",
            aggregate_type="TaskExecution",
            aggregate_id=execution_id,
            execution_id=execution_id,
            payload=payload,
        )