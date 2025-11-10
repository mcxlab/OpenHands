# Hummingbot Center - Proposed Architecture Diagrams

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      OpenHands Full Stack                              │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌─────────────────────── FRONTEND (React/TypeScript) ───────────────┐ │
│  │                                                                  │ │
│  │  ┌──────────────────────────────────────────────────────────┐  │ │
│  │  │         Conversation UI (Existing)                       │  │ │
│  │  │  ├─ Chat Panel        ├─ Settings Panel                 │  │ │
│  │  │  ├─ File Explorer     ├─ Terminal Emulator              │  │ │
│  │  │  └─ Diff Viewer       └─ Trajectory Viewer              │  │ │
│  │  └──────────────────────────────────────────────────────────┘  │ │
│  │                                                                  │ │
│  │  ┌──────────────────────────────────────────────────────────┐  │ │
│  │  │   NEW: Hummingbot Center Tab                             │  │ │
│  │  │  ├─ Metrics Dashboard    ├─ Debug Inspector              │  │ │
│  │  │  ├─ Research Tools       ├─ Scripting Console            │  │ │
│  │  │  └─ Experiments          └─ Analytics Charts             │  │ │
│  │  └──────────────────────────────────────────────────────────┘  │ │
│  │                                                                  │ │
│  │  API Clients:                                                    │ │
│  │  ├─ ConversationService          ├─ HummingbotCenterService    │ │
│  │  ├─ EventService                 ├─ MetricsService            │ │
│  │  └─ SettingsService              └─ DebugService              │ │
│  │                                                                  │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                  │                                     │
│                   WebSocket + REST over HTTP                          │
│                                  ▼                                     │
│  ┌─────────────────────── BACKEND (FastAPI/Python) ──────────────┐   │
│  │                                                              │   │
│  │  ┌────────────────────────────────────────────────────────┐ │   │
│  │  │       FastAPI Server (openhands/server/app.py)        │ │   │
│  │  │                                                        │ │   │
│  │  │  Existing Routes:                                      │ │   │
│  │  │  ├─ /api/conversations (manage conversations)          │ │   │
│  │  │  ├─ /api/files (file operations)                      │ │   │
│  │  │  ├─ /api/settings (user settings)                     │ │   │
│  │  │  ├─ /api/git (git operations)                         │ │   │
│  │  │  └─ /api/secrets (secrets management)                 │ │   │
│  │  │                                                        │ │   │
│  │  │  NEW Center Routes:                                    │ │   │
│  │  │  ├─ /api/hummingbot/metrics (metrics)                │ │   │
│  │  │  ├─ /api/hummingbot/debug (debug/analysis)           │ │   │
│  │  │  ├─ /api/hummingbot/research (experiments)           │ │   │
│  │  │  └─ /api/hummingbot/scripts (automation)             │ │   │
│  │  │                                                        │ │   │
│  │  └────────────────────────────────────────────────────────┘ │   │
│  │                                                              │   │
│  │  ┌────────────────────────────────────────────────────────┐ │   │
│  │  │    Event Stream (Pub/Sub Architecture)                 │ │   │
│  │  │                                                        │ │   │
│  │  │  Actions (Client/Agent) → EventStream → Runtime        │ │   │
│  │  │  Runtime → Observations → Clients                      │ │   │
│  │  │                                                        │ │   │
│  │  │  NEW: Center listens to ALL events                    │ │   │
│  │  │  ├─ Collects metrics                                  │ │   │
│  │  │  ├─ Logs prompts/responses                            │ │   │
│  │  │  └─ Tracks execution traces                           │ │   │
│  │  │                                                        │ │   │
│  │  └────────────────────────────────────────────────────────┘ │   │
│  │                                                              │   │
│  │  ┌────────────────────────────────────────────────────────┐ │   │
│  │  │   Service Layer                                       │ │   │
│  │  │                                                        │ │   │
│  │  │  Existing Services:                                    │ │   │
│  │  │  ├─ ConversationService                               │ │   │
│  │  │  ├─ AgentSession Manager                              │ │   │
│  │  │  └─ SandboxService                                    │ │   │
│  │  │                                                        │ │   │
│  │  │  NEW Center Services:                                  │ │   │
│  │  │  ├─ MetricsCollector                                  │ │   │
│  │  │  │  ├─ Token counting                                │ │   │
│  │  │  │  ├─ Latency tracking                              │ │   │
│  │  │  │  └─ Error rate analysis                           │ │   │
│  │  │  │                                                   │ │   │
│  │  │  ├─ EventAnalyzer                                    │ │   │
│  │  │  │  ├─ Prompt/response logging                       │ │   │
│  │  │  │  ├─ Execution trace collection                    │ │   │
│  │  │  │  └─ Performance profiling                         │ │   │
│  │  │  │                                                   │ │   │
│  │  │  ├─ ExperimentManager                                │ │   │
│  │  │  │  ├─ Batch task execution                          │ │   │
│  │  │  │  ├─ A/B testing framework                         │ │   │
│  │  │  │  └─ Dataset management                            │ │   │
│  │  │  │                                                   │ │   │
│  │  │  └─ ScriptingEngine                                  │ │   │
│  │  │     ├─ Python script execution                        │ │   │
│  │  │     ├─ Scheduled tasks                               │ │   │
│  │  │     └─ Workflow automation                           │ │   │
│  │  │                                                        │ │   │
│  │  └────────────────────────────────────────────────────────┘ │   │
│  │                                                              │   │
│  │  ┌────────────────────────────────────────────────────────┐ │   │
│  │  │   Core Components                                     │ │   │
│  │  │                                                        │ │   │
│  │  │  AgentController                                       │ │   │
│  │  │  ├─ Manages agent execution loop                      │ │   │
│  │  │  └─ Coordinates with Runtime                          │ │   │
│  │  │                                                        │ │   │
│  │  │  Runtime (Sandbox Executor)                            │ │   │
│  │  │  ├─ Docker Runtime                                    │ │   │
│  │  │  ├─ Process Runtime                                   │ │   │
│  │  │  └─ Remote Runtime                                    │ │   │
│  │  │                                                        │ │   │
│  │  │  LLM Interface (LiteLLM)                               │ │   │
│  │  │  ├─ 100+ LLM provider support                         │ │   │
│  │  │  └─ Token/cost tracking                               │ │   │
│  │  │                                                        │ │   │
│  │  └────────────────────────────────────────────────────────┘ │   │
│  │                                                              │   │
│  │  ┌────────────────────────────────────────────────────────┐ │   │
│  │  │   Storage Layer                                       │ │   │
│  │  │                                                        │ │   │
│  │  │  Existing Storage:                                     │ │   │
│  │  │  ├─ ConversationStore (event history)                 │ │   │
│  │  │  ├─ SettingsStore (user configuration)                │ │   │
│  │  │  └─ SecretsStore (encrypted credentials)              │ │   │
│  │  │                                                        │ │   │
│  │  │  NEW Center Storage:                                   │ │   │
│  │  │  ├─ MetricsStore (metrics data)                       │ │   │
│  │  │  ├─ DebugStore (debug logs & traces)                  │ │   │
│  │  │  └─ ExperimentStore (experiment results)              │ │   │
│  │  │                                                        │ │   │
│  │  │  Backends:                                             │ │   │
│  │  │  ├─ Local Filesystem                                  │ │   │
│  │  │  ├─ S3                                                │ │   │
│  │  │  └─ Google Cloud / Database                           │ │   │
│  │  │                                                        │ │   │
│  │  └────────────────────────────────────────────────────────┘ │   │
│  │                                                              │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagrams

