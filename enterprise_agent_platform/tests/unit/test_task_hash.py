import uuid

from app.services.task_service import (
    calculate_request_hash,
)


def test_same_request_has_same_hash():

    agent_id = uuid.uuid4()

    hash_a = calculate_request_hash(
        agent_id=agent_id,
        name="Investigate API latency",
        task_input={
            "incident_id": "INC-001",
            "environment": "production",
        },
    )

    hash_b = calculate_request_hash(
        agent_id=agent_id,
        name="Investigate API latency",
        task_input={
            "environment": "production",
            "incident_id": "INC-001",
        },
    )

    assert hash_a == hash_b


def test_different_request_has_different_hash():

    agent_id = uuid.uuid4()

    hash_a = calculate_request_hash(
        agent_id=agent_id,
        name="Investigate API latency",
        task_input={"incident_id": "INC-001"},
    )

    hash_b = calculate_request_hash(
        agent_id=agent_id,
        name="Investigate API latency",
        task_input={"incident_id": "INC-002"},
    )

    assert hash_a != hash_b