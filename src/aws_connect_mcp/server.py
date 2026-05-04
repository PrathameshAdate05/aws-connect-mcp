"""AWS Connect MCP Server — application entrypoint."""

from contextlib import asynccontextmanager

from fastmcp import FastMCP

from aws_connect_mcp.client import ConnectClient
from aws_connect_mcp.config import get_settings
from aws_connect_mcp.tools import register_all_tools


@asynccontextmanager
async def lifespan(server: FastMCP):
    """Manage server lifecycle — create shared ConnectClient at startup."""
    client = ConnectClient(get_settings())
    yield {"connect_client": client}


mcp = FastMCP(
    "AWS Connect MCP Server",
    instructions="Access Amazon Connect queues, agents, contact flows, metrics, and transcripts",
    lifespan=lifespan,
)

register_all_tools(mcp)


def main():
    """Run the MCP server with streamable HTTP transport."""
    settings = get_settings()
    mcp.run(
        transport="streamable-http",
        host=settings.mcp_host,
        port=settings.mcp_port,
    )


if __name__ == "__main__":
    main()
