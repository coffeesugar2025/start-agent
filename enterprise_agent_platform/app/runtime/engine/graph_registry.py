from app.runtime.engine.graph_builder import AgentGraphBuilder


class GraphRegistry:

    def __init__(self) -> None:
        self._builders: dict[str, AgentGraphBuilder] = {}

    def register(
        self,
        agent_type: str,
        builder: AgentGraphBuilder,
    ) -> None:
        if agent_type in self._builders:
            raise ValueError(
                f"Agent type already registered: {agent_type}"
            )

        self._builders[agent_type] = builder

    def get(
        self,
        agent_type: str,
    ) -> AgentGraphBuilder:
        builder = self._builders.get(agent_type)

        if builder is None:
            raise ValueError(
                f"Unsupported agent type: {agent_type}"
            )

        return builder