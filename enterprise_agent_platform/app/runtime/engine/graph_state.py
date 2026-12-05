from typing import Any, TypedDict


class InvestigationStep(TypedDict):
    name: str
    status: str
    result: str | None


class AgentGraphState(TypedDict, total=False):

    # 输入
    task_input: dict[str, Any]

    # 执行过程
    messages: list[Any]

    current_step: str

    investigation_steps: list[InvestigationStep]

    observations: list[str]

    tool_results: list[dict[str, Any]]

    # 输出
    final_report: dict[str, Any]

    # 错误信息
    error_code: str | None

    error_message: str | None