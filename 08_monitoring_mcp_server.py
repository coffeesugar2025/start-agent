from mcp.server.fastmcp import FastMCP


mcp = FastMCP("Monitoring Server")


@mcp.tool()
def query_cpu(service_name: str) -> dict:

    """Query CPU usage of a service."""

    return {
        "service": service_name,
        "cpu_usage": 85
    }


@mcp.tool()
def query_memory(service_name: str) -> dict:

    """Query memory usage of a service."""

    return {
        "service": service_name,
        "memory_usage": 78
    }


@mcp.tool()
def query_service_health(
    service_name: str
) -> dict:

    """Query service health status."""

    return {
        "service": service_name,
        "status": "degraded"
    }


if __name__ == "__main__":

    mcp.run(transport="stdio")