### Current OpenHands Flow (Existing)
```
┌─────────────────────┐
│   User Interface    │
│   (Chat Input)      │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Conversation API   │
│ /api/conversations  │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Event Stream      │
│  (Pub/Sub Hub)      │
└──────────┬──────────┘
           │
           ├─────────────────────────┬──────────────────────┐
           ▼                         ▼                      ▼
    ┌──────────────┐       ┌──────────────┐      ┌──────────────┐
    │ Agent        │       │ Runtime      │      │ Observers    │
    │ Controller   │       │ (Sandbox)    │      │ (Metrics)    │
    └──────────────┘       └──────────────┘      └──────────────┘
           │                         │
           ├─────────────────────────┼──────────────────────┐
           ▼                         ▼                      ▼
    ┌──────────────┐       ┌──────────────┐      ┌──────────────┐
    │ Event        │       │ Conversation │      │ File System  │
    │ Store        │       │ Store        │      │ Storage      │
    └──────────────┘       └──────────────┘      └──────────────┘
```

### Enhanced Flow WITH Hummingbot Center (Proposed)
```
┌─────────────────────┐        ┌──────────────────────────┐
│   Conversation UI   │        │  Hummingbot Center Tab   │
│   (Chat Input)      │        │  (Research/Debug/Metrics)│
└──────────┬──────────┘        └────────────┬─────────────┘
           │                                │
           ├────────────────────┬───────────┤
           ▼                    ▼           ▼
┌──────────────────────┐  ┌───────────────────────┐
│ Conversation API     │  │  Center API Endpoints │
└──────────┬───────────┘  │  /api/hummingbot/*    │
           │              └─────────┬─────────────┘
           │                        │
           ├────────────────────────┤
           ▼                        ▼
┌─────────────────────────────────────────────┐
│        Event Stream (Enhanced)               │
│  Now with Center Event Subscribers           │
└─────────┬───────────────────────────────────┘
          │
    ┌─────┴─────┬─────────┬───────────┬──────────────┐
    ▼           ▼         ▼           ▼              ▼
┌────────┐ ┌─────────┐ ┌─────────┐ ┌──────────┐ ┌──────────────┐
│ Agent  │ │Runtime  │ │Center   │ │Debug     │ │Experiment   │
│Control │ │Executor │ │Metrics  │ │Inspector │ │Manager      │
│        │ │         │ │Collector│ │          │ │             │
└───┬────┘ └────┬────┘ └────┬────┘ └────┬─────┘ └──────┬───────┘
    │            │           │           │              │
    └────────────┼───────────┼───────────┼──────────────┘
                 ▼           ▼           ▼
         ┌──────────────────────────────────────────┐
         │  Storage Layer (Existing + Center)       │
         │  ├─ Conversation Store                   │
         │  ├─ Metrics Store (NEW)                  │
         │  ├─ Debug Store (NEW)                    │
         │  └─ Experiment Store (NEW)               │
         │                                          │
         │  Backends: Local FS / S3 / Cloud DB     │
         └──────────────────────────────────────────┘
```

