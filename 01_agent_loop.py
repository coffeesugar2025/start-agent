
"""
01_agent_loop.py

Agent Loop 基础示例

核心流程：
Observe -> Think -> Act -> Observe -> Think -> Act -> ... -> Finalize

业务场景：
企业 IT 故障调查 Agent

任务：
调查生产服务器 server-01 响应变慢的原因。

说明：
1. 使用模拟工具模拟外部系统。
2. 使用规则模拟 LLM 的决策过程。
3. 重点理解 Agent Loop 的运行机制。
4. 不依赖 LangChain / LangGraph。
5. 后续可以将 Think 替换为真实 LLM。
"""

from dataclasses import dataclass, field
from typing import Any, Callable


# ============================================================
# 1. Agent State
# ============================================================

@dataclass
class AgentState:
    """保存 Agent 当前任务的执行状态。"""

    task_id: str
    user_request: str
    server_id: str

    iteration: int = 0
    max_iterations: int = 10

    observations: list[dict[str, Any]] = field(default_factory=list)
    tool_results: dict[str, Any] = field(default_factory=dict)

    status: str = "running"
    final_answer: str | None = None


# ============================================================
# 2. Action Definition
# ============================================================

@dataclass
class AgentAction:
    """Think 阶段输出的结构化决策。"""

    decision: str
    tool_name: str | None = None
    arguments: dict[str, Any] = field(default_factory=dict)
    reason: str = ""


# ============================================================
# 3. Observe
# ============================================================

def observe(state: AgentState) -> dict[str, Any]:
    """
    Observe 阶段：
    获取用户任务、当前 State 和历史工具执行结果。
    """

    observation = {
        "task_id": state.task_id,
        "user_request": state.user_request,
        "server_id": state.server_id,
        "iteration": state.iteration,
        "tool_results": state.tool_results.copy(),
        "status": state.status,
    }

    state.observations.append(observation)

    print("\n" + "=" * 60)
    print("[OBSERVE] 观察当前环境")
    print("=" * 60)
    print(f"任务：{state.user_request}")
    print(f"服务器：{state.server_id}")
    print(f"当前轮次：{state.iteration}")

    if state.tool_results:
        print("已获取的工具结果：")
        for name, result in state.tool_results.items():
            print(f"  - {name}: {result}")
    else:
        print("当前还没有工具执行结果。")

    return observation


# ============================================================
# 4. Tools
# ============================================================

def query_server_metrics(server_id: str) -> dict[str, Any]:
    """模拟查询服务器监控指标。"""

    print(f"[TOOL] 正在查询服务器指标：{server_id}")

    return {
        "server_id": server_id,
        "cpu_usage": 92,
        "memory_usage": 48,
        "disk_usage": 65,
        "latency_ms": 3200,
    }


def query_cpu_processes(
    server_id: str,
    top_n: int = 10
) -> dict[str, Any]:
    """模拟查询 CPU 占用最高的进程。"""

    print(f"[TOOL] 正在查询 CPU 进程：{server_id}")

    return {
        "server_id": server_id,
        "processes": [
            {
                "pid": 1001,
                "name": "java",
                "cpu_percent": 72,
            },
            {
                "pid": 1002,
                "name": "python",
                "cpu_percent": 15,
            },
        ][:top_n],
    }


def query_application_logs(server_id: str) -> dict[str, Any]:
    """模拟查询应用日志。"""

    print(f"[TOOL] 正在查询应用日志：{server_id}")

    return {
        "server_id": server_id,
        "errors": [
            "Database connection timeout",
            "Connection pool exhausted",
            "Request waiting for database connection",
        ],
    }


# ============================================================
# 5. Tool Registry
# ============================================================

TOOLS: dict[str, Callable[..., dict[str, Any]]] = {
    "query_server_metrics": query_server_metrics,
    "query_cpu_processes": query_cpu_processes,
    "query_application_logs": query_application_logs,
}


# ============================================================
# 6. Think
# ============================================================

def think(observation: dict[str, Any]) -> AgentAction:
    """
    Think 阶段：
    根据当前观察结果，决定下一步行动。

    当前使用规则模拟 LLM 决策。
    后续可以替换成真实 LLM + Function Calling。
    """

    print("\n[THINK] 分析当前状态并制定决策")

    results = observation["tool_results"]
    server_id = observation["server_id"]

    # 第一步：查询服务器指标
    if "query_server_metrics" not in results:

        return AgentAction(
            decision="call_tool",
            tool_name="query_server_metrics",
            arguments={
                "server_id": server_id,
            },
            reason="需要先获取服务器的基础监控指标。",
        )

    # 第二步：判断 CPU 是否异常
    metrics = results["query_server_metrics"]

    if (
        metrics["cpu_usage"] > 80
        and "query_cpu_processes" not in results
    ):

        return AgentAction(
            decision="call_tool",
            tool_name="query_cpu_processes",
            arguments={
                "server_id": server_id,
                "top_n": 10,
            },
            reason="CPU 使用率超过 80%，需要调查高占用进程。",
        )

    # 第三步：查询应用日志
    if (
        "query_cpu_processes" in results
        and "query_application_logs" not in results
    ):

        return AgentAction(
            decision="call_tool",
            tool_name="query_application_logs",
            arguments={
                "server_id": server_id,
            },
            reason="已经发现 CPU 高占用进程，需要进一步检查应用日志。",
        )

    # 第四步：证据收集完成，整理报告
    if "query_application_logs" in results:

        return AgentAction(
            decision="finalize",
            reason="已经收集到服务器指标、进程信息和应用日志。",
        )

    # 如果 CPU 正常，则不需要继续调查进程
    return AgentAction(
        decision="finalize",
        reason="当前监控指标未发现需要进一步调查的 CPU 异常。",
    )


