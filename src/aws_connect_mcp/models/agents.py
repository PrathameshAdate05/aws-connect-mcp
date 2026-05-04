"""Response models for agent-related tools."""

from pydantic import BaseModel

from aws_connect_mcp.models.metrics import MetricResult


class AgentDetail(BaseModel):
    """Detail for a single agent."""

    id: str
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    routing_profile_id: str | None = None
    status: str | None = None


class AgentStatusResponse(BaseModel):
    """Response from get_agent_status."""

    agents: list[AgentDetail] | None = None
    aggregate_metrics: list[MetricResult] | None = None
