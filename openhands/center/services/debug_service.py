"""Service for debugging and analysis."""

import uuid
from datetime import datetime
from typing import Any

from openhands.center.config import center_config
from openhands.center.models.debug_model import (
    DebugEvent,
    EventType,
    ExecutionTrace,
    PromptLog,
)
from openhands.center.storage.debug_store import DebugStore


class DebugService:
    """Service for debugging and event analysis."""

    def __init__(self, store: DebugStore | None = None):
        """Initialize debug service."""
        self.store = store or DebugStore()
        self._active_traces: dict[str, ExecutionTrace] = {}

    def log_event(
        self,
        conversation_id: str,
        event_type: EventType,
        content_preview: str = '',
        model: str | None = None,
        tokens: int | None = None,
        latency_ms: float | None = None,
        metadata: dict[str, Any] | None = None,
        error: str | None = None,
        stack_trace: str | None = None,
    ) -> DebugEvent:
        """Log a debug event."""
        event = DebugEvent(
            id=str(uuid.uuid4()),
            conversation_id=conversation_id,
            event_type=event_type,
            model=model,
            tokens=tokens,
            latency_ms=latency_ms,
            content_preview=content_preview[:500],  # Limit preview
            metadata=metadata or {},
            error=error,
            stack_trace=stack_trace,
        )

        self.store.save_event(event)

        # Add to active trace if exists
        if conversation_id in self._active_traces:
            trace = self._active_traces[conversation_id]
            trace.events.append(event.id)
            trace.total_events += 1
            if event_type == EventType.ACTION:
                trace.actions_taken += 1
            if event_type == EventType.ERROR:
                trace.success = False

        return event

    def log_prompt(
        self,
        conversation_id: str,
        model: str,
        system_prompt: str,
        user_prompt: str,
        assistant_response: str,
        tokens: dict[str, int],
        latency_ms: float,
        tools_called: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> PromptLog:
        """Log a prompt/response pair."""
        log = PromptLog(
            id=str(uuid.uuid4()),
            conversation_id=conversation_id,
            model=model,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            assistant_response=assistant_response,
            tokens=tokens,
            latency_ms=latency_ms,
            tools_called=tools_called or [],
            metadata=metadata or {},
        )

        self.store.save_prompt_log(log)
        return log

    def start_trace(self, conversation_id: str) -> ExecutionTrace:
        """Start an execution trace."""
        trace = ExecutionTrace(
            id=str(uuid.uuid4()),
            conversation_id=conversation_id,
            start_time=datetime.utcnow(),
        )

        self._active_traces[conversation_id] = trace
        return trace

    def end_trace(
        self, conversation_id: str, success: bool = True, error_summary: str | None = None
    ) -> ExecutionTrace | None:
        """End an execution trace."""
        if conversation_id not in self._active_traces:
            return None

        trace = self._active_traces[conversation_id]
        trace.end_time = datetime.utcnow()
        trace.success = success
        trace.error_summary = error_summary

        # Calculate performance profile
        duration_ms = (
            (trace.end_time - trace.start_time).total_seconds() * 1000
            if trace.end_time
            else 0
        )
        trace.performance_profile = {
            'duration_ms': duration_ms,
            'events_per_second': (
                trace.total_events / (duration_ms / 1000) if duration_ms > 0 else 0
            ),
            'actions_per_second': (
                trace.actions_taken / (duration_ms / 1000) if duration_ms > 0 else 0
            ),
        }

        self.store.save_trace(trace)
        del self._active_traces[conversation_id]

        return trace

    def get_events(
        self,
        conversation_id: str | None = None,
        event_type: EventType | None = None,
        limit: int = 100,
    ) -> list[DebugEvent]:
        """Get debug events."""
        events = self.store.list_events(conversation_id, limit)

        if event_type:
            events = [e for e in events if e.event_type == event_type]

        return events

    def get_traces(self, conversation_id: str | None = None) -> list[ExecutionTrace]:
        """Get execution traces."""
        return self.store.list_traces(conversation_id)

    def get_prompt_logs(
        self, conversation_id: str | None = None, limit: int = 50
    ) -> list[PromptLog]:
        """Get prompt logs."""
        return self.store.list_prompt_logs(conversation_id, limit)

    def analyze_errors(self, conversation_id: str | None = None) -> dict[str, Any]:
        """Analyze errors in events."""
        events = self.get_events(conversation_id, EventType.ERROR)

        if not events:
            return {'error_count': 0, 'error_types': {}, 'recent_errors': []}

        error_types: dict[str, int] = {}
        for event in events:
            if event.error:
                error_msg = event.error.split(':')[0]  # Get error type
                error_types[error_msg] = error_types.get(error_msg, 0) + 1

        return {
            'error_count': len(events),
            'error_types': error_types,
            'recent_errors': [
                {
                    'timestamp': e.timestamp.isoformat(),
                    'error': e.error,
                    'event_id': e.id,
                }
                for e in events[:10]
            ],
        }

    def analyze_performance(
        self, conversation_id: str | None = None
    ) -> dict[str, Any]:
        """Analyze performance from events."""
        events = self.get_events(conversation_id)

        if not events:
            return {'total_events': 0}

        latencies = [e.latency_ms for e in events if e.latency_ms is not None]
        tokens = [e.tokens for e in events if e.tokens is not None]

        avg_latency = sum(latencies) / len(latencies) if latencies else 0
        total_tokens = sum(tokens) if tokens else 0

        return {
            'total_events': len(events),
            'avg_latency_ms': avg_latency,
            'total_tokens': total_tokens,
            'events_by_type': {
                EventType.PROMPT: len(
                    [e for e in events if e.event_type == EventType.PROMPT]
                ),
                EventType.RESPONSE: len(
                    [e for e in events if e.event_type == EventType.RESPONSE]
                ),
                EventType.ACTION: len(
                    [e for e in events if e.event_type == EventType.ACTION]
                ),
                EventType.ERROR: len(
                    [e for e in events if e.event_type == EventType.ERROR]
                ),
            },
        }

    def cleanup_old_data(self) -> int:
        """Clean up old debug data."""
        return self.store.cleanup_old_data(center_config.debug_retention_days)
