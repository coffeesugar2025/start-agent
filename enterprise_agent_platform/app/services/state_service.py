from uuid import uuid4

from app.repositories.state_repository import (
    StateRepository,
)
from app.runtime.state.models import (
    StateThreadStatus,
)
from app.database.models.state_thread import (
    AgentStateThread,
)

class StateService:

    def __init__(
        self,
        repository: StateRepository,
    ):
        self.repository = repository

    async def create_thread(
        self,
        *,
        tenant_id,
        task_id,
        execution_id,
        agent_definition_id,
        agent_version_id,
    ):

        existing = await self.repository.get_by_execution(
            tenant_id,
            execution_id,
        )

        if existing:
            return existing

        thread = AgentStateThread(
            id=uuid4(),
            tenant_id=tenant_id,
            task_id=task_id,
            execution_id=execution_id,
            thread_id=str(execution_id),
            agent_definition_id=agent_definition_id,
            agent_version_id=agent_version_id,
            status=StateThreadStatus.ACTIVE,
        )

        return await self.repository.create_thread(
            thread
        )