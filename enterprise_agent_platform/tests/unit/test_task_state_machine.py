import pytest

from app.runtime.task_status import TaskStatus
from app.runtime.task_state_machine import (
    can_transition,
    validate_transition,
)


def test_pending_to_queued():

    assert can_transition(
        TaskStatus.PENDING,
        TaskStatus.QUEUED,
    )


def test_running_to_succeeded():

    assert can_transition(
        TaskStatus.RUNNING,
        TaskStatus.SUCCEEDED,
    )


def test_running_to_cancel_requested():

    assert can_transition(
        TaskStatus.RUNNING,
        TaskStatus.CANCEL_REQUESTED,
    )


def test_succeeded_is_terminal():

    assert not can_transition(
        TaskStatus.SUCCEEDED,
        TaskStatus.RUNNING,
    )


def test_invalid_transition():

    with pytest.raises(ValueError):
        validate_transition(
            TaskStatus.PENDING,
            TaskStatus.SUCCEEDED,
        )


def test_cancelled_is_terminal():

    assert not can_transition(
        TaskStatus.CANCELLED,
        TaskStatus.RUNNING,
    )