---

## Hummingbot Center Module Structure (Detailed)

```
openhands/
├── center/  (NEW MODULE)
│   ├── __init__.py
│   │
│   ├── api/  (FastAPI Routers)
│   │   ├── __init__.py
│   │   ├── metrics_router.py
│   │   │   └─ GET  /api/hummingbot/metrics
│   │   │   └─ POST /api/hummingbot/metrics/reset
│   │   │   └─ GET  /api/hummingbot/metrics/export
│   │   │
│   │   ├── debug_router.py
│   │   │   └─ GET  /api/hummingbot/debug/events
│   │   │   └─ GET  /api/hummingbot/debug/prompts
│   │   │   └─ GET  /api/hummingbot/debug/traces
│   │   │   └─ POST /api/hummingbot/debug/analyze
│   │   │
│   │   ├── research_router.py
│   │   │   └─ POST /api/hummingbot/research/experiments
│   │   │   └─ GET  /api/hummingbot/research/experiments
│   │   │   └─ POST /api/hummingbot/research/batch
│   │   │   └─ GET  /api/hummingbot/research/results
│   │   │
│   │   └── scripting_router.py
│   │       └─ POST /api/hummingbot/scripts/execute
│   │       └─ POST /api/hummingbot/scripts/schedule
│   │       └─ GET  /api/hummingbot/scripts/status
│   │
│   ├── services/  (Business Logic)
│   │   ├── __init__.py
│   │   │
│   │   ├── metrics_service.py
│   │   │   ├─ MetricsCollector
│   │   │   │   ├─ collect_token_metrics()
│   │   │   │   ├─ track_latency()
│   │   │   │   ├─ record_success_rate()
│   │   │   │   ├─ track_errors()
│   │   │   │   └─ aggregate_metrics()
│   │   │   │
│   │   │   └─ MetricsAggregator
│   │   │       ├─ get_summary()
│   │   │       ├─ get_trends()
│   │   │       └─ export_data()
│   │   │
│   │   ├── event_analyzer.py
│   │   │   ├─ EventCapture
│   │   │   │   ├─ capture_all_events()
│   │   │   │   ├─ log_prompts()
│   │   │   │   ├─ log_responses()
│   │   │   │   └─ trace_execution()
│   │   │   │
│   │   │   └─ EventAnalysis
│   │   │       ├─ analyze_failures()
│   │   │       ├─ find_patterns()
│   │   │       └─ generate_report()
│   │   │
│   │   ├── profiler.py
│   │   │   ├─ PerformanceProfiler
│   │   │   │   ├─ profile_agent()
│   │   │   │   ├─ measure_runtime()
│   │   │   │   ├─ analyze_bottlenecks()
│   │   │   │   └─ generate_flamegraph()
│   │   │   │
│   │   │   └─ CostAnalyzer
│   │   │       ├─ calculate_token_cost()
│   │   │       └─ estimate_total_cost()
│   │   │
│   │   ├── experiment_manager.py
│   │   │   ├─ ExperimentRunner
│   │   │   │   ├─ create_experiment()
│   │   │   │   ├─ run_batch()
│   │   │   │   ├─ compare_results()
│   │   │   │   └─ generate_report()
│   │   │   │
│   │   │   └─ AbtestFramework
│   │   │       ├─ setup_split()
│   │   │       ├─ run_parallel()
│   │   │       └─ analyze_significance()
│   │   │
│   │   └── scripting_engine.py
│   │       ├─ ScriptExecutor
│   │       │   ├─ execute_python_script()
│   │       │   ├─ execute_shell_script()
│   │       │   └─ capture_output()
│   │       │
│   │       └─ TaskScheduler
│   │           ├─ schedule_task()
│   │           ├─ run_scheduled()
│   │           └─ manage_workflows()
│   │
│   ├── models/  (Data Models)
│   │   ├── __init__.py
│   │   ├── metric_model.py
│   │   │   ├─ TokenMetric
│   │   │   ├─ LatencyMetric
│   │   │   ├─ SuccessMetric
│   │   │   └─ MetricsSummary
│   │   │
│   │   ├── debug_model.py
│   │   │   ├─ DebugEvent
│   │   │   ├─ PromptLog
│   │   │   ├─ ExecutionTrace
│   │   │   └─ ErrorLog
│   │   │
│   │   ├── experiment_model.py
│   │   │   ├─ Experiment
│   │   │   ├─ ExperimentResult
│   │   │   ├─ BatchJob
│   │   │   └─ AbtestResult
│   │   │
│   │   └── script_model.py
│   │       ├─ Script
│   │       ├─ ScheduledTask
│   │       ├─ ScriptExecution
│   │       └─ WorkflowDefinition
│   │
│   ├── storage/  (Data Persistence)
│   │   ├── __init__.py
│   │   ├── center_store.py
│   │   │   ├─ MetricsStore
│   │   │   │   ├─ save_metrics()
│   │   │   │   ├─ get_metrics()
│   │   │   │   └─ aggregate()
│   │   │   │
│   │   │   ├─ DebugStore
│   │   │   │   ├─ save_event()
│   │   │   │   ├─ query_events()
│   │   │   │   └─ search_traces()
│   │   │   │
│   │   │   └─ ExperimentStore
│   │   │       ├─ save_experiment()
│   │   │       ├─ get_results()
│   │   │       └─ list_experiments()
│   │   │
│   │   └── backends/
│   │       ├─ local_backend.py   (File-based)
│   │       ├─ s3_backend.py      (AWS S3)
│   │       └─ db_backend.py      (SQL Database)
│   │
│   └── utils/  (Utilities)
│       ├── __init__.py
│       ├── formatters.py        (Format metrics for display)
│       ├── validators.py        (Validate data)
│       ├── parsers.py           (Parse scripts/configs)
│       └── aggregators.py       (Aggregate data)
│
└── server/
    └── app.py (Include center routers)
        ├─ app.include_router(metrics_router)
        ├─ app.include_router(debug_router)
        ├─ app.include_router(research_router)
        └─ app.include_router(scripting_router)
```

