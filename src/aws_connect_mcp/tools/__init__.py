"""MCP tool definitions — thin wrappers that delegate to services."""

from aws_connect_mcp.tools.agents import register_agent_tools
from aws_connect_mcp.tools.contacts import register_contact_tools
from aws_connect_mcp.tools.flows import register_flow_tools
from aws_connect_mcp.tools.metrics import register_metric_tools


def register_all_tools(mcp):
    """Register all tool groups with the MCP server."""
    register_metric_tools(mcp)
    register_contact_tools(mcp)
    register_flow_tools(mcp)
    register_agent_tools(mcp)
