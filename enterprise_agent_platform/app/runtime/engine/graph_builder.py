from typing import Any, Protocol

from app.runtime.context.models import RuntimeContext


class AgentGraphBuilder(Protocol):

    async def build(
        self,
        runtime_context: RuntimeContext,
    ) -> Any:
        ...