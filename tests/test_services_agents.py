"""Tests for AgentService."""

import pytest
from botocore.exceptions import ClientError

from aws_connect_mcp.services.agents import AgentService


class TestGetAgentStatus:
    def test_aggregate_metrics(self, connect_client, mock_boto_client):
        mock_boto_client.get_current_metric_data.return_value = {
            "MetricResults": [
                {
                    "Dimensions": {},
                    "Collections": [
                        {"Metric": {"Name": "AGENTS_ONLINE", "Unit": "COUNT"}, "Value": 10.0},
                        {"Metric": {"Name": "AGENTS_AVAILABLE", "Unit": "COUNT"}, "Value": 7.0},
                    ],
                }
            ],
        }

        service = AgentService(connect_client)
        result = service.get_status()

        assert result.agents is None
        assert result.aggregate_metrics is not None
        assert len(result.aggregate_metrics) == 1
        assert result.aggregate_metrics[0].metrics[0].value == 10.0

    def test_specific_agent_found(self, connect_client, mock_boto_client):
        mock_boto_client.describe_user.return_value = {
            "User": {
                "Id": "agent-123",
                "Username": "jdoe",
                "IdentityInfo": {"FirstName": "Jane", "LastName": "Doe"},
                "RoutingProfileId": "rp-456",
            }
        }

        service = AgentService(connect_client)
        result = service.get_status(agent_ids=["agent-123"])

        assert result.agents is not None
        assert len(result.agents) == 1
        assert result.agents[0].username == "jdoe"
        assert result.agents[0].first_name == "Jane"

    def test_specific_agent_not_found(self, connect_client, mock_boto_client):
        mock_boto_client.describe_user.side_effect = ClientError(
            {"Error": {"Code": "ResourceNotFoundException", "Message": "User not found"}},
            "DescribeUser",
        )

        service = AgentService(connect_client)
        result = service.get_status(agent_ids=["nonexistent"])

        assert result.agents[0].status == "not_found"
