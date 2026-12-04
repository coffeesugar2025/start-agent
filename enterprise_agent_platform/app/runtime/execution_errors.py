from enum import StrEnum


class ErrorCategory(StrEnum):
    TRANSIENT = "TRANSIENT"
    PERMANENT = "PERMANENT"
    TIMEOUT = "TIMEOUT"
    CANCELLED = "CANCELLED"


class ExecutionError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        category: ErrorCategory,
    ):
        super().__init__(message)

        self.code = code
        self.message = message
        self.category = category

    @property
    def retryable(self) -> bool:
        return self.category in {
            ErrorCategory.TRANSIENT,
            ErrorCategory.TIMEOUT,
        }