---

## Frontend Component Structure (Hummingbot Center)

```
frontend/src/components/features/hummingbot-center/
├── index.tsx                    # Main component entry point
│
├── HummingbotCenterPanel.tsx   # Main panel/modal
│
├── tabs/
│   ├── MetricsDashboard.tsx    # Metrics & Analytics tab
│   │   ├─ MetricsChart.tsx
│   │   ├─ TokenUsageCard.tsx
│   │   ├─ LatencyChart.tsx
│   │   └─ SuccessRateCard.tsx
│   │
│   ├── DebugInspector.tsx       # Debug & Analysis tab
│   │   ├─ EventStreamViewer.tsx
│   │   ├─ PromptResponseLog.tsx
│   │   ├─ ExecutionTracer.tsx
│   │   └─ PerformanceProfiler.tsx
│   │
│   ├── ResearchTools.tsx        # Research & Experiments tab
│   │   ├─ ExperimentManager.tsx
│   │   ├─ BatchJobRunner.tsx
│   │   ├─ AbtestSetup.tsx
│   │   └─ ResultsViewer.tsx
│   │
│   └── ScriptingConsole.tsx     # Scripting & Automation tab
│       ├─ PythonEditor.tsx
│       ├─ ScriptExecutor.tsx
│       ├─ TaskScheduler.tsx
│       └─ WorkflowBuilder.tsx
│
├── components/
│   ├── common/
│   │   ├─ MetricCard.tsx        (Reusable metric display)
│   │   ├─ DataTable.tsx         (Sortable table)
│   │   ├─ TimeSeriesChart.tsx   (Time-series visualization)
│   │   └─ ExportButton.tsx      (Export functionality)
│   │
│   ├── modals/
│   │   ├─ ExperimentModal.tsx
│   │   ├─ ScriptModal.tsx
│   │   └─ DetailsModal.tsx
│   │
│   └── forms/
│       ├─ ExperimentForm.tsx
│       ├─ ScriptForm.tsx
│       └─ FilterForm.tsx
│
├── hooks/
│   ├─ useMetrics.ts            (Metrics data hook)
│   ├─ useDebugEvents.ts        (Debug events hook)
│   ├─ useExperiments.ts        (Experiments hook)
│   └─ useScriptExecution.ts    (Scripting hook)
│
├── services/
│   └─ hummingbot-center-service.api.ts
│       └─ HummingbotCenterAPI
│           ├─ getMetrics()
│           ├─ getDebugEvents()
│           ├─ createExperiment()
│           ├─ executeScript()
│           └─ etc.
│
├── types/
│   └─ hummingbot-center.types.ts
│       ├─ MetricsData
│       ├─ DebugEvent
│       ├─ ExperimentResult
│       └─ ScriptExecution
│
└── styles/
    └─ hummingbot-center.css
```

