"""Business logic for agent status retrieval."""

from typing import Any

from botocore.exceptions import ClientError

from aws_connect_mcp.client import ConnectClient
from aws_connect_mcp.errors import ResourceNotFoundError, handle_client_error
from aws_connect_mcp.models.agents import AgentDetail, AgentStatusResponse
from aws_connect_mcp.models.metrics import MetricResult, MetricValue

ALL_CHANNELS = ["VOICE", "CHAT", "TASK"]

AGENT_METRICS = [
    {"Name": "AGENTS_AVAILABLE", "Unit": "COUNT"},
    {"Name": "AGENTS_ON_CONTACT", "Unit": "COUNT"},
    {"Name": "AGENTS_AFTER_CONTACT_WORK", "Unit": "COUNT"},
    {"Name": "AGENTS_ONLINE", "Unit": "COUNT"},
    {"Name": "AGENTS_ERROR", "Unit": "COUNT"},
]


class AgentService:
    """Handles agent status and detail retrieval."""

    def __init__(self, client: ConnectClient) -> None:
        self._client = client

    def get_status(
        self,
        agent_ids: list[str] | None = None,
        max_results: int = 100,
    ) -> AgentStatusResponse:
        if agent_ids:
            return self._get_individual_agents(agent_ids, max_results)
        return self._get_aggregate_metrics()

    def _get_individual_agents(
        self, agent_ids: list[str], max_results: int
    ) -> AgentStatusResponse:
        agents: list[AgentDetail] = []

        for agent_id in agent_ids[:max_results]:
            try:
                user = self._client.boto.describe_user(
                    InstanceId=self._client.instance_id,
                    UserId=agent_id,
                )["User"]
                identity = user.get("IdentityInfo", {})
                agents.append(AgentDetail(
                    id=user["Id"],
                    username=user.get("Username"),
                    first_name=identity.get("FirstName"),
                    last_name=identity.get("LastName"),
                    routing_profile_id=user.get("RoutingProfileId"),
                ))
            except ClientError as e:
                if e.response["Error"]["Code"] == "ResourceNotFoundException":
                    agents.append(AgentDetail(id=agent_id, status="not_found"))
                else:
                    raise handle_client_error(e) from e

        return AgentStatusResponse(agents=agents)

    def _get_aggregate_metrics(self) -> AgentStatusResponse:
        filters: dict[str, Any] = {"Channels": ALL_CHANNELS}

        try:
            response = self._client.boto.get_current_metric_data(
                InstanceId=self._client.instance_id,
                Filters=filters,
                CurrentMetrics=AGENT_METRICS,
            )
        except ClientError as e:
            raise handle_client_error(e) from e

        results: list[MetricResult] = []
        for item in response.get("MetricResults", []):
            metrics = [
                MetricValue(
                    name=m["Metric"]["Name"],
                    value=m["Value"],
                    unit=m["Metric"].get("Unit", "COUNT"),
                )
                for m in item.get("Collections", [])
                if m.get("Value") is not None
            ]
            results.append(MetricResult(metrics=metrics))

        return AgentStatusResponse(aggregate_metrics=results)
