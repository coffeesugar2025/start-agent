class FakeAIMessage:

    def __init__(self, content: str):
        self.content = content


class FakeChatModel:

    async def ainvoke(self, messages):

        return FakeAIMessage(
            "数据库连接池可能耗尽，需要检查连接数和慢 SQL。"
        )

import pytest

from langgraph.graph import START, END, StateGraph


class TestState(dict):
    pass


@pytest.mark.asyncio
async def test_graph_execution():

    builder = StateGraph(TestState)

    async def analyze(state):
        return {
            "result": "incident analyzed"
        }

    builder.add_node(
        "analyze",
        analyze,
    )

    builder.add_edge(
        START,
        "analyze",
    )

    builder.add_edge(
        "analyze",
        END,
    )

    graph = builder.compile()

    result = await graph.ainvoke({})

    assert result["result"] == "incident analyzed"

import pytest


@pytest.mark.asyncio
async def test_tool_permission_denied(
    runtime_context,
    tool_gateway,
):
    with pytest.raises(PermissionError):

        await tool_gateway.invoke(
            tool_name="delete_server",
            arguments={
                "server_id": "server-001"
            },
            runtime_context=runtime_context,
        )


import asyncio
import pytest


@pytest.mark.asyncio
async def test_execution_timeout():

    async def slow_operation():
        await asyncio.sleep(10)

    with pytest.raises(TimeoutError):

        async with asyncio.timeout(0.1):
            await slow_operation()


import asyncio
import pytest


@pytest.mark.asyncio
async def test_runtime_cancellation():

    cancel_event = asyncio.Event()

    async def worker():
        await cancel_event.wait()
        raise asyncio.CancelledError

    task = asyncio.create_task(worker())

    cancel_event.set()

    with pytest.raises(asyncio.CancelledError):
        await task