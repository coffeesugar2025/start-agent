import asyncio

from mcp import ClientSession, StdioServerParameters

from mcp.client.stdio import stdio_client


async def main():

    server_params = StdioServerParameters(
        command="python",

        args=[
            "08_monitoring_mcp_server.py"
        ]
    )

    async with stdio_client(
        server_params
    ) as (read_stream, write_stream):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            tools = await session.list_tools()

            print("Available Tools:")

            for tool in tools.tools:

                print(tool.name)

            result = await session.call_tool(
                "query_cpu",
                {
                    "service_name": "order-service"
                }
            )

            print("Tool Result:")

            print(result)


if __name__ == "__main__":

    asyncio.run(main())