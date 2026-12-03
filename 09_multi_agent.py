# 09_multi_agent.py

import asyncio
import uuid

from dataclasses import dataclass, field
from typing import Any


# =====================================================
# 1. Agent Task
# =====================================================

@dataclass
class AgentTask:

    task_id: str

    parent_task_id: str | None

    assigned_agent: str

    objective: str

    input_context: dict[str, Any]

    timeout: int = 10

    correlation_id: str = field(
        default_factory=lambda: str(uuid.uuid4())
    )


# =====================================================
# 2. Agent Result
# =====================================================

@dataclass
class AgentResult:

    task_id: str

    agent_name: str

    status: str

    findings: list[str] = field(default_factory=list)

    evidence: list[dict] = field(default_factory=list)

    hypotheses: list[str] = field(default_factory=list)

    limitations: list[str] = field(default_factory=list)

    errors: list[str] = field(default_factory=list)


# =====================================================
# 3. Agent Definition
# =====================================================

@dataclass
class AgentDefinition:

    name: str

    description: str

    capabilities: list[str]


# =====================================================
# 4. Agent Registry
# =====================================================

class AgentRegistry:

    def __init__(self):

        self.agents = {}

    def register(self, definition, agent):

        if definition.name in self.agents:
            raise ValueError(
                f"Agent already registered: {definition.name}"
            )

        self.agents[definition.name] = {
            "definition": definition,
            "agent": agent
        }

    def get_agent(self, name):

        if name not in self.agents:
            raise KeyError(
                f"Agent not found: {name}"
            )

        return self.agents[name]["agent"]

    def list_agents(self):

        return list(self.agents.keys())


# =====================================================
# 5. Base Agent
# =====================================================

class BaseAgent:

    def __init__(self, name):

        self.name = name

    async def run(self, task: AgentTask) -> AgentResult:

        raise NotImplementedError


# =====================================================
# 6. Monitoring Agent
# =====================================================

class MonitoringAgent(BaseAgent):

    def __init__(self):

        super().__init__("monitoring")

    async def run(self, task):

        await asyncio.sleep(2)

        return AgentResult(

            task_id=task.task_id,

            agent_name=self.name,

            status="success",

            findings=[
                "订单服务 CPU 使用率达到 92%",
                "订单服务请求延迟明显增加"
            ],

            evidence=[
                {
                    "source": "prometheus",
                    "metric": "cpu_usage",
                    "value": 92,
                    "unit": "%"
                }
            ],

            hypotheses=[
                "CPU 资源竞争可能影响服务响应速度"
            ]
        )


# =====================================================
# 7. Database Agent
# =====================================================

class DatabaseAgent(BaseAgent):

    def __init__(self):

        super().__init__("database")

    async def run(self, task):

        await asyncio.sleep(3)

        return AgentResult(

            task_id=task.task_id,

            agent_name=self.name,

            status="success",

            findings=[
                "数据库连接池使用率达到 98%",
                "存在数据库连接等待"
            ],

            evidence=[
                {
                    "source": "database_monitor",
                    "metric": "connection_pool_usage",
                    "value": 98,
                    "unit": "%"
                }
            ],

            hypotheses=[
                "连接池资源紧张可能导致请求排队"
            ]
        )


# =====================================================
# 8. Network Agent
# =====================================================

class NetworkAgent(BaseAgent):

    def __init__(self):

        super().__init__("network")

    async def run(self, task):

        await asyncio.sleep(2)

        return AgentResult(

            task_id=task.task_id,

            agent_name=self.name,

            status="success",

            findings=[
                "网络延迟处于正常范围",
                "未发现明显丢包"
            ],

            evidence=[
                {
                    "source": "network_monitor",
                    "metric": "packet_loss",
                    "value": 0,
                    "unit": "%"
                }
            ],

            hypotheses=[],

            limitations=[
                "仅检查了当前采样窗口"
            ]
        )


# =====================================================
# 9. Result Aggregator
# =====================================================

