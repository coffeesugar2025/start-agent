from typing import Any, Protocol

from app.runtime.context.models import RuntimeContext


class ToolGateway(Protocol):

    async def invoke(
        self,
        *,
        tool_name: str,
        arguments: dict[str, Any],
        runtime_context: RuntimeContext,
    ) -> Any:
        ...


from typing import Any


class DefaultToolGateway:

    def __init__(
        self,
        authorization_service,
        tool_registry,
    ):
        self.authorization_service = (
            authorization_service
        )

        self.tool_registry = tool_registry

    async def invoke(
        self,
        *,
        tool_name: str,
        arguments: dict[str, Any],
        runtime_context,
    ) -> Any:

        identity = runtime_context.identity

        # 1. 查询工具定义
        tool = self.tool_registry.get(tool_name)

        # 2. 检查当前身份是否有权限
        await self.authorization_service.check_tool_access(
            tenant_id=identity.tenant_id,
            user_id=identity.user_id,
            permissions=identity.permissions,
            tool_name=tool_name,
        )

        # 3. 检查租户资源范围
        await self.authorization_service.check_resource_scope(
            tenant_id=identity.tenant_id,
            tool_name=tool_name,
            arguments=arguments,
        )

        # 4. 校验工具参数
        validated_arguments = (
            tool.input_schema.model_validate(arguments)
        )

        # 5. 执行工具
        return await tool.implementation.ainvoke(
            validated_arguments.model_dump()
        )