---

## Integration Points Summary

```
┌─────────────────────────────────────────────────────┐
│   Integration Point 1: Event Stream Subscription    │
├─────────────────────────────────────────────────────┤
│  Center subscribes to EventStream to:               │
│  • Collect all events from agent execution          │
│  • Log prompts and responses                        │
│  • Track execution traces                           │
│  • Calculate metrics                                │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│   Integration Point 2: Storage Backend Extension    │
├─────────────────────────────────────────────────────┤
│  Add center-specific storage:                       │
│  • MetricsStore (time-series data)                  │
│  • DebugStore (detailed logs)                       │
│  • ExperimentStore (batch results)                  │
│  Uses existing storage backends (local/S3/cloud)    │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│   Integration Point 3: API Router Extension         │
├─────────────────────────────────────────────────────┤
│  Register new routers in FastAPI:                   │
│  • /api/hummingbot/metrics/*                        │
│  • /api/hummingbot/debug/*                          │
│  • /api/hummingbot/research/*                       │
│  • /api/hummingbot/scripts/*                        │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│   Integration Point 4: Frontend Routing             │
├─────────────────────────────────────────────────────┤
│  Add new routes:                                    │
│  • /center (main center page)                       │
│  • /center/metrics (metrics dashboard)              │
│  • /center/debug (debug inspector)                  │
│  • /center/research (research tools)                │
│  • /center/scripts (scripting console)              │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│   Integration Point 5: Configuration              │
├─────────────────────────────────────────────────────┤
│  Add environment variables:                         │
│  • HUMMINGBOT_CENTER_ENABLED=true                   │
│  • METRICS_RETENTION_DAYS=30                        │
│  • DEBUG_LOG_LEVEL=DEBUG                            │
│  • EXPERIMENT_STORAGE_BACKEND=s3                    │
└─────────────────────────────────────────────────────┘
```

