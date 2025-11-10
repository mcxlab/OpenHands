"""Service for collecting and analyzing metrics."""

import uuid
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Any

from openhands.center.config import center_config
from openhands.center.models.metric_model import (
    AgentBehaviorMetrics,
    MetricSnapshot,
    PerformanceMetrics,
    TokenMetrics,
)
from openhands.center.storage.metrics_store import MetricsStore


class MetricsService:
    """Service for metrics collection and analysis."""

    def __init__(self, store: MetricsStore | None = None):
        """Initialize metrics service."""
        self.store = store or MetricsStore()
        self._current_metrics: dict[str, dict[str, Any]] = defaultdict(
            lambda: {
                'tokens': {'input': 0, 'output': 0, 'total': 0, 'cost': 0.0},
                'performance': {
                    'requests': 0,
                    'errors': 0,
                    'latencies': [],
                },
                'behavior': {
                    'actions': [],
                    'tools': [],
                },
                'start_time': datetime.utcnow(),
            }
        )

    def record_llm_call(
        self,
        conversation_id: str,
        model: str,
        input_tokens: int,
        output_tokens: int,
        latency_ms: float,
        cost_usd: float = 0.0,
        success: bool = True,
    ) -> None:
        """Record an LLM API call."""
        metrics = self._current_metrics[conversation_id]

        # Update tokens
        metrics['tokens']['input'] += input_tokens
        metrics['tokens']['output'] += output_tokens
        metrics['tokens']['total'] += input_tokens + output_tokens
        metrics['tokens']['cost'] += cost_usd
        metrics['tokens']['model'] = model

        # Update performance
        metrics['performance']['requests'] += 1
        if not success:
            metrics['performance']['errors'] += 1
        metrics['performance']['latencies'].append(latency_ms)

    def record_action(
        self, conversation_id: str, action_type: str, tool_name: str | None = None
    ) -> None:
        """Record an agent action."""
        metrics = self._current_metrics[conversation_id]
        metrics['behavior']['actions'].append(action_type)
        if tool_name:
            metrics['behavior']['tools'].append(tool_name)

    def create_snapshot(
        self,
        conversation_id: str | None = None,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
    ) -> MetricSnapshot:
        """Create a metrics snapshot."""
        if conversation_id and conversation_id in self._current_metrics:
            metrics = self._current_metrics[conversation_id]
        else:
            # Aggregate all conversations
            metrics = self._aggregate_all_metrics()

        if start_time is None:
            start_time = metrics.get('start_time', datetime.utcnow())
        if end_time is None:
            end_time = datetime.utcnow()

        # Build snapshot
        token_data = metrics.get('tokens', {})
        perf_data = metrics.get('performance', {})
        behavior_data = metrics.get('behavior', {})

        tokens = TokenMetrics(
            input_tokens=token_data.get('input', 0),
            output_tokens=token_data.get('output', 0),
            total_tokens=token_data.get('total', 0),
            cost_usd=token_data.get('cost', 0.0),
            model=token_data.get('model', ''),
        )

        # Calculate performance metrics
        latencies = perf_data.get('latencies', [])
        requests = perf_data.get('requests', 0)
        errors = perf_data.get('errors', 0)

        avg_latency = sum(latencies) / len(latencies) if latencies else 0.0
        sorted_latencies = sorted(latencies)
        p50 = (
            sorted_latencies[len(sorted_latencies) // 2]
            if sorted_latencies
            else 0.0
        )
        p95 = (
            sorted_latencies[int(len(sorted_latencies) * 0.95)]
            if sorted_latencies
            else 0.0
        )
        p99 = (
            sorted_latencies[int(len(sorted_latencies) * 0.99)]
            if sorted_latencies
            else 0.0
        )

        performance = PerformanceMetrics(
            success_rate=(requests - errors) / requests if requests > 0 else 0.0,
            avg_latency_ms=avg_latency,
            error_count=errors,
            total_requests=requests,
            p50_latency_ms=p50,
            p95_latency_ms=p95,
            p99_latency_ms=p99,
        )

        # Calculate behavior metrics
        actions = behavior_data.get('actions', [])
        tools = behavior_data.get('tools', [])

        action_counts = defaultdict(int)
        for action in actions:
            action_counts[action] += 1

        tool_counts = defaultdict(int)
        for tool in tools:
            tool_counts[tool] += 1

        most_common_action = (
            max(action_counts.items(), key=lambda x: x[1])[0]
            if action_counts
            else ''
        )

        agent_behavior = AgentBehaviorMetrics(
            avg_actions_per_task=len(actions) / requests if requests > 0 else 0.0,
            most_common_action=most_common_action,
            action_distribution=dict(action_counts),
            avg_tool_calls=len(tools) / requests if requests > 0 else 0.0,
            tool_distribution=dict(tool_counts),
        )

        snapshot = MetricSnapshot(
            conversation_id=conversation_id,
            start_time=start_time,
            end_time=end_time,
            tokens=tokens,
            performance=performance,
            agent_behavior=agent_behavior,
        )

        # Save snapshot
        self.store.save_snapshot(snapshot)

        return snapshot

    def get_metrics(
        self,
        conversation_id: str | None = None,
        time_range: str | None = None,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
    ) -> dict[str, Any]:
        """Get aggregated metrics."""
        # Parse time range if provided
        if time_range:
            end_time = datetime.utcnow()
            if time_range.endswith('h'):
                hours = int(time_range[:-1])
                start_time = end_time - timedelta(hours=hours)
            elif time_range.endswith('d'):
                days = int(time_range[:-1])
                start_time = end_time - timedelta(days=days)

        return self.store.aggregate_metrics(conversation_id, start_time, end_time)

    def reset_metrics(self, conversation_id: str | None = None) -> None:
        """Reset metrics for a conversation or all conversations."""
        if conversation_id:
            if conversation_id in self._current_metrics:
                del self._current_metrics[conversation_id]
        else:
            self._current_metrics.clear()

    def cleanup_old_metrics(self) -> int:
        """Clean up old metrics based on retention policy."""
        return self.store.cleanup_old_metrics(center_config.metrics_retention_days)

    def _aggregate_all_metrics(self) -> dict[str, Any]:
        """Aggregate metrics from all conversations."""
        aggregated = {
            'tokens': {'input': 0, 'output': 0, 'total': 0, 'cost': 0.0, 'model': ''},
            'performance': {
                'requests': 0,
                'errors': 0,
                'latencies': [],
            },
            'behavior': {
                'actions': [],
                'tools': [],
            },
            'start_time': datetime.utcnow(),
        }

        for metrics in self._current_metrics.values():
            # Aggregate tokens
            aggregated['tokens']['input'] += metrics['tokens'].get('input', 0)
            aggregated['tokens']['output'] += metrics['tokens'].get('output', 0)
            aggregated['tokens']['total'] += metrics['tokens'].get('total', 0)
            aggregated['tokens']['cost'] += metrics['tokens'].get('cost', 0.0)

            # Aggregate performance
            aggregated['performance']['requests'] += metrics['performance'].get(
                'requests', 0
            )
            aggregated['performance']['errors'] += metrics['performance'].get(
                'errors', 0
            )
            aggregated['performance']['latencies'].extend(
                metrics['performance'].get('latencies', [])
            )

            # Aggregate behavior
            aggregated['behavior']['actions'].extend(
                metrics['behavior'].get('actions', [])
            )
            aggregated['behavior']['tools'].extend(metrics['behavior'].get('tools', []))

            # Update start time to earliest
            if metrics['start_time'] < aggregated['start_time']:
                aggregated['start_time'] = metrics['start_time']

        return aggregated

    def export_metrics(
        self, format: str = 'json', conversation_id: str | None = None
    ) -> str | dict[str, Any]:
        """Export metrics in specified format."""
        metrics = self.get_metrics(conversation_id)

        if format == 'json':
            return metrics
        elif format == 'csv':
            # Simple CSV export
            lines = ['metric,value']
            for key, value in metrics.items():
                lines.append(f'{key},{value}')
            return '\n'.join(lines)
        else:
            return metrics
