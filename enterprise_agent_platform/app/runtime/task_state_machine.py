from app.runtime.task_status import TaskStatus


ALLOWED_TRANSITIONS = {
    TaskStatus.PENDING: {
        TaskStatus.QUEUED,
        TaskStatus.CANCELLED,
    },

    TaskStatus.QUEUED: {
        TaskStatus.RUNNING,
        TaskStatus.CANCELLED,
    },

    TaskStatus.RUNNING: {
        TaskStatus.SUCCEEDED,
        TaskStatus.FAILED,
        TaskStatus.CANCEL_REQUESTED,
    },

    TaskStatus.CANCEL_REQUESTED: {
        TaskStatus.CANCELLED,
        TaskStatus.SUCCEEDED,
        TaskStatus.FAILED,
    },

    TaskStatus.SUCCEEDED: set(),

    TaskStatus.FAILED: set(),

    TaskStatus.CANCELLED: set(),
}


def can_transition(
    current: TaskStatus,
    target: TaskStatus,
) -> bool:

    return target in ALLOWED_TRANSITIONS[current]


def validate_transition(
    current: TaskStatus,
    target: TaskStatus,
) -> None:

    if not can_transition(current, target):
        raise ValueError(
            f"Invalid task transition: "
            f"{current.value} -> {target.value}"
        )