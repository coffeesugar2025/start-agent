
"""
03_tool_calling.py

Tool Calling 基础实战

学习内容：
1. Tool Definition
2. Tool Registry
3. Parameter Validation
4. Tool Routing
5. Tool Execution
6. Result Handling

业务场景：
企业 IT 故障调查 Agent

说明：
使用模拟工具，不连接真实监控系统。
"""

from dataclasses import dataclass
from typing import Any, Callable

from pydantic import BaseModel, ConfigDict, Field, ValidationError


# ============================================================
# 1. Tool Argument Schemas
# ============================================================

class QueryCPUArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    server_id: str = Field(
        min_length=1,
        max_length=100
    )


class QueryMemoryArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    server_id: str = Field(
        min_length=1,
        max_length=100
    )


class QueryLogsArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    server_id: str = Field(
        min_length=1,
        max_length=100
    )

    limit: int = Field(
        default=10,
        ge=1,
        le=100
    )


# ============================================================
# 2. Tool Handlers
# ============================================================

def query_cpu_usage(server_id: str) -> dict[str, Any]:
    print(f"[TOOL] Query CPU: {server_id}")

    return {
        "server_id": server_id,
        "cpu_usage": 92,
    }


def query_memory_usage(server_id: str) -> dict[str, Any]:
    print(f"[TOOL] Query Memory: {server_id}")

    return {
        "server_id": server_id,
        "memory_usage": 48,
    }


def query_application_logs(
    server_id: str,
    limit: int = 10,
) -> dict[str, Any]:
    print(f"[TOOL] Query Logs: {server_id}")

    logs = [
        "Database connection timeout",
        "Connection pool exhausted",
        "Request waiting for database connection",
    ]

    return {
        "server_id": server_id,
        "logs": logs[:limit],
    }


# ============================================================
# 3. Tool Definition
# ============================================================

@dataclass
class ToolDefinition:
    name: str
    description: str
    args_schema: type[BaseModel]
    handler: Callable[..., Any]
    permission: str
    timeout_seconds: int = 10
    enabled: bool = True


# ============================================================
# 4. Tool Registry
# ============================================================

class ToolRegistry:

    def __init__(self):
        self._tools: dict[str, ToolDefinition] = {}

    def register(self, tool: ToolDefinition):
        if tool.name in self._tools:
            raise ValueError(
                f"Tool already registered: {tool.name}"
            )

        self._tools[tool.name] = tool

        print(f"[REGISTRY] Registered: {tool.name}")

    def get(self, name: str) -> ToolDefinition:

        if name not in self._tools:
            raise ValueError(
                f"Unknown tool: {name}"
            )

        return self._tools[name]

    def list_tools(self) -> list[ToolDefinition]:
        return list(self._tools.values())


# ============================================================
# 5. Register Tools
# ============================================================

registry = ToolRegistry()

registry.register(
    ToolDefinition(
        name="query_cpu_usage",
        description="查询服务器 CPU 使用率",
        args_schema=QueryCPUArgs,
        handler=query_cpu_usage,
        permission="monitoring:read",
    )
)

registry.register(
    ToolDefinition(
        name="query_memory_usage",
        description="查询服务器内存使用率",
        args_schema=QueryMemoryArgs,
        handler=query_memory_usage,
        permission="monitoring:read",
    )
)

registry.register(
    ToolDefinition(
        name="query_application_logs",
        description="查询服务器应用日志",
        args_schema=QueryLogsArgs,
        handler=query_application_logs,
        permission="logs:read",
    )
)


# ============================================================
# 6. Parameter Validator
# ============================================================

class ParameterValidator:

    @staticmethod
    def validate(
        tool: ToolDefinition,
        arguments: dict[str, Any],
    ) -> dict[str, Any]:

        validated = tool.args_schema.model_validate(
            arguments
        )

        return validated.model_dump()


# ============================================================
# 7. Tool Router
# ============================================================

class ToolRouter:

    def __init__(self, registry: ToolRegistry):
        self.registry = registry

    def route(
        self,
        tool_name: str,
        arguments: dict[str, Any],
    ) -> dict[str, Any]:

        print(f"\n[ROUTER] Routing tool: {tool_name}")

        # Step 1: 查找工具
        tool = self.registry.get(tool_name)

        # Step 2: 检查工具状态
        if not tool.enabled:
            raise RuntimeError(
                f"Tool is disabled: {tool_name}"
            )

        # Step 3: 参数校验
        validated_arguments = ParameterValidator.validate(
            tool,
            arguments,
        )

        # Step 4: 执行工具
        return self.execute(
            tool,
            validated_arguments,
        )

    @staticmethod
    def execute(
        tool: ToolDefinition,
        arguments: dict[str, Any],
    ) -> dict[str, Any]:

        print(f"[EXECUTOR] Executing: {tool.name}")

        try:
            result = tool.handler(**arguments)

            return {
                "tool_name": tool.name,
                "status": "success",
                "result": result,
                "error": None,
            }

        except Exception as exc:

            return {
                "tool_name": tool.name,
                "status": "failed",
                "result": None,
                "error": str(exc),
            }


# ============================================================
# 8. Agent Tool Calling
# ============================================================

class Agent:

    def __init__(self, router: ToolRouter):
        self.router = router

    def call_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
    ) -> dict[str, Any]:

        print("\n[AGENT] Requesting tool call")

        return self.router.route(
            tool_name,
            arguments,
        )


# ============================================================
# 9. Main
# ============================================================

def main():

    print("\n========== Tool Calling Demo ==========")

    router = ToolRouter(registry)

    agent = Agent(router)

    server_id = "server-01"

    # 1. 查询 CPU
    cpu_result = agent.call_tool(
        "query_cpu_usage",
        {
            "server_id": server_id,
        },
    )

    # 2. 查询内存
    memory_result = agent.call_tool(
        "query_memory_usage",
        {
            "server_id": server_id,
        },
    )

    # 3. 查询日志
    logs_result = agent.call_tool(
        "query_application_logs",
        {
            "server_id": server_id,
            "limit": 10,
        },
    )

    print("\n========== Tool Results ==========")

    print(cpu_result)
    print(memory_result)
    print(logs_result)

    # 4. 汇总结果
    print("\n========== Summary ==========")

    print(
        f"CPU: {cpu_result['result']['cpu_usage']}%"
    )

    print(
        f"Memory: {memory_result['result']['memory_usage']}%"
    )

    print(
        f"Logs: {logs_result['result']['logs']}"
    )


if __name__ == "__main__":
    main()