# ============================================================
# 7. Act
# ============================================================

def act(
    action: AgentAction,
    state: AgentState,
) -> dict[str, Any]:
    """
    Act 阶段：
    根据 Think 的决策执行工具。

    注意：
    这里是一个简化版本。
    企业级 Runtime 还需要加入 RBAC、参数校验、
    租户隔离、超时、审计和幂等控制。
    """

    print("\n[ACT] 执行决策")
    print(f"决策类型：{action.decision}")
    print(f"决策原因：{action.reason}")

    if action.decision != "call_tool":
        return {
            "status": "skipped",
        }

    tool_name = action.tool_name

    if tool_name not in TOOLS:
        raise ValueError(f"不允许调用未知工具：{tool_name}")

    tool = TOOLS[tool_name]

    try:
        result = tool(**action.arguments)

        tool_result = {
            "status": "success",
            "result": result,
        }

        print(f"[ACT] 工具执行成功：{tool_name}")

        return tool_result

    except Exception as exc:
        print(f"[ACT] 工具执行失败：{exc}")

        return {
            "status": "failed",
            "error": str(exc),
        }


# ============================================================
# 8. Final Answer
# ============================================================

def generate_final_answer(state: AgentState) -> str:
    """根据收集到的证据生成最终调查报告。"""

    results = state.tool_results

    metrics = results.get("query_server_metrics", {})
    processes = results.get("query_cpu_processes", {})
    logs = results.get("query_application_logs", {})

    process_list = processes.get("processes", [])
    errors = logs.get("errors", [])

    top_process = (
        max(process_list, key=lambda item: item["cpu_percent"])
        if process_list
        else None
    )

    if metrics.get("cpu_usage", 0) > 80:
        cpu_conclusion = "CPU 使用率异常偏高。"
    else:
        cpu_conclusion = "CPU 使用率未发现明显异常。"

    report = f"""
================ 故障调查报告 ================

任务 ID：{state.task_id}
目标服务器：{state.server_id}

一、服务器监控指标

CPU 使用率：{metrics.get("cpu_usage", "未知")}%
内存使用率：{metrics.get("memory_usage", "未知")}%
磁盘使用率：{metrics.get("disk_usage", "未知")}%
接口延迟：{metrics.get("latency_ms", "未知")} ms

二、进程调查

{cpu_conclusion}

最高 CPU 占用进程：
{top_process}

三、应用日志

{errors}

四、初步故障结论

服务器 CPU 使用率达到较高水平。
Java 进程占用较多 CPU 资源。
应用日志出现数据库连接超时和连接池耗尽信息。

初步判断：
数据库连接池耗尽可能导致应用请求等待，
进而造成接口响应时间增加。

五、建议措施

1. 检查数据库慢查询。
2. 检查数据库连接泄漏。
3. 评估数据库连接池配置。
4. 结合监控数据进一步确认根因。
5. 生产环境配置修改必须经过人工审批。

================================================
"""

    return report


# ============================================================
# 9. Agent Loop
# ============================================================

def run_agent(state: AgentState) -> str:
    """
    Agent 主循环：

    Observe -> Think -> Act -> Observe
    """

    print("\nAgent 开始执行任务")
    print(f"Task ID: {state.task_id}")

    while state.status == "running":

        # 终止条件：最大迭代次数
        if state.iteration >= state.max_iterations:
            state.status = "max_iterations_reached"
            print("\n[STOP] 已达到最大执行轮次。")
            break

        # 1. Observe
        observation = observe(state)

        # 2. Think
        action = think(observation)

        # 3. 判断是否结束
        if action.decision == "finalize":

            print("\n[FINALIZE] Agent 决定结束任务。")

            state.final_answer = generate_final_answer(state)
            state.status = "completed"

            break

        # 4. Act
        result = act(action, state)

        # 5. 保存工具结果
        if action.tool_name:

            if result["status"] == "success":
                state.tool_results[action.tool_name] = result["result"]

            else:
                # 本示例不实现自动重试。
                state.status = "failed"
                state.final_answer = (
                    f"工具 {action.tool_name} 执行失败："
                    f"{result.get('error', '未知错误')}"
                )
                break

        # 进入下一轮
        state.iteration += 1

    if state.status == "max_iterations_reached":
        state.final_answer = "任务未完成：超过最大执行轮次。"

    if state.final_answer is None:
        state.final_answer = "任务未能完成。"

    return state.final_answer


# ============================================================
# 10. Main
# ============================================================

def main():

    # 创建 Agent State
    state = AgentState(
        task_id="task-001",
        user_request="调查生产服务器 server-01 响应变慢的原因",
        server_id="server-01",
        max_iterations=10,
    )

    # 启动 Agent
    final_answer = run_agent(state)

    # 输出结果
    print("\n" + final_answer)

    print(f"\nAgent 最终状态：{state.status}")
    print(f"工具调用次数：{len(state.tool_results)}")
    print(f"执行轮次：{state.iteration}")


if __name__ == "__main__":
    main()
