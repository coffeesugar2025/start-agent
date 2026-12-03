import pytest
from pydantic import ValidationError

from app.schemas.agent import AgentDefinitionCreate


def test_create_agent_definition():
    agent = AgentDefinitionCreate(
        name="IT Troubleshooting Agent",
        slug="it-troubleshooting",
        description="IT incident investigation",
        category="it_operations",
    )

    assert agent.name == "IT Troubleshooting Agent"
    assert agent.slug == "it-troubleshooting"


def test_invalid_slug():
    with pytest.raises(ValidationError):
        AgentDefinitionCreate(
            name="Test Agent",
            slug="IT Troubleshooting",
        )


def test_default_category():
    agent = AgentDefinitionCreate(
        name="Test Agent",
        slug="test-agent",
    )

    assert agent.category == "general"