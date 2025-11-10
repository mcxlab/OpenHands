/**
 * Metrics Tab - Token usage, performance, and cost tracking
 */

import React, { useEffect, useState } from 'react';
import { centerService } from '../services/centerService';

interface MetricsData {
  total_tokens: number;
  total_cost_usd: number;
  total_requests: number;
  avg_latency_ms: number;
  error_count: number;
  success_rate: number;
}

export function MetricsTab() {
  const [metrics, setMetrics] = useState<MetricsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [timeRange, setTimeRange] = useState('24h');

  useEffect(() => {
    loadMetrics();
  }, [timeRange]);

  const loadMetrics = async () => {
    try {
      setLoading(true);
      const data = await centerService.getMetrics({ time_range: timeRange });
      setMetrics(data);
    } catch (error) {
      console.error('Failed to load metrics:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-8">Loading metrics...</div>;
  }

  if (!metrics) {
    return <div className="text-center py-8">No metrics available</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold">Metrics Dashboard</h2>
        <select
          value={timeRange}
          onChange={(e) => setTimeRange(e.target.value)}
          className="px-3 py-2 border border-gray-300 rounded-md dark:bg-gray-800 dark:border-gray-600"
        >
          <option value="1h">Last Hour</option>
          <option value="24h">Last 24 Hours</option>
          <option value="7d">Last 7 Days</option>
          <option value="30d">Last 30 Days</option>
        </select>
      </div>

      {/* Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <MetricCard
          title="Total Tokens"
          value={metrics.total_tokens.toLocaleString()}
          icon="📊"
        />
        <MetricCard
          title="Total Cost"
          value={`$${metrics.total_cost_usd.toFixed(4)}`}
          icon="💰"
        />
        <MetricCard
          title="Requests"
          value={metrics.total_requests.toLocaleString()}
          icon="📡"
        />
        <MetricCard
          title="Avg Latency"
          value={`${metrics.avg_latency_ms.toFixed(0)}ms`}
          icon="⚡"
        />
        <MetricCard
          title="Errors"
          value={metrics.error_count.toLocaleString()}
          icon="⚠️"
        />
        <MetricCard
          title="Success Rate"
          value={`${(metrics.success_rate * 100).toFixed(1)}%`}
          icon="✅"
        />
      </div>
    </div>
  );
}

function MetricCard({ title, value, icon }: { title: string; value: string; icon: string }) {
  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-700">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-600 dark:text-gray-400">{title}</p>
          <p className="text-2xl font-bold mt-1">{value}</p>
        </div>
        <div className="text-4xl">{icon}</div>
      </div>
    </div>
  );
}
