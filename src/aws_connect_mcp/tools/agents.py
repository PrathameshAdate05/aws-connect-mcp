"""MCP tool definitions for agent status."""

from typing import Any

from fastmcp import Context

from aws_connect_mcp.errors import ConnectError
from aws_connect_mcp.services.agents import AgentService


def register_agent_tools(mcp):
    @mcp.tool()
    def get_agent_status(
        ctx: Context,
        agent_ids: list[str] | None = None,
        max_results: int = 100,
    ) -> dict[str, Any]:
        """Get current status of agents — available, offline, on contact, after-contact-work.

        Args:
            agent_ids: Optional list of agent (user) IDs. Returns aggregate metrics if omitted.
            max_results: Maximum number of agents to return.
        """
        service = AgentService(ctx.lifespan_context["connect_client"])
        try:
            result = service.get_status(agent_ids=agent_ids, max_results=max_results)
            return result.model_dump()
        except ConnectError as e:
            return {"error": e.message, "code": e.code}
