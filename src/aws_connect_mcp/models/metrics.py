"""Response models for metrics tools."""

from pydantic import BaseModel


class MetricValue(BaseModel):
    name: str
    value: float
    unit: str


class MetricResult(BaseModel):
    """A single metric data point tied to a dimension (queue, channel, etc.)."""

    dimension_type: str | None = None
    dimension_id: str | None = None
    dimension_name: str | None = None
    metrics: list[MetricValue] = []


class QueueMetricsResponse(BaseModel):
    """Response from get_queue_metrics."""

    results: list[MetricResult]
    snapshot_time: str | None = None


class HistoricalMetricsResponse(BaseModel):
    """Response from get_historical_metrics."""

    results: list[MetricResult]
    next_token: str | None = None
