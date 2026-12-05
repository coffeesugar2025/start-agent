from dataclasses import dataclass, field
from typing import Any
from uuid import UUID


@dataclass(frozen=True)
class ExecutionRequest:
    tenant_id: UUID

    task_id: UUID

    execution_id: UUID

    attempt_id: UUID

    agent_definition_id: UUID

    agent_version_id: UUID

    input: dict[str, Any]

    trace_id: str

    timeout_seconds: int = 300

    metadata: dict[str, Any] = field(default_factory=dict)

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ExecutionResult:
    success: bool

    output: dict[str, Any] = field(default_factory=dict)

    error_code: str | None = None

    error_message: str | None = None

    usage: dict[str, Any] = field(default_factory=dict)

    duration_ms: int = 0

    metadata: dict[str, Any] = field(default_factory=dict)


from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class ExecutionEvent:
    event_type: str

    task_id: str

    execution_id: str

    attempt_id: str

    timestamp: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    data: dict[str, Any] = field(default_factory=dict)