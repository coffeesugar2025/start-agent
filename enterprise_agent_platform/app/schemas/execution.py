import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ExecutionCreate(BaseModel):
    task_id: uuid.UUID
    max_attempts: int = 3
    timeout_seconds: int = 600


class ExecutionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    task_id: uuid.UUID
    sequence_no: int
    status: str

    max_attempts: int
    attempt_count: int

    timeout_seconds: int

    started_at: datetime | None
    completed_at: datetime | None
    next_retry_at: datetime | None

    error_code: str | None
    error_message: str | None


class AttemptResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    execution_id: uuid.UUID
    attempt_no: int
    status: str

    worker_id: str | None

    retryable: bool

    error_code: str | None
    error_message: str | None

    started_at: datetime
    completed_at: datetime | None
    duration_ms: int | None