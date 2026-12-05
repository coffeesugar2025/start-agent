from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.runtime.context.models import RuntimeContext


class RuntimeContextSnapshot(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )

    tenant_id: UUID

    user_id: UUID | None

    task_id: UUID

    execution_id: UUID

    attempt_id: UUID

    agent_id: UUID

    agent_version_id: UUID

    model_provider: str

    model_name: str

    tool_ids: tuple[str, ...]

    knowledge_base_ids: tuple[UUID, ...]

    permission_version: str | None

    created_at: datetime


from datetime import datetime, timezone

def create_runtime_snapshot(
    context: RuntimeContext,
    permission_version: str | None = None,
) -> RuntimeContextSnapshot:

    return RuntimeContextSnapshot(
        tenant_id=context.identity.tenant_id,
        user_id=context.identity.user_id,

        task_id=context.execution.task_id,
        execution_id=context.execution.execution_id,
        attempt_id=context.execution.attempt_id,

        agent_id=context.agent.agent_id,
        agent_version_id=context.agent.agent_version_id,

        model_provider=context.model.provider,
        model_name=context.model.model_name,

        tool_ids=tuple(
            tool.tool_id
            for tool in context.tools.tools
        ),

        knowledge_base_ids=(
            context.knowledge.knowledge_base_ids
        ),

        permission_version=permission_version,

        created_at=datetime.now(timezone.utc),
    )