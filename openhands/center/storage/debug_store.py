"""Storage for debug data."""

from datetime import datetime

from openhands.center.models.debug_model import DebugEvent, ExecutionTrace, PromptLog
from openhands.center.storage.center_store import LocalFileStore


class DebugStore:
    """Store for debug data."""

    def __init__(self, store: LocalFileStore | None = None):
        """Initialize debug store."""
        from openhands.center.storage.center_store import CenterStore

        if store is None:
            center_store = CenterStore()
            store = center_store.get_debug_store()
        self.store = store

    def save_event(self, event: DebugEvent) -> bool:
        """Save a debug event."""
        key = f'event_{event.id}'
        return self.store.save(key, event.model_dump())

    def load_event(self, event_id: str) -> DebugEvent | None:
        """Load a debug event."""
        key = f'event_{event_id}'
        data = self.store.load(key)
        if data:
            return DebugEvent(**data)
        return None

    def list_events(
        self, conversation_id: str | None = None, limit: int = 100
    ) -> list[DebugEvent]:
        """List debug events."""
        keys = self.store.list_keys('event_')
        events = []

        for key in keys:
            data = self.store.load(key)
            if data:
                event = DebugEvent(**data)
                if conversation_id is None or event.conversation_id == conversation_id:
                    events.append(event)

        # Sort by timestamp descending
        events.sort(key=lambda x: x.timestamp, reverse=True)
        return events[:limit]

    def save_trace(self, trace: ExecutionTrace) -> bool:
        """Save an execution trace."""
        key = f'trace_{trace.id}'
        return self.store.save(key, trace.model_dump())

    def load_trace(self, trace_id: str) -> ExecutionTrace | None:
        """Load an execution trace."""
        key = f'trace_{trace_id}'
        data = self.store.load(key)
        if data:
            return ExecutionTrace(**data)
        return None

    def list_traces(self, conversation_id: str | None = None) -> list[ExecutionTrace]:
        """List execution traces."""
        keys = self.store.list_keys('trace_')
        traces = []

        for key in keys:
            data = self.store.load(key)
            if data:
                trace = ExecutionTrace(**data)
                if conversation_id is None or trace.conversation_id == conversation_id:
                    traces.append(trace)

        # Sort by start time descending
        traces.sort(key=lambda x: x.start_time, reverse=True)
        return traces

    def save_prompt_log(self, log: PromptLog) -> bool:
        """Save a prompt log."""
        key = f'prompt_{log.id}'
        return self.store.save(key, log.model_dump())

    def load_prompt_log(self, log_id: str) -> PromptLog | None:
        """Load a prompt log."""
        key = f'prompt_{log_id}'
        data = self.store.load(key)
        if data:
            return PromptLog(**data)
        return None

    def list_prompt_logs(
        self, conversation_id: str | None = None, limit: int = 50
    ) -> list[PromptLog]:
        """List prompt logs."""
        keys = self.store.list_keys('prompt_')
        logs = []

        for key in keys:
            data = self.store.load(key)
            if data:
                log = PromptLog(**data)
                if conversation_id is None or log.conversation_id == conversation_id:
                    logs.append(log)

        # Sort by timestamp descending
        logs.sort(key=lambda x: x.timestamp, reverse=True)
        return logs[:limit]

    def cleanup_old_data(self, days: int) -> int:
        """Clean up debug data older than specified days."""
        return self.store.cleanup_old_files(days)
