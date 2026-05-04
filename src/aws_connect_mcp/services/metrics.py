"""Business logic for queue and historical metrics."""

from datetime import datetime, timezone
from typing import Any

from botocore.exceptions import ClientError

from aws_connect_mcp.client import ConnectClient
from aws_connect_mcp.errors import handle_client_error
from aws_connect_mcp.models.metrics import (
    HistoricalMetricsResponse,
    MetricResult,
    MetricValue,
    QueueMetricsResponse,
)

ALL_CHANNELS = ["VOICE", "CHAT", "TASK"]

REALTIME_METRICS = [
    {"Name": "AGENTS_AVAILABLE", "Unit": "COUNT"},
    {"Name": "AGENTS_ONLINE", "Unit": "COUNT"},
    {"Name": "CONTACTS_IN_QUEUE", "Unit": "COUNT"},
    {"Name": "OLDEST_CONTACT_AGE", "Unit": "SECONDS"},
    {"Name": "CONTACTS_SCHEDULED", "Unit": "COUNT"},
]

DURATION_METRICS = frozenset({
    "HANDLE_TIME",
    "AFTER_CONTACT_WORK_TIME",
    "QUEUE_ANSWER_TIME",
    "HOLD_TIME",
    "INTERACTION_TIME",
    "ABANDON_TIME",
})

DEFAULT_HISTORICAL_METRICS = [
    "CONTACTS_QUEUED",
    "CONTACTS_HANDLED",
    "CONTACTS_ABANDONED",
    "HANDLE_TIME",
    "AFTER_CONTACT_WORK_TIME",
    "QUEUE_ANSWER_TIME",
    "SERVICE_LEVEL",
]


class MetricsService:
    """Handles real-time and historical metric retrieval."""

    def __init__(self, client: ConnectClient) -> None:
        self._client = client

    def get_queue_metrics(
        self,
        queue_ids: list[str] | None = None,
        channels: list[str] | None = None,
    ) -> QueueMetricsResponse:
        filters: dict[str, Any] = {"Channels": channels or ALL_CHANNELS}
        if queue_ids:
            filters["Queues"] = queue_ids

        try:
            response = self._client.boto.get_current_metric_data(
                InstanceId=self._client.instance_id,
                Filters=filters,
                CurrentMetrics=REALTIME_METRICS,
            )
        except ClientError as e:
            raise handle_client_error(e) from e

        results = _parse_metric_results(response.get("MetricResults", []))
        snapshot = response.get("DataSnapshotTime")

        return QueueMetricsResponse(
            results=results,
            snapshot_time=snapshot.isoformat() if snapshot else None,
        )

    def get_historical_metrics(
        self,
        start_time: str,
        end_time: str,
        queue_ids: list[str] | None = None,
        channels: list[str] | None = None,
        metric_names: list[str] | None = None,
        grouping: str = "QUEUE",
    ) -> HistoricalMetricsResponse:
        filters: dict[str, Any] = {"Channels": channels or ALL_CHANNELS}
        if queue_ids:
            filters["Queues"] = queue_ids

        names = metric_names or DEFAULT_HISTORICAL_METRICS
        historical_metrics = [_build_historical_metric(name) for name in names]

        try:
            response = self._client.boto.get_metric_data(
                InstanceId=self._client.instance_id,
                StartTime=datetime.fromisoformat(start_time),
                EndTime=datetime.fromisoformat(end_time),
                Filters=filters,
                Groupings=[grouping],
                HistoricalMetrics=historical_metrics,
            )
        except ClientError as e:
            raise handle_client_error(e) from e

        results = _parse_metric_results(response.get("MetricResults", []))
        return HistoricalMetricsResponse(
            results=results,
            next_token=response.get("NextToken"),
        )


def _parse_metric_results(raw_results: list[dict]) -> list[MetricResult]:
    """Transform raw boto3 metric results into domain models."""
    results: list[MetricResult] = []
    for item in raw_results:
        dimensions = item.get("Dimensions", {})
        metrics = [
            MetricValue(
                name=m["Metric"]["Name"],
                value=m["Value"],
                unit=m["Metric"].get("Unit", "COUNT"),
            )
            for m in item.get("Collections", [])
            if m.get("Value") is not None
        ]
        results.append(MetricResult(
            dimension_type=dimensions.get("Channel") or dimensions.get("Queue", {}).get("Id"),
            dimension_id=dimensions.get("Queue", {}).get("Id"),
            dimension_name=dimensions.get("Queue", {}).get("Arn"),
            metrics=metrics,
        ))
    return results


def _build_historical_metric(name: str) -> dict[str, Any]:
    """Build a historical metric definition for the boto3 API."""
    metric: dict[str, Any] = {"Name": name}
    if name == "SERVICE_LEVEL":
        metric["Threshold"] = {"Comparison": "LT", "ThresholdValue": 60.0}
        metric["Unit"] = "PERCENT"
    elif name in DURATION_METRICS:
        metric["Unit"] = "SECONDS"
    else:
        metric["Unit"] = "COUNT"
    return metric
