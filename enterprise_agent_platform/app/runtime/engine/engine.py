import asyncio
import time

from app.runtime.engine.errors import (
    AgentCancelledError,
    AgentTimeoutError,
)
from app.runtime.engine.models import (
    ExecutionEvent,
    ExecutionRequest,
    ExecutionResult,
)


class LangGraphExecutionEngine:

    def __init__(
        self,
        graph_registry,
        event_publisher,
    ):
        self.graph_registry = graph_registry
        self.event_publisher = event_publisher

    async def execute(
        self,
        request: ExecutionRequest,
        runtime_context,
    ) -> ExecutionResult:

        started_at = time.perf_counter()

        await self._publish(
            request,
            "EXECUTION_STARTED",
        )

        try:
            # 1. 获取对应 Agent Builder
            agent_type = (
                runtime_context.agent.agent_type
            )

            graph_builder = self.graph_registry.get(
                agent_type
            )

            # 2. 构建 Graph
            graph = await graph_builder.build(
                runtime_context
            )

            # 3. 准备初始 State
            initial_state = {
                "task_input": request.input,
                "messages": [],
                "observations": [],
                "tool_results": [],
                "pending_tool_calls": [],
                "current_step": "started",
            }

            # 4. 执行 Graph
            async with asyncio.timeout(
                request.timeout_seconds
            ):
                final_state = await self._run_graph(
                    graph=graph,
                    initial_state=initial_state,
                    runtime_context=runtime_context,
                )

            # 5. 获取结果
            output = final_state.get(
                "final_report",
                {},
            )

            duration_ms = int(
                (time.perf_counter() - started_at)
                * 1000
            )

            await self._publish(
                request,
                "EXECUTION_COMPLETED",
                {
                    "duration_ms": duration_ms,
                },
            )

            return ExecutionResult(
                success=True,
                output=output,
                duration_ms=duration_ms,
            )

        except TimeoutError as exc:
            await self._publish(
                request,
                "EXECUTION_FAILED",
                {
                    "error_code": "EXECUTION_TIMEOUT",
                },
            )

            raise AgentTimeoutError(
                "Agent execution timed out"
            ) from exc

        except asyncio.CancelledError:
            await self._publish(
                request,
                "EXECUTION_CANCELLED",
            )

            raise

        except Exception as exc:
            await self._publish(
                request,
                "EXECUTION_FAILED",
                {
                    "error_type": type(exc).__name__,
                },
            )

            raise

    async def _run_graph(
            self,
            *,
            graph,
            initial_state,
            runtime_context,
    ):
        graph_task = asyncio.create_task(
            graph.ainvoke(initial_state)
        )

        cancel_task = asyncio.create_task(
            runtime_context.control.cancel_event.wait()
        )

        try:
            done, _ = await asyncio.wait(
                {graph_task, cancel_task},
                return_when=asyncio.FIRST_COMPLETED,
            )

            if cancel_task in done:
                graph_task.cancel()

                try:
                    await graph_task
                except asyncio.CancelledError:
                    pass

                raise AgentCancelledError(
                    "Execution cancelled by runtime control"
                )

            return await graph_task

        except asyncio.CancelledError:
            graph_task.cancel()

            try:
                await graph_task
            except asyncio.CancelledError:
                pass

            raise

        finally:
            if not cancel_task.done():
                cancel_task.cancel()

            try:
                await cancel_task
            except asyncio.CancelledError:
                pass

    async def _publish(
        self,
        request,
        event_type,
        data=None,
    ):
        event = ExecutionEvent(
            event_type=event_type,
            task_id=str(request.task_id),
            execution_id=str(request.execution_id),
            attempt_id=str(request.attempt_id),
            data=data or {},
        )

        await self.event_publisher.publish(event)

async def stream(
    self,
    request,
    runtime_context,
):
    graph_builder = self.graph_registry.get(
        runtime_context.agent.agent_type
    )

    graph = await graph_builder.build(
        runtime_context
    )

    initial_state = {
        "task_input": request.input,
        "messages": [],
        "observations": [],
        "tool_results": [],
        "pending_tool_calls": [],
        "current_step": "started",
    }

    async for mode, chunk in graph.astream(
        initial_state,
        stream_mode=["updates", "messages"],
    ):
        event = await self.stream_adapter.convert(
            mode=mode,
            chunk=chunk,
            request=request,
        )

        if event is not None:
            await self.event_publisher.publish(event)

        yield event