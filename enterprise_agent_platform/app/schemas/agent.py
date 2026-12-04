import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AgentDefinitionCreate(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=200,
    )

    slug: str = Field(
        min_length=1,
        max_length=100,
        pattern=r"^[a-z0-9-]+$",
    )

    description: str | None = None

    category: str = Field(
        default="general",
        max_length=100,
    )


class AgentDefinitionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    tenant_id: uuid.UUID

    name: str
    slug: str
    description: str | None
    category: str

    is_enabled: bool

    created_at: datetime
    updated_at: datetime

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AgentModelConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider: str
    name: str

    temperature: float = Field(
        default=0.2,
        ge=0,
        le=2,
    )

    max_tokens: int = Field(
        default=4096,
        ge=1,
        le=100000,
    )


class AgentPromptConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    system: str = Field(min_length=1)
    version: str = "1"


class AgentToolConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    enabled: bool = True


class AgentWorkflowConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: Literal[
        "sequential",
        "parallel",
        "graph",
    ] = "sequential"

    max_steps: int = Field(
        default=10,
        ge=1,
        le=100,
    )


class AgentRuntimeConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    timeout_seconds: int = Field(
        default=300,
        ge=1,
        le=3600,
    )

    max_retries: int = Field(
        default=2,
        ge=0,
        le=10,
    )


class AgentVersionConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model: AgentModelConfig

    prompt: AgentPromptConfig

    tools: list[AgentToolConfig] = Field(
        default_factory=list,
    )

    workflow: AgentWorkflowConfig = Field(
        default_factory=AgentWorkflowConfig,
    )

    runtime: AgentRuntimeConfig = Field(
        default_factory=AgentRuntimeConfig,
    )

import re

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AgentVersionCreate(BaseModel):
    version: str = Field(
        min_length=5,
        max_length=50,
    )

    config: AgentVersionConfig

    changelog: str | None = None

    @field_validator("version")
    @classmethod
    def validate_version(cls, value: str) -> str:
        if not re.fullmatch(
            r"(0|[1-9]\d*)\."
            r"(0|[1-9]\d*)\."
            r"(0|[1-9]\d*)",
            value,
        ):
            raise ValueError(
                "Version must follow semantic versioning, "
                "for example 1.0.0"
            )

        return value


class AgentVersionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    agent_definition_id: uuid.UUID

    version: str
    status: str

    config: AgentVersionConfig

    config_schema_version: int
    config_hash: str

    changelog: str | None
    is_default: bool

    published_at: datetime | None
    created_at: datetime
    updated_at: datetime

from pydantic import BaseModel, ConfigDict, Field


class AgentDefinitionUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
    )

    description: str | None = None

    category: str | None = Field(
        default=None,
        max_length=100,
    )


class AgentListResponse(BaseModel):
    items: list[AgentDefinitionResponse]
    total: int
    offset: int
    limit: int


class AgentVersionListResponse(BaseModel):
    items: list[AgentVersionResponse]
    total: int
    offset: int
    limit: int