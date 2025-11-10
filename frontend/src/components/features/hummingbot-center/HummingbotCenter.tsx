/**
 * Hummingbot Center - Comprehensive workspace for research, debug, metrics, dev, and scripting
 */

import React, { useState } from 'react';
import { MetricsTab } from './tabs/MetricsTab';
import { DebugTab } from './tabs/DebugTab';
import { ResearchTab } from './tabs/ResearchTab';
import { ScriptingTab } from './tabs/ScriptingTab';

type Tab = 'metrics' | 'debug' | 'research' | 'scripting';

export function HummingbotCenter() {
  const [activeTab, setActiveTab] = useState<Tab>('metrics');

  const tabs: { id: Tab; label: string; description: string }[] = [
    {
      id: 'metrics',
      label: 'Metrics',
      description: 'Token usage, performance, and cost tracking',
    },
    {
      id: 'debug',
      label: 'Debug',
      description: 'Event inspection, traces, and analysis',
    },
    {
      id: 'research',
      label: 'Research',
      description: 'Experiments, batch execution, and A/B testing',
    },
    {
      id: 'scripting',
      label: 'Scripting',
      description: 'Automation, task scheduling, and workflows',
    },
  ];

  return (
    <div className="hummingbot-center flex flex-col h-full bg-gray-50 dark:bg-gray-900">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 p-4">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
          🤖 Hummingbot Center
        </h1>
        <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
          Comprehensive workspace for research, debugging, metrics analysis, and automation
        </p>
      </div>

      {/* Tab Navigation */}
      <div className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
        <nav className="flex space-x-1 p-2" aria-label="Tabs">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`
                px-4 py-2 text-sm font-medium rounded-md transition-colors
                ${
                  activeTab === tab.id
                    ? 'bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300'
                    : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700'
                }
              `}
              title={tab.description}
            >
              {tab.label}
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Content */}
      <div className="flex-1 overflow-auto p-6">
        {activeTab === 'metrics' && <MetricsTab />}
        {activeTab === 'debug' && <DebugTab />}
        {activeTab === 'research' && <ResearchTab />}
        {activeTab === 'scripting' && <ScriptingTab />}
      </div>
    </div>
  );
}
