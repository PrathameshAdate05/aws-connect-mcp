"""Tests for MetricsService."""

import pytest

from aws_connect_mcp.errors import ConnectError
from aws_connect_mcp.services.metrics import MetricsService


class TestGetQueueMetrics:
    def test_returns_parsed_response(self, connect_client, mock_boto_client):
        mock_boto_client.get_current_metric_data.return_value = {
            "MetricResults": [
                {
                    "Dimensions": {"Queue": {"Id": "queue-1", "Arn": "arn:queue-1"}},
                    "Collections": [
                        {"Metric": {"Name": "CONTACTS_IN_QUEUE", "Unit": "COUNT"}, "Value": 5.0},
                        {"Metric": {"Name": "AGENTS_AVAILABLE", "Unit": "COUNT"}, "Value": 3.0},
                    ],
                }
            ],
            "DataSnapshotTime": None,
        }

        service = MetricsService(connect_client)
        result = service.get_queue_metrics()

        assert len(result.results) == 1
        assert result.results[0].metrics[0].name == "CONTACTS_IN_QUEUE"
        assert result.results[0].metrics[0].value == 5.0

    def test_passes_queue_filter(self, connect_client, mock_boto_client):
        mock_boto_client.get_current_metric_data.return_value = {
            "MetricResults": [],
            "DataSnapshotTime": None,
        }

        service = MetricsService(connect_client)
        service.get_queue_metrics(queue_ids=["q1", "q2"], channels=["VOICE"])

        call_kwargs = mock_boto_client.get_current_metric_data.call_args[1]
        assert call_kwargs["Filters"]["Queues"] == ["q1", "q2"]
        assert call_kwargs["Filters"]["Channels"] == ["VOICE"]


class TestGetHistoricalMetrics:
    def test_returns_parsed_response(self, connect_client, mock_boto_client):
        mock_boto_client.get_metric_data.return_value = {
            "MetricResults": [
                {
                    "Dimensions": {"Queue": {"Id": "queue-1", "Arn": "arn:queue-1"}},
                    "Collections": [
                        {"Metric": {"Name": "CONTACTS_HANDLED", "Unit": "COUNT"}, "Value": 42.0},
                    ],
                }
            ],
            "NextToken": None,
        }

        service = MetricsService(connect_client)
        result = service.get_historical_metrics(
            start_time="2024-01-01T00:00:00+00:00",
            end_time="2024-01-02T00:00:00+00:00",
        )

        assert len(result.results) == 1
        assert result.results[0].metrics[0].name == "CONTACTS_HANDLED"
        assert result.results[0].metrics[0].value == 42.0

    def test_custom_metrics_and_grouping(self, connect_client, mock_boto_client):
        mock_boto_client.get_metric_data.return_value = {
            "MetricResults": [],
            "NextToken": None,
        }

        service = MetricsService(connect_client)
        service.get_historical_metrics(
            start_time="2024-01-01T00:00:00+00:00",
            end_time="2024-01-02T00:00:00+00:00",
            metric_names=["HANDLE_TIME"],
            grouping="CHANNEL",
        )

        call_kwargs = mock_boto_client.get_metric_data.call_args[1]
        assert call_kwargs["Groupings"] == ["CHANNEL"]
        assert call_kwargs["HistoricalMetrics"][0]["Name"] == "HANDLE_TIME"
        assert call_kwargs["HistoricalMetrics"][0]["Unit"] == "SECONDS"
