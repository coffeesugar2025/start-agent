from typing import Any
from uuid import UUID

from langgraph.checkpoint.base import BaseCheckpointSaver

from app.runtime.state.models import StateSnapshot


class LangGraphStateReader:

    def __init__(
        self,
        graph,
        checkpointer: BaseCheckpointSaver,
    ):
        self.graph = graph
        self.checkpointer = checkpointer

    @staticmethod
    def _build_config(
        thread_id: str,
        checkpoint_id: str | None = None,
    ) -> dict[str, Any]:

        configurable = {
            "thread_id": thread_id,
        }

        if checkpoint_id:
            configurable["checkpoint_id"] = checkpoint_id

        return {
            "configurable": configurable,
        }

    async def get_state(
        self,
        thread_id: str,
    ) -> StateSnapshot | None:

        config = self._build_config(thread_id)

        snapshot = await self.graph.aget_state(config)

        if snapshot is None:
            return None

        checkpoint_config = snapshot.config or {}
        configurable = checkpoint_config.get(
            "configurable", {}
        )

        parent_config = snapshot.parent_config or {}
        parent_configurable = parent_config.get(
            "configurable", {}
        )

        return StateSnapshot(
            thread_id=thread_id,
            checkpoint_id=configurable.get(
                "checkpoint_id"
            ),
            parent_checkpoint_id=parent_configurable.get(
                "checkpoint_id"
            ),
            values=dict(snapshot.values or {}),
            next_nodes=tuple(snapshot.next or ()),
            metadata=dict(snapshot.metadata or {}),
        )

    async def get_state_history(
        self,
        thread_id: str,
        limit: int = 20,
    ) -> list[StateSnapshot]:

        if limit < 1 or limit > 100:
            raise ValueError(
                "limit must be between 1 and 100"
            )

        config = self._build_config(thread_id)

        history = []

        async for snapshot in self.graph.aget_state_history(
            config,
            limit=limit,
        ):

            checkpoint_config = snapshot.config or {}
            configurable = checkpoint_config.get(
                "configurable", {}
            )

            parent_config = snapshot.parent_config or {}
            parent_configurable = parent_config.get(
                "configurable", {}
            )

            history.append(
                StateSnapshot(
                    thread_id=thread_id,
                    checkpoint_id=configurable.get(
                        "checkpoint_id"
                    ),
                    parent_checkpoint_id=parent_configurable.get(
                        "checkpoint_id"
                    ),
                    values=dict(snapshot.values or {}),
                    next_nodes=tuple(snapshot.next or ()),
                    metadata=dict(snapshot.metadata or {}),
                )
            )

        return history