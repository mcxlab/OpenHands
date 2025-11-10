# Hummingbot Center

Comprehensive workspace for research, debugging, metrics analysis, development, and scripting as part of the OpenHands deployment.

## Overview

Hummingbot Center is an integrated workspace that provides powerful tools for:

- **Metrics & Analytics**: Token usage tracking, latency analysis, cost estimation, and performance metrics
- **Debug & Analysis**: Event inspection, prompt/response logging, execution traces, and performance profiling
- **Research Tools**: Batch execution, A/B testing, experiment tracking, and dataset management
- **Development**: Development utilities, testing frameworks, and productivity tools
- **Scripting & Automation**: Python/Bash/JavaScript script execution, task scheduling, and workflow automation

## Features

### 1. Metrics Module
- **Token Tracking**: Monitor input/output tokens and costs per conversation
- **Performance Metrics**: Track latency, success rates, and error rates
- **Agent Behavior**: Analyze action patterns and tool usage
- **Cost Analysis**: Real-time cost tracking and estimation
- **Export**: Export metrics in JSON or CSV format

### 2. Debug Module
- **Event Inspector**: Real-time inspection of all agent events
- **Prompt Logging**: Detailed logging of all prompts and responses
- **Execution Traces**: Complete execution path visualization
- **Performance Profiler**: Identify bottlenecks and optimize performance
- **Error Analysis**: Categorize and diagnose errors

### 3. Research Module
- **Experiments**: Create and manage research experiments
- **Batch Execution**: Run multiple tasks in parallel
- **A/B Testing**: Compare different models and configurations
- **Datasets**: Manage evaluation datasets
- **Result Comparison**: Statistical analysis and comparison

### 4. Scripting Module
- **Script Management**: Create and manage Python, Bash, and JavaScript scripts
- **Execution Engine**: Safe, sandboxed script execution
- **Task Scheduling**: Schedule scripts with cron expressions
- **Workflow Automation**: Build complex automated workflows
- **Execution History**: Track all script executions

## Installation

The Hummingbot Center is automatically included with OpenHands. No additional installation is required.

### Configuration

Add the following environment variables to enable and configure the center:

```bash
# Enable Hummingbot Center (default: true)
HUMMINGBOT_CENTER_ENABLED=true

# Metrics configuration
METRICS_RETENTION_DAYS=30

# Debug configuration
DEBUG_LOG_LEVEL=INFO

# Research configuration
EXPERIMENT_STORAGE_BACKEND=local  # or s3, cloud
CENTER_MAX_BATCH_SIZE=100
CENTER_MAX_EXPERIMENTS=50

# Storage path
CENTER_STORAGE_PATH=/tmp/hummingbot_center
```

## API Endpoints

### Metrics
- `GET /api/hummingbot/metrics` - Get aggregated metrics
- `GET /api/hummingbot/metrics/snapshot` - Create metrics snapshot
- `GET /api/hummingbot/metrics/export` - Export metrics
- `POST /api/hummingbot/metrics/record/llm` - Record LLM call
- `POST /api/hummingbot/metrics/record/action` - Record agent action
- `POST /api/hummingbot/metrics/reset` - Reset metrics

### Debug
- `GET /api/hummingbot/debug/events` - Get debug events
- `POST /api/hummingbot/debug/events` - Log debug event
- `GET /api/hummingbot/debug/traces` - Get execution traces
- `POST /api/hummingbot/debug/traces/start` - Start trace
- `POST /api/hummingbot/debug/traces/end` - End trace
- `GET /api/hummingbot/debug/prompts` - Get prompt logs
- `POST /api/hummingbot/debug/prompts` - Log prompt
- `GET /api/hummingbot/debug/analyze/errors` - Analyze errors
- `GET /api/hummingbot/debug/analyze/performance` - Analyze performance

### Research
- `GET /api/hummingbot/research/experiments` - List experiments
- `POST /api/hummingbot/research/experiments` - Create experiment
- `GET /api/hummingbot/research/experiments/{id}` - Get experiment
- `PATCH /api/hummingbot/research/experiments/{id}/status` - Update status
- `POST /api/hummingbot/research/batch` - Create batch tasks
- `GET /api/hummingbot/research/results/{id}` - Get results
- `POST /api/hummingbot/research/results` - Record result
- `POST /api/hummingbot/research/compare` - Compare experiments
- `GET /api/hummingbot/research/datasets` - List datasets
- `POST /api/hummingbot/research/datasets` - Create dataset

