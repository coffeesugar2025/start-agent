from dataclasses import dataclass
from typing import Any
from uuid import UUID

from dataclasses import dataclass

from app.runtime.context.agent import AgentContext
from app.runtime.context.identity import IdentityContext
from app.runtime.context.execution import (
    ExecutionMetadata,
    RuntimeControl,
)
from app.runtime.context.knowledge import KnowledgeContext
from app.runtime.context.resources import RuntimeResources
from app.runtime.context.tools import ToolContext

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ModelConfig:
    provider: str

    model_name: str

    temperature: float = 0.2

    max_tokens: int = 4096

    timeout_seconds: int = 60

    max_retries: int = 2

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

    async def __aenter__(self):
        await self.resources.__aenter__()
        return self

    async def __aexit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ):
        return await self.resources.__aexit__(
            exc_type,
            exc_value,
            traceback,
        )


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

import httpx


async def prepare_http_client(runtime_context):

    client = await (
        runtime_context.resources.enter_async_context(
            httpx.AsyncClient(timeout=30)
        )
    )

    return client
