# Hummingbot Center - Quick Start Implementation Guide

## Documents Overview

You now have comprehensive documentation:
1. **HUMMINGBOT_CENTER_ANALYSIS.md** (23KB) - Full codebase analysis, architecture, and recommendations
2. **HUMMINGBOT_CENTER_ARCHITECTURE.md** (34KB) - Visual diagrams and detailed module structure
3. **HUMMINGBOT_CENTER_QUICK_START.md** (this file) - Implementation checklist

## Key Findings

### Hummingbot References
- **NO existing references to "hummingbot"** in the codebase
- This is a completely greenfield opportunity
- Clean integration without compatibility issues

### Recommended Architecture: Option B - Workspace Module

Create isolated `/openhands/center/` module with:
- **Metrics**: Token usage, latency, success rates, errors
- **Debug**: Event stream inspection, prompt/response logging, execution traces
- **Research**: Batch execution, A/B testing, experiment tracking
- **Scripting**: Python/shell script execution, task scheduling, automation

## Implementation Roadmap (4-6 weeks)

### Phase 1: Core Infrastructure (Week 1-2)

**Backend**:
```bash
# Create module structure
mkdir -p openhands/center/{api,services,models,storage}
touch openhands/center/__init__.py
touch openhands/center/api/__init__.py
touch openhands/center/services/__init__.py
```

Create these files:
- `openhands/center/models/metric_model.py` - Data models for metrics
- `openhands/center/services/metrics_service.py` - Metrics collection
- `openhands/center/api/metrics_router.py` - FastAPI routes
- `openhands/center/storage/center_store.py` - Storage abstraction

**Key Integration**:
- Register routers in `/openhands/server/app.py`:
```python
from openhands.center.api import metrics_router, debug_router
app.include_router(metrics_router)
app.include_router(debug_router)
```

**Frontend**:
```bash
# Create component structure
mkdir -p frontend/src/components/features/hummingbot-center/{tabs,components,hooks,services}
touch frontend/src/components/features/hummingbot-center/index.tsx
```

### Phase 2: Metrics & Analytics (Week 2-3)

Implement in `/openhands/center/services/metrics_service.py`:
- Token counting from LLM responses
- Latency tracking (API response times)
- Success/failure rate calculation
- Error categorization
- Cost estimation

Endpoints:
```
GET  /api/hummingbot/metrics
GET  /api/hummingbot/metrics/export
POST /api/hummingbot/metrics/reset
```

### Phase 3: Debug & Analysis (Week 3-4)

Implement in `/openhands/center/services/event_analyzer.py`:
- Subscribe to EventStream for all events
- Log prompts and responses
- Trace execution paths
- Profile performance
- Diagnose errors

Endpoints:
```
GET  /api/hummingbot/debug/events
GET  /api/hummingbot/debug/prompts
GET  /api/hummingbot/debug/traces
POST /api/hummingbot/debug/analyze
```

### Phase 4: Research Tools (Week 4-5)

Implement in `/openhands/center/services/experiment_manager.py`:
- Batch task execution
- A/B testing framework
- Dataset management
- Result comparison
- Statistical analysis

Endpoints:
```
POST /api/hummingbot/research/experiments
GET  /api/hummingbot/research/experiments
POST /api/hummingbot/research/batch
GET  /api/hummingbot/research/results
```

### Phase 5: Scripting & Automation (Week 5-6)

Implement in `/openhands/center/services/scripting_engine.py`:
- Python/shell script execution
- Task scheduling
- Workflow definition
- Error handling

Endpoints:
```
POST /api/hummingbot/scripts/execute
POST /api/hummingbot/scripts/schedule
GET  /api/hummingbot/scripts/status
```

## Critical OpenHands Concepts to Understand

### EventStream Architecture
**Location**: `/openhands/events/`
- Core pub/sub system for all agent events
- Actions: Client/agent requests
- Observations: Runtime responses
- **Center will subscribe to all events** for metrics/debug

Example subscription:
```python
from openhands.events.event_store import EventStore

event_stream.subscribe(
    lambda event: metrics_service.process_event(event),
    filter_=lambda e: True  # All events
)
```

### Storage Backend
**Location**: `/openhands/storage/`
- Already supports: Local filesystem, S3, Google Cloud
- Center adds: MetricsStore, DebugStore, ExperimentStore
- **Leverage existing backend abstraction** (no changes to core)

### Server Architecture
**Main App**: `/openhands/server/app.py`
- FastAPI application (async Python)
- WebSocket support for real-time events
- Dependency injection for services
- Follow existing patterns from `/openhands/server/routes/`

### Frontend Architecture
**Location**: `/frontend/src/`
- React 18+ with TypeScript
- Vite build system
- API clients in `/api/` folder
- Feature components in `/components/features/`
- **Study patterns from existing features** (chat, settings, etc)

## Required Dependencies (Likely Already in pyproject.toml)

