from typing import Any, Protocol
from uuid import UUID

from app.runtime.state.models import (
    StateSnapshot,
    StateThread,
)


class StateManager(Protocol):

    async def create_thread(
        self,
        *,
        tenant_id: UUID,
        task_id: UUID,
        execution_id: UUID,
        agent_definition_id: UUID,
        agent_version_id: UUID,
    ) -> StateThread:
        ...

    async def get_thread(
        self,
        *,
        tenant_id: UUID,
        execution_id: UUID,
    ) -> StateThread:
        ...

    async def get_state(
        self,
        *,
        tenant_id: UUID,
        execution_id: UUID,
    ) -> StateSnapshot | None:
        ...

    async def get_state_history(
        self,
        *,
        tenant_id: UUID,
        execution_id: UUID,
        limit: int = 20,
    ) -> list[StateSnapshot]:
        ...

    async def delete_thread(
        self,
        *,
        tenant_id: UUID,
        execution_id: UUID,
    ) -> None:
        ...