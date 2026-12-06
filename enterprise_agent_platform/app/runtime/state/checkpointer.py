from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from langgraph.checkpoint.postgres.aio import (
    AsyncPostgresSaver,
)


@asynccontextmanager
async def create_checkpointer(
    database_url: str,
) -> AsyncIterator[AsyncPostgresSaver]:

    async with AsyncPostgresSaver.from_conn_string(
        database_url
    ) as checkpointer:

        # 首次部署时创建 Checkpoint 所需的表
        await checkpointer.setup()

        yield checkpointer

async def execute_graph(
    graph,
    task_input: dict,
    execution_id: str,
):

    config = {
        "configurable": {
            "thread_id": str(execution_id),
        }
    }

    result = await graph.ainvoke(
        task_input,
        config=config,
    )

    return result