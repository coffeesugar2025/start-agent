
"""
02_reasoning_and_planning.py

Agent Reasoning & Planning

实现：
1. ReAct
2. Planning
3. Plan-and-Solve

业务场景：
调查生产服务器 server-01 响应变慢的原因。

说明：
本示例使用规则模拟 Agent 推理。
工具使用模拟数据。
"""

from dataclasses import dataclass, field
from typing import Any, Callable


# ============================================================
# 1. Tools
# ============================================================

def query_server_metrics(server_id: str) -> dict:
    return {
        "server_id": server_id,
        "cpu_usage": 92,
        "memory_usage": 48,
        "disk_usage": 65,
        "latency_ms": 3200,
    }


def query_cpu_processes(server_id: str) -> dict:
    return {
        "server_id": server_id,
        "processes": [
            {"name": "java", "cpu": 72},
            {"name": "python", "cpu": 15},
        ],
    }


def query_application_logs(server_id: str) -> dict:
    return {
        "server_id": server_id,
        "errors": [
            "Database connection timeout",
            "Connection pool exhausted",
        ],
    }


TOOLS: dict[str, Callable[..., dict]] = {
    "query_server_metrics": query_server_metrics,
    "query_cpu_processes": query_cpu_processes,
    "query_application_logs": query_application_logs,
}


# ============================================================
# 2. Agent State
# ============================================================

@dataclass
class AgentState:
    task: str
    server_id: str

    observations: list[dict] = field(default_factory=list)
    results: dict[str, Any] = field(default_factory=dict)

    iteration: int = 0
    max_iterations: int = 10


# ============================================================
# 3. Agent Action
# ============================================================

@dataclass
class AgentAction:
    decision: str
    tool_name: str | None = None
    arguments: dict = field(default_factory=dict)
    reason: str = ""


# ============================================================
# 4. Tool Executor
# ============================================================

def execute_tool(
    tool_name: str,
    arguments: dict,
) -> dict:

    if tool_name not in TOOLS:
        raise ValueError(f"Unknown tool: {tool_name}")

    tool = TOOLS[tool_name]

    return tool(**arguments)


# ============================================================
# 5. ReAct
# ============================================================

def react_agent(state: AgentState):

    print("\n========== ReAct ==========")

    while state.iteration < state.max_iterations:

        print(f"\nIteration: {state.iteration + 1}")

        # Observe
        print("[Observe] 获取当前结果")

        # Think
        print("[Think] 分析下一步行动")

        if "metrics" not in state.results:

            action = AgentAction(
                decision="call_tool",
                tool_name="query_server_metrics",
                arguments={"server_id": state.server_id},
                reason="需要查询服务器指标",
            )

        elif (
            state.results["metrics"]["cpu_usage"] > 80
            and "processes" not in state.results
        ):

            action = AgentAction(
                decision="call_tool",
                tool_name="query_cpu_processes",
                arguments={"server_id": state.server_id},
                reason="CPU 使用率过高",
            )

        elif "processes" in state.results and "logs" not in state.results:

            action = AgentAction(
                decision="call_tool",
                tool_name="query_application_logs",
                arguments={"server_id": state.server_id},
                reason="进一步调查应用日志",
            )

        else:
            print("[Final] 调查完成")
            break

        # Act
        print(f"[Act] {action.tool_name}")
        result = execute_tool(
            action.tool_name,
            action.arguments,
        )

        # Update State
        if action.tool_name == "query_server_metrics":
            state.results["metrics"] = result

        elif action.tool_name == "query_cpu_processes":
            state.results["processes"] = result

        elif action.tool_name == "query_application_logs":
            state.results["logs"] = result

        state.iteration += 1

    return state.results


# ============================================================
# 6. Planning
# ============================================================

def generate_plan() -> list[dict]:

    print("\n========== Planning ==========")
    print("[Planner] 正在生成任务计划")

    return [
        {
            "step": 1,
            "name": "query_server_metrics",
            "description": "查询服务器指标",
            "status": "pending",
        },
        {
            "step": 2,
            "name": "query_cpu_processes",
            "description": "查询 CPU 高占用进程",
            "status": "pending",
        },
        {
            "step": 3,
            "name": "query_application_logs",
            "description": "查询应用日志",
            "status": "pending",
        },
    ]


def planning_agent(state: AgentState):

    plan = generate_plan()

    print("\n[Executor] 开始执行计划")

    for step in plan:

        if state.iteration >= state.max_iterations:
            print("[Stop] 超过最大执行次数")
            break

        tool_name = step["name"]

        print(f"\n执行 Step {step['step']}: {step['description']}")

        # Act
        result = execute_tool(
            tool_name,
            {"server_id": state.server_id},
        )

        # Update State
        if tool_name == "query_server_metrics":
            state.results["metrics"] = result

        elif tool_name == "query_cpu_processes":
            state.results["processes"] = result

        elif tool_name == "query_application_logs":
            state.results["logs"] = result

        step["status"] = "completed"
        step["result"] = result

        state.iteration += 1

        print("[Observe] 已获取执行结果")

    return {
        "plan": plan,
        "results": state.results,
    }


# ============================================================
# 7. Plan-and-Solve
# ============================================================

def plan_and_solve(state: AgentState):

    print("\n========== Plan-and-Solve ==========")

    # Phase 1: Planning
    plan = generate_plan()

    # Phase 2: Solve
    print("\n[Solve] 按计划逐步解决问题")

    solved_results = []

    for step in plan:

        tool_name = step["name"]

        print(f"\n[Solve] Step {step['step']}: {step['description']}")

        if state.iteration >= state.max_iterations:
            print("[Stop] 超过最大执行次数")
            break

        result = execute_tool(
            tool_name,
            {"server_id": state.server_id},
        )

        solved_results.append({
            "step": step["step"],
            "tool": tool_name,
            "result": result,
        })

        step["status"] = "completed"
        step["result"] = result

        state.iteration += 1

    # Phase 3: Aggregate
    print("\n[Aggregate] 汇总执行结果")

    return {
        "plan": plan,
        "solved_results": solved_results,
    }


# ============================================================
# 8. Main
# ============================================================

def main():

    task = "调查生产服务器 server-01 响应变慢的原因"

    # ReAct
    react_state = AgentState(
        task=task,
        server_id="server-01",
    )

    react_result = react_agent(react_state)

    # Planning
    planning_state = AgentState(
        task=task,
        server_id="server-01",
    )

    planning_result = planning_agent(planning_state)

    # Plan-and-Solve
    solve_state = AgentState(
        task=task,
        server_id="server-01",
    )

    solve_result = plan_and_solve(solve_state)

    print("\n========== Summary ==========")

    print("ReAct:", react_result)
    print("Planning:", planning_result)
    print("Plan-and-Solve:", solve_result)


if __name__ == "__main__":
    main()