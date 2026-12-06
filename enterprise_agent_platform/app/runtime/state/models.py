from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID


class StateThreadStatus(StrEnum):
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    EXPIRED = "EXPIRED"
    DELETED = "DELETED"


class CheckpointType(StrEnum):
    AUTO = "AUTO"
    MANUAL = "MANUAL"
    RECOVERY = "RECOVERY"


@dataclass(frozen=True)
class StateThread:
    id: UUID
    tenant_id: UUID
    task_id: UUID
    execution_id: UUID
    thread_id: str
    agent_definition_id: UUID
    agent_version_id: UUID
    status: StateThreadStatus
    created_at: datetime


@dataclass(frozen=True)
class StateSnapshot:
    thread_id: str
    checkpoint_id: str | None
    parent_checkpoint_id: str | None
    values: dict[str, Any]
    next_nodes: tuple[str, ...]
    metadata: dict[str, Any]