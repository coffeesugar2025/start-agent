from typing import Protocol

from app.runtime.engine.models import ExecutionEvent


class ExecutionEventPublisher(Protocol):

    async def publish(
        self,
        event: ExecutionEvent,
    ) -> None:
        ...

import asyncio

from app.runtime.engine.events import ExecutionEventPublisher
from app.runtime.engine.models import ExecutionEvent


class InMemoryEventPublisher:

    def __init__(self) -> None:
        self.events: asyncio.Queue[ExecutionEvent] = (
            asyncio.Queue()
        )

    async def publish(
        self,
        event: ExecutionEvent,
    ) -> None:
        await self.events.put(event)


from typing import Any, Protocol

from app.runtime.context.models import RuntimeContext
from app.runtime.engine.models import (
    ExecutionRequest,
    ExecutionResult,
)


class AgentExecutor(Protocol):

    async def execute(
        self,
        request: ExecutionRequest,
        runtime_context: RuntimeContext,
    ) -> ExecutionResult:
        ...

from typing import Protocol

from app.runtime.context.models import RuntimeContext
from app.runtime.engine.models import (
    ExecutionRequest,
    ExecutionResult,
)


class ExecutionEngine(Protocol):

    async def execute(
        self,
        request: ExecutionRequest,
        runtime_context: RuntimeContext,
    ) -> ExecutionResult:
        ...