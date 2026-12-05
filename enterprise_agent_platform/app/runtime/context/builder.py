
from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID

from app.runtime.context.identity import IdentityContext
from app.runtime.context.execution import (
    ExecutionMetadata,
    RuntimeControl,
)
from app.runtime.context.models import RuntimeContext
from app.runtime.context.resources import RuntimeResources
from app.runtime.context.providers import (
    IdentityProvider,
    AgentProvider,
    ModelProvider,
    ToolProvider,
    KnowledgeProvider,
)


@dataclass(frozen=True, slots=True)
class RuntimeBuildRequest:

    tenant_id: UUID

    user_id: UUID | None

    task_id: UUID

    execution_id: UUID

    attempt_id: UUID

    attempt_no: int

    agent_id: UUID

    agent_version_id: UUID

    timeout_seconds: int


class RuntimeContextBuilder:

    def __init__(
        self,
        identity_provider: IdentityProvider,
        agent_provider: AgentProvider,
        model_provider: ModelProvider,
        tool_provider: ToolProvider,
        knowledge_provider: KnowledgeProvider,
    ):
        self.identity_provider = identity_provider
        self.agent_provider = agent_provider
        self.model_provider = model_provider
        self.tool_provider = tool_provider
        self.knowledge_provider = knowledge_provider

    async def build(
        self,
        request: RuntimeBuildRequest,
    ) -> RuntimeContext:

        # 1. 身份上下文
        identity = await self.identity_provider.resolve(
            tenant_id=request.tenant_id,
            user_id=request.user_id,
        )

        # 防止 Provider 返回错误租户身份
        if identity.tenant_id != request.tenant_id:
            raise ValueError(
                "Identity tenant mismatch"
            )

        # 2. Agent Context
        agent = await self.agent_provider.resolve(
            tenant_id=request.tenant_id,
            agent_id=request.agent_id,
            agent_version_id=request.agent_version_id,
        )

        # 3. Model Context
        model = await self.model_provider.resolve_config(
            tenant_id=request.tenant_id,
            agent=agent,
        )

        # 4. Tool Context
        tools = await self.tool_provider.resolve(
            identity=identity,
            agent=agent,
        )

        # 5. Knowledge Context
        knowledge = await self.knowledge_provider.resolve(
            identity=identity,
            agent=agent,
        )

        # 6. Execution Context
        execution = ExecutionMetadata(
            task_id=request.task_id,
            execution_id=request.execution_id,
            attempt_id=request.attempt_id,
            attempt_no=request.attempt_no,
            timeout_seconds=request.timeout_seconds,
            started_at=datetime.now(timezone.utc),
        )

        # 7. 运行资源和控制对象
        resources = RuntimeResources()
        control = RuntimeControl()

        # 8. 组装 RuntimeContext
        return RuntimeContext(
            identity=identity,
            execution=execution,
            agent=agent,
            model=model,
            tools=tools,
            knowledge=knowledge,
            control=control,
            resources=resources,
        )


# class ModelClientProvider(Protocol):
#
#     async def create_client(
#         self,
#         tenant_id,
#         config,
#         resources,
#     ):
#         ...