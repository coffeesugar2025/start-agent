import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.runtime.task_status import TaskStatus


class AgentTaskCreate(BaseModel):

    agent_id: uuid.UUID

    name: str = Field(
        min_length=1,
        max_length=200,
    )

    input: dict[str, Any]


class AgentTaskResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID

    tenant_id: uuid.UUID

    agent_definition_id: uuid.UUID

    agent_version_id: uuid.UUID

    name: str

    status: TaskStatus

    input: dict[str, Any]

    result: dict[str, Any] | None

    error_code: str | None

    error_message: str | None

    created_at: datetime

    updated_at: datetime

    started_at: datetime | None

    completed_at: datetime | None


class AgentTaskListResponse(BaseModel):

    items: list[AgentTaskResponse]

    total: int

    offset: int

    limit: int