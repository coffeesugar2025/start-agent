from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ConfigDict

from app.messaging.events import JobEventType


class JobMessage(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )

    event_id: UUID = Field(
        default_factory=uuid4
    )

    event_type: JobEventType

    schema_version: int = 1

    tenant_id: UUID
    task_id: UUID
    execution_id: UUID

    correlation_id: str | None = None

    occurred_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )

    payload: dict[str, Any] = Field(
        default_factory=dict
    )