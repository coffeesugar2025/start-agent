from langchain_core.tools import tool


def create_tool_adapter(
    *,
    tool_definition,
    runtime_context,
    tool_gateway,
):

    @tool(
        tool_definition.name,
        description=tool_definition.description,
        args_schema=tool_definition.input_schema,
    )
    async def invoke_tool(**arguments):

        return await tool_gateway.invoke(
            tool_name=tool_definition.name,
            arguments=arguments,
            runtime_context=runtime_context,
        )

    return invoke_tool