import pytest
from pydantic import ValidationError

from app.schemas.agent import (
    AgentVersionConfig,
    AgentVersionCreate,
)


def build_config():
    return {
        "model": {
            "provider": "openai",
            "name": "example-model",
            "temperature": 0.2,
            "max_tokens": 4096,
        },
        "prompt": {
            "system": "You are an IT troubleshooting agent.",
            "version": "1",
        },
        "tools": [
            {
                "name": "search_logs",
                "enabled": True,
            }
        ],
        "workflow": {
            "type": "sequential",
            "max_steps": 10,
        },
        "runtime": {
            "timeout_seconds": 300,
            "max_retries": 2,
        },
    }


def test_valid_agent_version_config():
    config = AgentVersionConfig.model_validate(
        build_config()
    )

    assert config.model.name == "example-model"
    assert config.workflow.max_steps == 10


def test_invalid_temperature():
    data = build_config()
    data["model"]["temperature"] = 3

    with pytest.raises(ValidationError):
        AgentVersionConfig.model_validate(data)


def test_invalid_workflow_type():
    data = build_config()
    data["workflow"]["type"] = "unknown"

    with pytest.raises(ValidationError):
        AgentVersionConfig.model_validate(data)


def test_unknown_config_field():
    data = build_config()
    data["model"]["unknown_option"] = True

    with pytest.raises(ValidationError):
        AgentVersionConfig.model_validate(data)


def test_invalid_semantic_version():
    with pytest.raises(ValidationError):
        AgentVersionCreate(
            version="1.0",
            config=build_config(),
        )