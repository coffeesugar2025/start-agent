import asyncio
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, slots=True)
class ExecutionMetadata:
    task_id: UUID
    execution_id: UUID
    attempt_id: UUID

    attempt_no: int

    timeout_seconds: int

    started_at: datetime


@dataclass(slots=True)
class RuntimeControl:
    """
    本次运行的协作式控制对象。

    cancel_event 用于通知 Agent 停止执行。
    """

    cancel_event: asyncio.Event = field(
        default_factory=asyncio.Event
    )

    async def request_cancel(self) -> None:
        self.cancel_event.set()

    def is_cancel_requested(self) -> bool:
        return self.cancel_event.is_set()

    async def wait_for_cancel(self) -> None:
        await self.cancel_event.wait()

async def execute_agent(runtime_context):

    control = runtime_context.control

    if control.is_cancel_requested():
        raise RuntimeError("Execution cancelled")

    # 执行某个步骤
    result = await do_some_work()

    if control.is_cancel_requested():
        raise RuntimeError("Execution cancelled")

    return result