from dataclasses import dataclass

from app.runtime.context.builder import RuntimeContextBuilder


@dataclass(slots=True)
class RuntimeContainer:

    context_builder: RuntimeContextBuilder

def create_runtime_container(
    identity_provider,
    agent_provider,
    model_provider,
    tool_provider,
    knowledge_provider,
) -> RuntimeContainer:

    builder = RuntimeContextBuilder(
        identity_provider=identity_provider,
        agent_provider=agent_provider,
        model_provider=model_provider,
        tool_provider=tool_provider,
        knowledge_provider=knowledge_provider,
    )

    return RuntimeContainer(
        context_builder=builder
    )