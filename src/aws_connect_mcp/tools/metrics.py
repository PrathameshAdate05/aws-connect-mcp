"""MCP tool definitions for metrics."""

from typing import Any

from fastmcp import Context

from aws_connect_mcp.errors import ConnectError
from aws_connect_mcp.services.metrics import MetricsService


def register_metric_tools(mcp):
    @mcp.tool()
    def get_queue_metrics(
        ctx: Context,
        queue_ids: list[str] | None = None,
        channels: list[str] | None = None,
    ) -> dict[str, Any]:
        """Get real-time metrics for Connect queues — queue depth, agents available,
        contacts in queue, oldest contact age.

        Args:
            queue_ids: Optional list of queue IDs to filter. Returns all queues if omitted.
            channels: Optional channel filter (VOICE, CHAT, TASK). Defaults to all.
        """
        service = MetricsService(ctx.lifespan_context["connect_client"])
        try:
            result = service.get_queue_metrics(queue_ids=queue_ids, channels=channels)
            return result.model_dump()
        except ConnectError as e:
            return {"error": e.message, "code": e.code}

    @mcp.tool()
    def get_historical_metrics(
        ctx: Context,
        start_time: str,
        end_time: str,
        queue_ids: list[str] | None = None,
        channels: list[str] | None = None,
        metrics: list[str] | None = None,
        grouping: str = "QUEUE",
    ) -> dict[str, Any]:
        """Get historical metrics — service level, handle time, contacts handled, abandon rate.

        Args:
            start_time: Start of time range (ISO 8601, e.g. 2024-01-01T00:00:00Z).
            end_time: End of time range (ISO 8601).
            queue_ids: Optional queue IDs to filter.
            channels: Optional channels (VOICE, CHAT, TASK).
            metrics: Metric names to retrieve. Defaults to common set.
                Available: CONTACTS_QUEUED, CONTACTS_HANDLED, CONTACTS_ABANDONED,
                HANDLE_TIME, AFTER_CONTACT_WORK_TIME, QUEUE_ANSWER_TIME,
                HOLD_TIME, INTERACTION_TIME, ABANDON_TIME, SERVICE_LEVEL.
            grouping: Group by QUEUE or CHANNEL.
        """
        service = MetricsService(ctx.lifespan_context["connect_client"])
        try:
            result = service.get_historical_metrics(
                start_time=start_time,
                end_time=end_time,
                queue_ids=queue_ids,
                channels=channels,
                metric_names=metrics,
                grouping=grouping,
            )
            return result.model_dump()
        except ConnectError as e:
            return {"error": e.message, "code": e.code}