class ResultAggregator:

    def aggregate(self, results):

        findings = []

        hypotheses = []

        limitations = []

        failed_agents = []

        for result in results:

            if result.status != "success":

                failed_agents.append(
                    result.agent_name
                )

                continue

            findings.extend(
                result.findings
            )

            hypotheses.extend(
                result.hypotheses
            )

            limitations.extend(
                result.limitations
            )

        return {

            "status": (
                "partial"
                if failed_agents
                else "success"
            ),

            "findings": findings,

            "hypotheses": hypotheses,

            "limitations": limitations,

            "failed_agents": failed_agents,

            "evidence": [
                evidence
                for result in results
                for evidence in result.evidence
            ]
        }


# =====================================================
# 10. Supervisor Agent
# =====================================================

class SupervisorAgent:

    def __init__(self, registry):

        self.registry = registry

    def plan(self, user_request):

        tasks = [

            AgentTask(
                task_id="task-monitoring",
                parent_task_id=None,
                assigned_agent="monitoring",
                objective="调查订单服务 CPU、内存和延迟",
                input_context={
                    "service": "order-service"
                }
            ),

            AgentTask(
                task_id="task-database",
                parent_task_id=None,
                assigned_agent="database",
                objective="调查数据库连接池和慢查询",
                input_context={
                    "service": "order-service"
                }
            ),

            AgentTask(
                task_id="task-network",
                parent_task_id=None,
                assigned_agent="network",
                objective="调查订单服务网络延迟和丢包",
                input_context={
                    "service": "order-service"
                }
            )

        ]

        return tasks


# =====================================================
# 11. Multi-Agent Orchestrator
# =====================================================

class MultiAgentOrchestrator:

    def __init__(
        self,
        registry,
        max_concurrency=3
    ):

        self.registry = registry

        self.semaphore = asyncio.Semaphore(
            max_concurrency
        )

    async def execute_one(self, task):

        async with self.semaphore:

            agent = self.registry.get_agent(
                task.assigned_agent
            )

            try:

                result = await asyncio.wait_for(

                    agent.run(task),

                    timeout=task.timeout

                )

                return result

            except asyncio.TimeoutError:

                return AgentResult(

                    task_id=task.task_id,

                    agent_name=task.assigned_agent,

                    status="timeout",

                    errors=["Agent execution timeout"]

                )

            except Exception as exc:

                return AgentResult(

                    task_id=task.task_id,

                    agent_name=task.assigned_agent,

                    status="failed",

                    errors=[str(exc)]

                )

    async def execute(self, tasks):

        results = await asyncio.gather(

            *[
                self.execute_one(task)
                for task in tasks
            ]

        )

        return results


# =====================================================
# 12. Main
# =====================================================

async def main():

    registry = AgentRegistry()

    registry.register(

        AgentDefinition(
            name="monitoring",
            description="系统监控调查",
            capabilities=[
                "cpu_analysis",
                "memory_analysis"
            ]
        ),

        MonitoringAgent()

    )

    registry.register(

        AgentDefinition(
            name="database",
            description="数据库调查",
            capabilities=[
                "connection_pool_analysis",
                "slow_query_analysis"
            ]
        ),

        DatabaseAgent()

    )

    registry.register(

        AgentDefinition(
            name="network",
            description="网络调查",
            capabilities=[
                "latency_analysis",
                "packet_loss_analysis"
            ]
        ),

        NetworkAgent()

    )

    supervisor = SupervisorAgent(registry)

    orchestrator = MultiAgentOrchestrator(
        registry,
        max_concurrency=3
    )

    aggregator = ResultAggregator()

    user_request = "订单服务响应缓慢，请调查原因"

    print("\nUser Request:")
    print(user_request)

    # 1. Supervisor 创建任务

    tasks = supervisor.plan(
        user_request
    )

    print("\nDelegated Tasks:")

    for task in tasks:

        print(
            task.assigned_agent,
            task.objective
        )

    # 2. 并行执行

    results = await orchestrator.execute(
        tasks
    )

    # 3. 聚合结果

    report = aggregator.aggregate(
        results
    )

    # 4. 输出报告

    print("\nFinal Report:")

    print(report)


if __name__ == "__main__":

    asyncio.run(main())