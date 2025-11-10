"""Storage for metrics data."""

from datetime import datetime, timedelta
from typing import Any

from openhands.center.models.metric_model import MetricSnapshot
from openhands.center.storage.center_store import LocalFileStore


class MetricsStore:
    """Store for metrics data."""

    def __init__(self, store: LocalFileStore | None = None):
        """Initialize metrics store."""
        from openhands.center.storage.center_store import CenterStore

        if store is None:
            center_store = CenterStore()
            store = center_store.get_metrics_store()
        self.store = store

    def save_snapshot(self, snapshot: MetricSnapshot) -> bool:
        """Save a metrics snapshot."""
        key = self._get_snapshot_key(
            snapshot.conversation_id, snapshot.start_time, snapshot.end_time
        )
        return self.store.save(key, snapshot.model_dump())

    def load_snapshot(
        self, conversation_id: str | None, start_time: datetime, end_time: datetime
    ) -> MetricSnapshot | None:
        """Load a metrics snapshot."""
        key = self._get_snapshot_key(conversation_id, start_time, end_time)
        data = self.store.load(key)
        if data:
            return MetricSnapshot(**data)
        return None

    def list_snapshots(
        self, conversation_id: str | None = None, start_time: datetime | None = None
    ) -> list[MetricSnapshot]:
        """List all snapshots, optionally filtered."""
        prefix = f'snapshot_{conversation_id}_' if conversation_id else 'snapshot_'
        keys = self.store.list_keys(prefix)

        snapshots = []
        for key in keys:
            data = self.store.load(key)
            if data:
                snapshot = MetricSnapshot(**data)
                if start_time is None or snapshot.start_time >= start_time:
                    snapshots.append(snapshot)

        return sorted(snapshots, key=lambda x: x.start_time, reverse=True)

    def aggregate_metrics(
        self,
        conversation_id: str | None = None,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
    ) -> dict[str, Any]:
        """Aggregate metrics over a time period."""
        snapshots = self.list_snapshots(conversation_id, start_time)

        if not snapshots:
            return {
                'total_tokens': 0,
                'total_cost_usd': 0.0,
                'total_requests': 0,
                'avg_latency_ms': 0.0,
                'error_count': 0,
            }

        # Filter by end_time if provided
        if end_time:
            snapshots = [s for s in snapshots if s.end_time <= end_time]

        total_tokens = sum(s.tokens.total_tokens for s in snapshots)
        total_cost = sum(s.tokens.cost_usd for s in snapshots)
        total_requests = sum(s.performance.total_requests for s in snapshots)
        total_errors = sum(s.performance.error_count for s in snapshots)

        # Calculate average latency weighted by requests
        weighted_latency = sum(
            s.performance.avg_latency_ms * s.performance.total_requests
            for s in snapshots
        )
        avg_latency = (
            weighted_latency / total_requests if total_requests > 0 else 0.0
        )

        return {
            'total_tokens': total_tokens,
            'total_cost_usd': total_cost,
            'total_requests': total_requests,
            'avg_latency_ms': avg_latency,
            'error_count': total_errors,
            'success_rate': (
                (total_requests - total_errors) / total_requests
                if total_requests > 0
                else 0.0
            ),
            'snapshots_count': len(snapshots),
        }

    def cleanup_old_metrics(self, days: int) -> int:
        """Clean up metrics older than specified days."""
        return self.store.cleanup_old_files(days)

    @staticmethod
    def _get_snapshot_key(
        conversation_id: str | None, start_time: datetime, end_time: datetime
    ) -> str:
        """Generate key for snapshot."""
        conv_id = conversation_id or 'global'
        start_str = start_time.isoformat().replace(':', '-')
        end_str = end_time.isoformat().replace(':', '-')
        return f'snapshot_{conv_id}_{start_str}_{end_str}'
