from typing import Protocol
from uuid import UUID

from app.runtime.context.identity import IdentityContext
from app.runtime.context.models import (
    AgentContext,
    ModelConfig,
    ToolContext,
    KnowledgeContext,
)


class IdentityProvider(Protocol):

    async def resolve(
        self,
        tenant_id: UUID,
        user_id: UUID | None,
    ) -> IdentityContext:
        ...


class AgentProvider(Protocol):

    async def resolve(
        self,
        tenant_id: UUID,
        agent_id: UUID,
        agent_version_id: UUID,
    ) -> AgentContext:
        ...


class ModelProvider(Protocol):

    async def resolve_config(
        self,
        tenant_id: UUID,
        agent: AgentContext,
    ) -> ModelConfig:
        ...


class ToolProvider(Protocol):

    async def resolve(
        self,
        identity: IdentityContext,
        agent: AgentContext,
    ) -> ToolContext:
        ...


class KnowledgeProvider(Protocol):

    async def resolve(
        self,
        identity: IdentityContext,
        agent: AgentContext,
    ) -> KnowledgeContext:
        ...