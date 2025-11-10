/**
 * Research Tab - Experiments, batch execution, and A/B testing
 */

import React from 'react';

export function ResearchTab() {
  return (
    <div className="space-y-6">
      <h2 className="text-xl font-semibold">Research Tools</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-700">
          <h3 className="text-lg font-semibold mb-4">🧪 Experiments</h3>
          <p className="text-gray-600 dark:text-gray-400 mb-4">
            Create and manage research experiments
          </p>
          <button className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700">
            New Experiment
          </button>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-700">
          <h3 className="text-lg font-semibold mb-4">⚡ Batch Execution</h3>
          <p className="text-gray-600 dark:text-gray-400 mb-4">
            Run tasks in parallel for evaluation
          </p>
          <button className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700">
            Start Batch
          </button>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-700">
          <h3 className="text-lg font-semibold mb-4">📊 A/B Testing</h3>
          <p className="text-gray-600 dark:text-gray-400 mb-4">
            Compare different models and configurations
          </p>
          <button className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700">
            Compare
          </button>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-700">
          <h3 className="text-lg font-semibold mb-4">📦 Datasets</h3>
          <p className="text-gray-600 dark:text-gray-400 mb-4">
            Manage evaluation datasets
          </p>
          <button className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700">
            View Datasets
          </button>
        </div>
      </div>
    </div>
  );
}
