from typing import Any

from langgraph.graph import END, START, StateGraph

from app.runtime.engine.graph_state import AgentGraphState
from app.runtime.engine.graph_builder import AgentGraphBuilder

from app.runtime.engine.agents.it_incident.nodes import (
    analyze_incident,
    generate_report,
)


class ITIncidentGraphBuilder(AgentGraphBuilder):

    async def build(
        self,
        runtime_context: Any,
    ):

        builder = StateGraph(AgentGraphState)

        async def analyze_node(state):
            return await analyze_incident(
                state,
                runtime_context,
            )

        async def report_node(state):
            return await generate_report(
                state,
                runtime_context,
            )

        builder.add_node(
            "analyze_incident",
            analyze_node,
        )

        builder.add_node(
            "generate_report",
            report_node,
        )

        builder.add_edge(
            START,
            "analyze_incident",
        )

        builder.add_edge(
            "analyze_incident",
            "generate_report",
        )

        builder.add_edge(
            "generate_report",
            END,
        )

        return builder.compile()