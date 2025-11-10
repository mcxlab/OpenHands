"""API router for metrics endpoints."""

from datetime import datetime
from typing import Any

from fastapi import APIRouter, HTTPException, Query

from openhands.center.services.metrics_service import MetricsService

metrics_router = APIRouter()

# Global service instance
_metrics_service: MetricsService | None = None


def get_metrics_service() -> MetricsService:
    """Get or create metrics service instance."""
    global _metrics_service
    if _metrics_service is None:
        _metrics_service = MetricsService()
    return _metrics_service


@metrics_router.get('')
async def get_metrics(
    conversation_id: str | None = Query(None, description='Filter by conversation ID'),
    time_range: str
    | None = Query(None, description='Time range (e.g., 24h, 7d, 30d)'),
    start_time: datetime | None = Query(None, description='Start time for metrics'),
    end_time: datetime | None = Query(None, description='End time for metrics'),
) -> dict[str, Any]:
    """Get aggregated metrics.

    Returns metrics for a specific conversation or time period.
    """
    service = get_metrics_service()
    return service.get_metrics(conversation_id, time_range, start_time, end_time)


@metrics_router.get('/snapshot')
async def get_snapshot(
    conversation_id: str | None = Query(None, description='Conversation ID'),
    start_time: datetime | None = Query(None, description='Start time'),
    end_time: datetime | None = Query(None, description='End time'),
) -> dict[str, Any]:
    """Create and return a metrics snapshot."""
    service = get_metrics_service()
    snapshot = service.create_snapshot(conversation_id, start_time, end_time)
    return snapshot.model_dump()


@metrics_router.get('/export')
async def export_metrics(
    format: str = Query('json', description='Export format (json, csv)'),
    conversation_id: str | None = Query(None, description='Conversation ID'),
) -> Any:
    """Export metrics in specified format."""
    service = get_metrics_service()
    return service.export_metrics(format, conversation_id)


@metrics_router.post('/record/llm')
async def record_llm_call(
    conversation_id: str,
    model: str,
    input_tokens: int,
    output_tokens: int,
    latency_ms: float,
    cost_usd: float = 0.0,
    success: bool = True,
) -> dict[str, str]:
    """Record an LLM API call."""
    service = get_metrics_service()
    service.record_llm_call(
        conversation_id, model, input_tokens, output_tokens, latency_ms, cost_usd, success
    )
    return {'status': 'recorded'}


@metrics_router.post('/record/action')
async def record_action(
    conversation_id: str,
    action_type: str,
    tool_name: str | None = None,
) -> dict[str, str]:
    """Record an agent action."""
    service = get_metrics_service()
    service.record_action(conversation_id, action_type, tool_name)
    return {'status': 'recorded'}


@metrics_router.post('/reset')
async def reset_metrics(
    conversation_id: str | None = Query(None, description='Conversation ID to reset'),
) -> dict[str, str]:
    """Reset metrics for a conversation or all conversations."""
    service = get_metrics_service()
    service.reset_metrics(conversation_id)
    return {'status': 'reset', 'conversation_id': conversation_id or 'all'}


@metrics_router.post('/cleanup')
async def cleanup_old_metrics() -> dict[str, Any]:
    """Clean up old metrics based on retention policy."""
    service = get_metrics_service()
    deleted_count = service.cleanup_old_metrics()
    return {'status': 'cleanup_completed', 'deleted_count': deleted_count}
