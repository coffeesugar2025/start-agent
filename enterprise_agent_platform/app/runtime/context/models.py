from dataclasses import dataclass
from typing import Any
from uuid import UUID

from dataclasses import dataclass

from app.runtime.context.identity import IdentityContext
from app.runtime.context.execution import (
    ExecutionMetadata,
    RuntimeControl,
)
from app.runtime.context.resources import RuntimeResources


@dataclass(slots=True)
class RuntimeContext:

    identity: IdentityContext

    execution: ExecutionMetadata

    agent: AgentContext

    model: ModelConfig

    tools: ToolContext

    knowledge: KnowledgeContext

    control: RuntimeControl

    resources: RuntimeResources

@dataclass(frozen=True, slots=True)
class KnowledgeContext:

    knowledge_base_ids: tuple[UUID, ...]

    memory_enabled: bool

    memory_scope: str

    max_retrieval_results: int = 5


from pydantic import BaseModel, ConfigDict, Field


class AgentConfig(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )

    system_prompt: str

    max_iterations: int = Field(
        default=10,
        ge=1,
        le=100,
    )

    temperature: float = Field(
        default=0.2,
        ge=0,
        le=2,
    )

    capabilities: list[str] = Field(
        default_factory=list,
    )


from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ModelConfig:
    provider: str

    model_name: str

    temperature: float = 0.2

    max_tokens: int = 4096

    timeout_seconds: int = 60

    max_retries: int = 2