### Scripting
- `GET /api/hummingbot/scripts/scripts` - List scripts
- `POST /api/hummingbot/scripts/scripts` - Create script
- `GET /api/hummingbot/scripts/scripts/{id}` - Get script
- `PUT /api/hummingbot/scripts/scripts/{id}` - Update script
- `DELETE /api/hummingbot/scripts/scripts/{id}` - Delete script
- `POST /api/hummingbot/scripts/execute` - Execute script
- `GET /api/hummingbot/scripts/executions` - List executions
- `GET /api/hummingbot/scripts/scheduled` - List scheduled tasks
- `POST /api/hummingbot/scripts/scheduled` - Create scheduled task

## Usage Examples

### Python

```python
import requests

# Get metrics for last 24 hours
response = requests.get('http://localhost:3000/api/hummingbot/metrics?time_range=24h')
metrics = response.json()
print(f"Total tokens: {metrics['total_tokens']}")
print(f"Total cost: ${metrics['total_cost_usd']:.4f}")

# Create an experiment
experiment = {
    "name": "Temperature Comparison",
    "description": "Compare model performance at different temperatures",
    "model": "claude-sonnet-4.5",
    "temperature": 0.7
}
response = requests.post('http://localhost:3000/api/hummingbot/research/experiments', json=experiment)
exp_id = response.json()['id']

# Execute a script
script = {
    "name": "Data Analysis",
    "description": "Analyze conversation data",
    "language": "python",
    "content": "print('Hello from Hummingbot Center')"
}
response = requests.post('http://localhost:3000/api/hummingbot/scripts/scripts', json=script)
script_id = response.json()['id']

# Execute the script
response = requests.post('http://localhost:3000/api/hummingbot/scripts/execute', json={"script_id": script_id})
```

### JavaScript/TypeScript (Frontend)

```typescript
import { centerService } from './services/centerService';

// Get metrics
const metrics = await centerService.getMetrics({ time_range: '24h' });
console.log('Metrics:', metrics);

// Get debug events
const events = await centerService.getEvents({ limit: 100 });
console.log('Events:', events);

// List experiments
const experiments = await centerService.listExperiments();
console.log('Experiments:', experiments);

// List scripts
const scripts = await centerService.listScripts();
console.log('Scripts:', scripts);
```

## Architecture

```
openhands/center/
├── __init__.py              # Module initialization
├── config.py                # Configuration management
├── README.md                # This file
├── api/                     # FastAPI routers
│   ├── __init__.py
│   ├── router.py            # Main router
│   ├── metrics_router.py    # Metrics endpoints
│   ├── debug_router.py      # Debug endpoints
│   ├── research_router.py   # Research endpoints
│   └── script_router.py     # Scripting endpoints
├── models/                  # Data models
│   ├── __init__.py
│   ├── metric_model.py      # Metrics models
│   ├── debug_model.py       # Debug models
│   ├── research_model.py    # Research models
│   └── script_model.py      # Scripting models
├── services/                # Business logic
│   ├── __init__.py
│   ├── metrics_service.py   # Metrics collection
│   ├── debug_service.py     # Debug & analysis
│   ├── experiment_service.py # Experiments
│   └── script_service.py    # Script execution
└── storage/                 # Data persistence
    ├── __init__.py
    ├── center_store.py      # Base storage
    ├── metrics_store.py     # Metrics storage
    ├── debug_store.py       # Debug storage
    ├── experiment_store.py  # Experiment storage
    └── script_store.py      # Script storage
```

## Frontend Components

```
frontend/src/components/features/hummingbot-center/
├── HummingbotCenter.tsx     # Main component
├── services/
│   └── centerService.ts     # API client
└── tabs/
    ├── MetricsTab.tsx       # Metrics dashboard
    ├── DebugTab.tsx         # Debug tools
    ├── ResearchTab.tsx      # Research tools
    └── ScriptingTab.tsx     # Scripting tools
```

## Deployment

### Docker

The center is automatically included in the main OpenHands Docker image. Add environment variables to docker-compose.yml:

```yaml
services:
  openhands:
    environment:
      - HUMMINGBOT_CENTER_ENABLED=true
      - METRICS_RETENTION_DAYS=30
      - CENTER_STORAGE_PATH=/data/hummingbot_center
    volumes:
      - hummingbot_data:/data/hummingbot_center
```

### Kubernetes

Add environment variables to your deployment:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: openhands
spec:
  template:
    spec:
      containers:
      - name: openhands
        env:
        - name: HUMMINGBOT_CENTER_ENABLED
          value: "true"
        - name: METRICS_RETENTION_DAYS
          value: "30"
        - name: CENTER_STORAGE_PATH
          value: "/data/hummingbot_center"
        volumeMounts:
        - name: center-storage
          mountPath: /data/hummingbot_center
      volumes:
      - name: center-storage
        persistentVolumeClaim:
          claimName: center-storage-pvc
```

## Contributing

Contributions are welcome! Please see the main OpenHands contributing guide.

## License

Same as OpenHands - Apache 2.0

## Support

For issues or questions, please open an issue in the OpenHands repository.
