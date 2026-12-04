# app/runtime/attempt_status.py

from enum import StrEnum


class AttemptStatus(StrEnum):
    RUNNING = "RUNNING"

    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
    TIMED_OUT = "TIMED_OUT"
    CANCELLED = "CANCELLED"