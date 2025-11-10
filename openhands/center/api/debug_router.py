"""API router for debug endpoints."""

from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from openhands.center.models.debug_model import EventType
from openhands.center.services.debug_service import DebugService

debug_router = APIRouter()

# Global service instance
_debug_service: DebugService | None = None


def get_debug_service() -> DebugService:
    """Get or create debug service instance."""
    global _debug_service
    if _debug_service is None:
        _debug_service = DebugService()
    return _debug_service


class LogEventRequest(BaseModel):
    """Request model for logging an event."""

    conversation_id: str
    event_type: EventType
    content_preview: str = ''
    model: str | None = None
    tokens: int | None = None
    latency_ms: float | None = None
    metadata: dict[str, Any] | None = None
    error: str | None = None
    stack_trace: str | None = None


class LogPromptRequest(BaseModel):
    """Request model for logging a prompt."""

    conversation_id: str
    model: str
    system_prompt: str
    user_prompt: str
    assistant_response: str
    tokens: dict[str, int]
    latency_ms: float
    tools_called: list[str] | None = None
    metadata: dict[str, Any] | None = None


@debug_router.get('/events')
async def get_events(
    conversation_id: str | None = Query(None, description='Filter by conversation ID'),
    event_type: EventType | None = Query(None, description='Filter by event type'),
    limit: int = Query(100, description='Maximum number of events'),
) -> list[dict[str, Any]]:
    """Get debug events."""
    service = get_debug_service()
    events = service.get_events(conversation_id, event_type, limit)
    return [e.model_dump() for e in events]


@debug_router.post('/events')
async def log_event(request: LogEventRequest) -> dict[str, Any]:
    """Log a debug event."""
    service = get_debug_service()
    event = service.log_event(
        conversation_id=request.conversation_id,
        event_type=request.event_type,
        content_preview=request.content_preview,
        model=request.model,
        tokens=request.tokens,
        latency_ms=request.latency_ms,
        metadata=request.metadata,
        error=request.error,
        stack_trace=request.stack_trace,
    )
    return event.model_dump()


@debug_router.get('/traces')
async def get_traces(
    conversation_id: str | None = Query(None, description='Filter by conversation ID'),
) -> list[dict[str, Any]]:
    """Get execution traces."""
    service = get_debug_service()
    traces = service.get_traces(conversation_id)
    return [t.model_dump() for t in traces]


@debug_router.post('/traces/start')
async def start_trace(conversation_id: str) -> dict[str, Any]:
    """Start an execution trace."""
    service = get_debug_service()
    trace = service.start_trace(conversation_id)
    return trace.model_dump()


@debug_router.post('/traces/end')
async def end_trace(
    conversation_id: str,
    success: bool = True,
    error_summary: str | None = None,
) -> dict[str, Any]:
    """End an execution trace."""
    service = get_debug_service()
    trace = service.end_trace(conversation_id, success, error_summary)
    if trace:
        return trace.model_dump()
    raise HTTPException(status_code=404, detail='No active trace found')


@debug_router.get('/prompts')
async def get_prompt_logs(
    conversation_id: str | None = Query(None, description='Filter by conversation ID'),
    limit: int = Query(50, description='Maximum number of logs'),
) -> list[dict[str, Any]]:
    """Get prompt logs."""
    service = get_debug_service()
    logs = service.get_prompt_logs(conversation_id, limit)
    return [log.model_dump() for log in logs]


@debug_router.post('/prompts')
async def log_prompt(request: LogPromptRequest) -> dict[str, Any]:
    """Log a prompt/response pair."""
    service = get_debug_service()
    log = service.log_prompt(
        conversation_id=request.conversation_id,
        model=request.model,
        system_prompt=request.system_prompt,
        user_prompt=request.user_prompt,
        assistant_response=request.assistant_response,
        tokens=request.tokens,
        latency_ms=request.latency_ms,
        tools_called=request.tools_called,
        metadata=request.metadata,
    )
    return log.model_dump()


@debug_router.get('/analyze/errors')
async def analyze_errors(
    conversation_id: str | None = Query(None, description='Filter by conversation ID'),
) -> dict[str, Any]:
    """Analyze errors in events."""
    service = get_debug_service()
    return service.analyze_errors(conversation_id)


@debug_router.get('/analyze/performance')
async def analyze_performance(
    conversation_id: str | None = Query(None, description='Filter by conversation ID'),
) -> dict[str, Any]:
    """Analyze performance from events."""
    service = get_debug_service()
    return service.analyze_performance(conversation_id)


@debug_router.post('/cleanup')
async def cleanup_old_data() -> dict[str, Any]:
    """Clean up old debug data."""
    service = get_debug_service()
    deleted_count = service.cleanup_old_data()
    return {'status': 'cleanup_completed', 'deleted_count': deleted_count}
