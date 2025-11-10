"""Data models for metrics tracking."""

from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class TokenMetrics(BaseModel):
    """Token usage metrics."""

    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    cost_usd: float = 0.0
    model: str = ''
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class PerformanceMetrics(BaseModel):
    """Performance metrics."""

    success_rate: float = 0.0
    avg_latency_ms: float = 0.0
    error_count: int = 0
    total_requests: int = 0
    p50_latency_ms: float = 0.0
    p95_latency_ms: float = 0.0
    p99_latency_ms: float = 0.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AgentBehaviorMetrics(BaseModel):
    """Agent behavior metrics."""

    avg_actions_per_task: float = 0.0
    most_common_action: str = ''
    action_distribution: dict[str, int] = Field(default_factory=dict)
    avg_tool_calls: float = 0.0
    tool_distribution: dict[str, int] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class MetricSnapshot(BaseModel):
    """Complete metrics snapshot for a conversation or time period."""

    conversation_id: str | None = None
    start_time: datetime
    end_time: datetime
    tokens: TokenMetrics
    performance: PerformanceMetrics
    agent_behavior: AgentBehaviorMetrics
    custom_metrics: dict[str, Any] = Field(default_factory=dict)


class MetricsQueryParams(BaseModel):
    """Query parameters for metrics retrieval."""

    conversation_id: str | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    time_range: str | None = None  # e.g., "24h", "7d", "30d"
    metric_types: list[str] | None = None
    aggregation: str = 'sum'  # sum, avg, min, max
