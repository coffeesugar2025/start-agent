from enum import StrEnum


class TaskStatus(StrEnum):

    PENDING = "pending"

    QUEUED = "queued"

    RUNNING = "running"

    SUCCEEDED = "succeeded"

    FAILED = "failed"

    CANCEL_REQUESTED = "cancel_requested"

    CANCELLED = "cancelled"