- **fastapi** - API framework
- **numpy** - Numerical calculations for metrics
- **joblib** - Parallel execution for batch operations
- **tenacity** - Retry logic
- **pydantic** - Data validation

Frontend dependencies:
- **react** - UI framework
- **axios** - HTTP client
- **recharts** - Charting library (for metrics visualization)
- **tailwindcss** - Styling (already configured)

## File References for Implementation

### Backend Patterns to Follow
- `/openhands/server/routes/manage_conversations.py` (51KB) - Complex route example
- `/openhands/server/routes/conversation.py` (14KB) - Simple route example
- `/openhands/controller/agent_controller.py` (56KB) - Service pattern
- `/openhands/storage/conversation/conversation_store.py` - Storage pattern

### Frontend Patterns to Follow
- `/frontend/src/components/features/conversation/` - UI component patterns
- `/frontend/src/api/conversation-service/` - API client patterns
- `/frontend/src/hooks/` - Custom hook patterns
- `/frontend/src/stores/` - State management patterns

## Environment Variables to Add

```bash
# .openhands config
HUMMINGBOT_CENTER_ENABLED=true
METRICS_RETENTION_DAYS=30
DEBUG_LOG_LEVEL=DEBUG
EXPERIMENT_STORAGE_BACKEND=local  # or s3, cloud
CENTER_MAX_BATCH_SIZE=100
CENTER_MAX_EXPERIMENTS=50
```

## Testing Strategy

### Backend
- Unit tests for each service: `/tests/unit/center/`
- Test EventStream integration
- Mock storage backends
- Integration tests with real conversations

### Frontend
- Component tests for each tab
- API client mocking
- Integration tests with backend

## Deployment Considerations

### Docker
- Center module included in main Dockerfile
- No changes needed to base image
- New environment variables in docker-compose.yml

### Kubernetes
- Center service same pod as main app
- Or separate pod for heavy processing (optional)
- Add volume for metrics storage if using local

### Configuration
- Center is optional feature (can disable via env var)
- Non-blocking if storage unavailable
- Graceful degradation

## API Design Examples

### Metrics Endpoint
```
GET /api/hummingbot/metrics?conversation_id=abc&time_range=24h

Response:
{
  "tokens": {
    "input": 5000,
    "output": 2000,
    "total": 7000,
    "cost_usd": 0.21
  },
  "performance": {
    "success_rate": 0.95,
    "avg_latency_ms": 234,
    "error_count": 1
  },
  "agent_behavior": {
    "avg_actions": 12,
    "most_common_action": "run_command"
  }
}
```

### Debug Events Endpoint
```
GET /api/hummingbot/debug/events?conversation_id=abc&type=prompt&limit=50

Response:
[
  {
    "id": "evt_123",
    "timestamp": "2025-11-10T16:55:00Z",
    "type": "prompt",
    "model": "claude-sonnet-4.5",
    "tokens": 450,
    "content_url": "/debug/prompts/evt_123.txt"
  },
  ...
]
```

## Success Criteria

- Metrics collected for all agent executions
- Debug information accessible for analysis
- Batch experiments running without impacting main app
- Scripts executed safely in sandboxed environment
- Frontend dashboard displaying all metrics
- No breaking changes to existing OpenHands functionality

## Common Pitfalls to Avoid

1. **Event subscription overhead** - Only subscribe to events you need
2. **Storage bloat** - Implement retention policies and cleanup
3. **Synchronous operations** - Use async/await consistently
4. **Memory leaks** - Clean up event listeners properly
5. **Breaking existing tests** - Run full test suite before committing

## Next Steps

1. Review the full analysis document: `HUMMINGBOT_CENTER_ANALYSIS.md`
2. Study the architecture diagrams: `HUMMINGBOT_CENTER_ARCHITECTURE.md`
3. Set up the module structure for Phase 1
4. Create initial data models
5. Implement EventStream subscription
6. Build metrics collection service
7. Create API endpoints
8. Develop frontend UI
9. Write comprehensive tests
10. Deploy and validate

## Questions to Answer Before Implementation

1. What metrics are most critical for your use case?
2. How long should metrics be retained?
3. What's the expected scale (# of conversations, frequency)?
4. Do you need real-time metrics or periodic aggregation?
5. Where should center data be stored (local/S3/database)?
6. Should scripting support be sandboxed or unrestricted?
7. Do you need multi-tenant isolation?
8. Should center be available for all users or specific roles?

## Resources

- **Development Setup**: See `Development.md` in repo root
- **Architecture Details**: See `/openhands/README.md`
- **Server Documentation**: See `/openhands/server/README.md`
- **API Examples**: See `/openhands/server/routes/` directory
- **Frontend Patterns**: See `/frontend/README.md`

---

**Status**: Ready for implementation
**Complexity**: Medium
**Risk Level**: Low (isolated module)
**Estimated Timeline**: 4-6 weeks
**Team Size**: 1-2 developers