---

## Data Models Examples

### Metrics Data Model
```
MetricsSummary {
  conversation_id: string
  time_window: (datetime, datetime)
  
  tokens: {
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost: float
  }
  
  performance: {
    total_requests: int
    successful: int
    failed: int
    success_rate: float
    avg_latency_ms: float
    p95_latency_ms: float
    p99_latency_ms: float
  }
  
  errors: {
    total_errors: int
    by_type: Dict[str, int]
    by_agent_action: Dict[str, int]
  }
  
  agent_behavior: {
    avg_actions_per_task: float
    avg_iterations: float
    most_common_actions: List[str]
  }
}
```

### Debug Event Model
```
DebugEvent {
  id: str
  conversation_id: str
  timestamp: datetime
  type: Enum["prompt", "response", "action", "observation", "error"]
  
  prompt_data?: {
    model: str
    temperature: float
    tokens: int
    content: str (truncated)
    full_content_url: str
  }
  
  response_data?: {
    content: str (truncated)
    full_content_url: str
    tokens: int
    latency_ms: float
  }
  
  action_data?: {
    action_type: str
    args: Dict
  }
  
  error_data?: {
    error_type: str
    message: str
    traceback_url: str
  }
}
```

### Experiment Model
```
Experiment {
  id: str
  name: str
  description: str
  created_at: datetime
  status: Enum["pending", "running", "completed", "failed"]
  
  config: {
    agent_config: Dict
    task_list: List[str]
    num_trials: int
    timeout_minutes: int
    parallel_execution: bool
  }
  
  results: {
    completed_trials: int
    success_count: int
    failure_count: int
    avg_success_rate: float
    avg_tokens: int
    avg_latency_ms: float
    detailed_results: List[TrialResult]
  }
  
  comparison?: {
    baseline_exp_id: str
    baseline_metric: str
    improvement_percent: float
    statistical_significance: float
  }
}
```

