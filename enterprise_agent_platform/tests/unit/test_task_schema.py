import uuid

import pytest
from pydantic import ValidationError

from app.schemas.task import AgentTaskCreate


def test_valid_task_create():

    payload = AgentTaskCreate(
        agent_id=uuid.uuid4(),
        name="Investigate API latency",
        input={
            "incident_id": "INC-001",
            "environment": "production",
        },
    )

    assert payload.name == "Investigate API latency"


def test_empty_task_name():

    with pytest.raises(ValidationError):
        AgentTaskCreate(
            agent_id=uuid.uuid4(),
            name="",
            input={},
        )


def test_missing_agent_id():

    with pytest.raises(ValidationError):
        AgentTaskCreate(
            name="Test Task",
            input={},
        )