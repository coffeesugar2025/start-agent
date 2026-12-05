from typing import TypedDict


class InvestigationStep(TypedDict):
    name: str
    status: str
    result: str | None

from typing import Any, TypedDict


class AgentGraphState(TypedDict, total=False):

    task_input: dict[str, Any]

    messages: list[Any]

    observations: list[str]

    tool_results: list[dict[str, Any]]

    pending_tool_calls: list[dict[str, Any]]

    current_step: str

    final_report: dict[str, Any]

    error_code: str | None

    error_message: str | None

async def execute_tools(
    state,
    runtime_context,
    tool_gateway,
):
    results = []

    for call in state.get(
        "pending_tool_calls",
        [],
    ):
        result = await tool_gateway.invoke(
            tool_name=call["name"],
            arguments=call["arguments"],
            runtime_context=runtime_context,
        )

        results.append({
            "tool_name": call["name"],
            "result": result,
        })

    return {
        "tool_results": results,
        "current_step": "tools_completed",
    }

def route_after_analysis(state):

    if state.get("pending_tool_calls"):
        return "execute_tools"

    return "generate_report"