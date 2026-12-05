from typing import Any

from langchain_core.messages import HumanMessage

from app.runtime.engine.graph_state import AgentGraphState


async def analyze_incident(
    state: AgentGraphState,
    runtime_context: Any,
) -> dict:
    task_input = state["task_input"]

    description = task_input["description"]

    model = runtime_context.resources.get("chat_model")

    response = await model.ainvoke(
        [
            HumanMessage(
                content=(
                    "你是一名 IT 运维专家。\n"
                    "请分析下面的故障描述，"
                    "识别可能原因和排查方向。\n\n"
                    f"故障描述：{description}"
                )
            )
        ]
    )

    return {
        "observations": [
            str(response.content)
        ],
        "current_step": "analysis_completed",
    }


async def generate_report(
    state: AgentGraphState,
    runtime_context: Any,
) -> dict:
    observations = state.get("observations", [])

    model = runtime_context.resources.get("chat_model")

    response = await model.ainvoke(
        [
            HumanMessage(
                content=(
                    "请根据以下调查结果生成故障分析报告。\n\n"
                    f"{observations}"
                )
            )
        ]
    )

    return {
        "final_report": {
            "summary": str(response.content),
            "observations": observations,
        },
        "current_step": "completed",
    }