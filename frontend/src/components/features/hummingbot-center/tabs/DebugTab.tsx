/**
 * Debug Tab - Event inspection, traces, and analysis
 */

import React from 'react';

export function DebugTab() {
  return (
    <div className="space-y-6">
      <h2 className="text-xl font-semibold">Debug & Analysis</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-700">
          <h3 className="text-lg font-semibold mb-4">🔍 Event Inspector</h3>
          <p className="text-gray-600 dark:text-gray-400 mb-4">
            Real-time inspection of all events in the system
          </p>
          <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
            View Events
          </button>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-700">
          <h3 className="text-lg font-semibold mb-4">📝 Prompt Logs</h3>
          <p className="text-gray-600 dark:text-gray-400 mb-4">
            Detailed logging of prompts and responses
          </p>
          <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
            View Logs
          </button>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-700">
          <h3 className="text-lg font-semibold mb-4">🎯 Execution Traces</h3>
          <p className="text-gray-600 dark:text-gray-400 mb-4">
            Trace complete execution paths
          </p>
          <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
            View Traces
          </button>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-700">
          <h3 className="text-lg font-semibold mb-4">⚡ Performance Profile</h3>
          <p className="text-gray-600 dark:text-gray-400 mb-4">
            Analyze performance bottlenecks
          </p>
          <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
            Analyze
          </button>
        </div>
      </div>
    </div>
  );
}
