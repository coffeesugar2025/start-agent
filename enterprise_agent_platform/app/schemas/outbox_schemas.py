from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ExecutionRequestedPayload(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )

    task_id: UUID

    execution_id: UUID

    correlation_id: UUID