from uuid import uuid4

import pytest

from app.runtime.context.builder import (
    RuntimeContextBuilder,
    RuntimeBuildRequest,
)

from app.runtime.context.identity import IdentityContext

from app.runtime.context.models import (
    AgentContext,
    ModelConfig,
    ToolContext,
    KnowledgeContext,
)


class FakeIdentityProvider:

    def __init__(self, tenant_id):
        self.tenant_id = tenant_id

    async def resolve(self, tenant_id, user_id):
        return IdentityContext(
            tenant_id=self.tenant_id,
            user_id=user_id,
            principal_type="user",
            permissions=frozenset({
                "agent:execute"
            }),
            auth_source="test",
        )


class FakeAgentProvider:

    async def resolve(
        self,
        tenant_id,
        agent_id,
        agent_version_id,
    ):
        return AgentContext(
            agent_id=agent_id,
            agent_version_id=agent_version_id,
            agent_name="IT Incident Agent",
            agent_config={
                "system_prompt": "Investigate incidents"
            },
        )


class FakeModelProvider:

    async def resolve_config(
        self,
        tenant_id,
        agent,
    ):
        return ModelConfig(
            provider="test",
            model_name="test-model",
        )


class FakeToolProvider:

    async def resolve(
        self,
        identity,
        agent,
    ):
        return ToolContext(tools=())


class FakeKnowledgeProvider:

    async def resolve(
        self,
        identity,
        agent,
    ):
        return KnowledgeContext(
            knowledge_base_ids=(),
            memory_enabled=False,
            memory_scope="tenant",
        )


@pytest.fixture
def tenant_id():
    return uuid4()


@pytest.fixture
def builder(tenant_id):

    return RuntimeContextBuilder(
        identity_provider=FakeIdentityProvider(
            tenant_id
        ),
        agent_provider=FakeAgentProvider(),
        model_provider=FakeModelProvider(),
        tool_provider=FakeToolProvider(),
        knowledge_provider=FakeKnowledgeProvider(),
    )


@pytest.mark.asyncio
async def test_build_runtime_context(
    builder,
    tenant_id,
):

    request = RuntimeBuildRequest(
        tenant_id=tenant_id,
        user_id=uuid4(),

        task_id=uuid4(),
        execution_id=uuid4(),
        attempt_id=uuid4(),

        attempt_no=1,

        agent_id=uuid4(),
        agent_version_id=uuid4(),

        timeout_seconds=600,
    )

    context = await builder.build(request)

    assert context.identity.tenant_id == tenant_id

    assert (
        context.execution.execution_id
        == request.execution_id
    )

    assert (
        context.agent.agent_version_id
        == request.agent_version_id
    )

    assert context.model.model_name == "test-model"

    assert context.knowledge.memory_enabled is False

    await context.resources.aclose()


@pytest.mark.asyncio
async def test_reject_tenant_mismatch(tenant_id):

    builder = RuntimeContextBuilder(
        identity_provider=FakeIdentityProvider(
            uuid4()
        ),
        agent_provider=FakeAgentProvider(),
        model_provider=FakeModelProvider(),
        tool_provider=FakeToolProvider(),
        knowledge_provider=FakeKnowledgeProvider(),
    )

    request = RuntimeBuildRequest(
        tenant_id=tenant_id,
        user_id=None,

        task_id=uuid4(),
        execution_id=uuid4(),
        attempt_id=uuid4(),

        attempt_no=1,

        agent_id=uuid4(),
        agent_version_id=uuid4(),

        timeout_seconds=600,
    )

    with pytest.raises(ValueError):
        await builder.build(request)

import pytest

from app.runtime.context.resources import RuntimeResources


class FakeResource:

    def __init__(self):
        self.closed = False

    async def __aenter__(self):
        return self

    async def __aexit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ):
        self.closed = True
        return False


@pytest.mark.asyncio
async def test_runtime_resource_cleanup():

    resource = FakeResource()

    async with RuntimeResources() as resources:

        await resources.enter_async_context(
            resource
        )

        assert resource.closed is False

    assert resource.closed is True