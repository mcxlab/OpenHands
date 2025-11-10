# OpenHands Codebase Architecture Analysis
## Comprehensive Overview for Hummingbot Center Implementation

---

## 1. OVERALL PROJECT STRUCTURE

### Repository Layout
```
OpenHands/
├── openhands/                  # Core Python backend (FastAPI-based)
│   ├── app_server/            # Application server logic
│   ├── server/                # WebSocket & HTTP server with routing
│   ├── controller/            # Agent controller and state management
│   ├── runtime/               # Execution runtime (Docker/Process/Remote)
│   ├── events/                # Event stream and messaging system
│   ├── storage/               # Data persistence (conversations, settings, secrets)
│   ├── core/                  # Core configuration and logging
│   ├── llm/                   # Language model integration (LiteLLM)
│   ├── integrations/          # Third-party integrations (git, auth, etc)
│   ├── microagent/            # Microagent support
│   ├── memory/                # Agent memory systems
│   ├── agenthub/              # Pre-built agent registry
│   └── utils/                 # Utility functions
│
├── frontend/                  # React TypeScript UI
│   └── src/
│       ├── components/features/  # Feature components
│       │   ├── chat/           # Chat interface
│       │   ├── conversation/   # Conversation management
│       │   ├── settings/       # Settings panels
│       │   ├── terminal/       # Terminal UI
│       │   ├── files/          # File explorer
│       │   ├── analytics/      # Analytics display
│       │   └── ...
│       ├── api/                # API client services
│       ├── routes/             # Page routes
│       ├── stores/             # State management
│       └── services/           # Business logic services
│
├── containers/                # Docker configurations
│   ├── app/                  # Main application Dockerfile
│   ├── runtime/              # Sandbox runtime image
│   └── dev/                  # Development container
│
├── kind/                     # Kubernetes manifests
│   └── manifests/            # K8s deployment specs
│
├── enterprise/               # Enterprise features (SaaS, auth, etc)
│
├── openhands-cli/            # CLI interface package
├── openhands-ui/             # UI distribution package
├── evaluation/               # Evaluation framework
├── microagents/              # Microagent definitions
└── tests/                    # Comprehensive test suite

```

---

## 2. TECHNOLOGY STACK

### Backend
- **Framework**: FastAPI (async Python)
- **Server**: Uvicorn with WebSocket support
- **LLM Integration**: LiteLLM (supports 100+ LLM providers)
- **Runtime**: Docker, Process, Remote Sandbox support
- **Event System**: Custom EventStream for pub/sub messaging
- **Storage**: Local filesystem, S3, Google Cloud, Redis support
- **Database**: Event store pattern (conversation history)
- **Authentication**: JWT tokens, OAuth (enterprise)

### Frontend
- **Framework**: React 18+ with TypeScript
- **Build**: Vite with React Router
- **Styling**: Tailwind CSS
- **API Client**: Axios with custom wrappers
- **State Management**: React Context + custom hooks
- **Real-time**: WebSocket integration for live updates

### Deployment
- **Docker Compose**: Local multi-container setup
- **Kubernetes**: Kind cluster manifests for K8s deployment
- **nginx**: Reverse proxy configuration

---

## 3. REFERENCE SEARCH: "HUMMINGBOT" IN CODEBASE

**Result**: No existing references to "hummingbot" found in the codebase.

This is a greenfield opportunity - the integration is completely new and you can design the component without compatibility concerns with existing code.

---

## 4. DEPLOYMENT CONFIGURATION & INFRASTRUCTURE

### Docker Deployment
**Location**: `/home/user/OpenHands/docker-compose.yml`
- Single service: `openhands` container
- Mounts Docker socket for nested container execution
- Volume mounts for workspace and state persistence
- Environment variables for configuration
- Port 3000 for web UI

**Key Environment Variables**:
```
SANDBOX_RUNTIME_CONTAINER_IMAGE    # Runtime image reference
WORKSPACE_MOUNT_PATH               # Host workspace mount
SANDBOX_USER_ID                    # Optional non-root user
```

**Main Application Dockerfile**: `/home/user/OpenHands/containers/app/Dockerfile`

### Kubernetes Deployment
**Location**: `/home/user/OpenHands/kind/manifests/`
- **deployment.yaml**: Pod specifications
- **nginx.yaml**: Ingress controller (nginx)
- **service.yaml**: K8s service definition
- **role.yaml** & **roleBinding.yaml**: RBAC configuration

This is used for cloud deployments and multi-tenant scenarios.

---

## 5. BACKEND/API ARCHITECTURE

### Server Entry Point
**Main FastAPI App**: `/home/user/OpenHands/openhands/server/app.py`

```python
app = FastAPI(
    title='OpenHands',
    description='OpenHands: Code Less, Make More',
)
```

### API Routes Structure
**Location**: `/home/user/OpenHands/openhands/server/routes/`

Key route modules:
1. **conversation.py** (14KB) - Chat and task execution endpoints
2. **manage_conversations.py** (51KB) - Conversation lifecycle, history, export
3. **files.py** (11KB) - File upload/download endpoints
4. **settings.py** (8KB) - User settings management
5. **secrets.py** (13KB) - Secrets/credentials management
6. **git.py** (14KB) - Git operations
7. **feedback.py** (2.5KB) - Feedback collection
8. **health.py** (386B) - Health check endpoints
9. **trajectory.py** (1.7KB) - Agent trajectory/history endpoints
10. **security.py** (1.2KB) - Security analysis endpoints

### Request/Response Flow
```
Client Request
    ↓
FastAPI Router → API Dependencies Injection
    ↓
Handler Function
    ↓
Service Layer (ConversationService, SandboxService)
    ↓
EventStream (pub/sub messaging)
    ↓
Runtime (Docker/Process/Remote Sandbox)
    ↓
Response to Client
```

### Key Service Classes

**ConversationManager** (`/openhands/server/shared.py`)
- Manages multiple concurrent WebSocket sessions
- Routes messages to correct conversation
- Handles session cleanup

**AgentSession** (`/openhands/server/session/agent_session.py`)
- Manages lifecycle of agent within a session
- Creates runtime environment
- Initializes agent controller
- Manages event stream

**ConversationService** (`/openhands/server/services/conversation_service.py`)
- Creates new conversations
- Manages conversation state
- Handles conversation initialization

### Application Server Layer
**Location**: `/home/user/OpenHands/openhands/app_server/`

Additional application-level services:
- AppConversationService: High-level conversation management
- SandboxService: Sandbox provisioning and lifecycle
- EventCallbackService: Event processing hooks
- AuthenticationService: JWT and provider authentication

---

## 6. FRONTEND STRUCTURE

### Main Directory Organization
**Location**: `/home/user/OpenHands/frontend/src/`

```
src/
├── components/
│   ├── features/              # Feature-specific components (main UI)
│   │   ├── chat/             # Chat display and input
│   │   ├── conversation/     # Conversation panels
│   │   ├── conversation-panel/ # Sidebar panel management
│   │   ├── settings/         # Settings UI (8 sub-modules)
│   │   ├── terminal/         # Terminal emulator
│   │   ├── browser/          # Browser preview
│   │   ├── files/            # File explorer
│   │   ├── home/             # Home page/launcher
│   │   ├── analytics/        # Analytics display
│   │   ├── feedback/         # Feedback collection
│   │   ├── trajectory/       # Agent trajectory visualization
│   │   ├── markdown/         # Markdown rendering
│   │   ├── diff-viewer/      # Code diff display
│   │   ├── context-menu/     # Context menus
│   │   ├── microagent-management/ # Microagent UI
│   │   └── ... (27 feature modules total)
│   └── shared/               # Shared UI components
│
├── api/                       # API client services
│   ├── conversation-service/  # Conversation API
│   ├── git-service/          # Git API
│   ├── sandbox-service/      # Sandbox management API
│   ├── event-service/        # Event polling API
│   ├── settings-service/     # Settings API (client-side)
│   ├── user-service/         # User profile API
│   └── auth-service/         # Authentication API
│
├── routes/                    # Page-level routes
├── stores/                    # Global state management
├── services/                  # Business logic services
├── hooks/                     # Custom React hooks
├── context/                   # React Context providers
├── types/                     # TypeScript type definitions
└── ui/                        # Low-level UI components

```

### API Client Services
**Location**: `/home/user/OpenHands/frontend/src/api/`

Each service follows pattern:
```typescript
// *-service.api.ts    - HTTP/WebSocket calls
// *-service.types.ts  - TypeScript interfaces
```

Services include:
- ConversationService - WebSocket and REST conversation API
- EventService - Server-sent events for real-time updates
- GitService - Git operations
- SandboxService - Sandbox status and operations
- SettingsService - Configuration management
- AuthService - Authentication and authorization

### Feature Components (27 Modules)
Major features available:
- Chat interface with message history
- Conversation management and switching
- Real-time terminal emulation
- File explorer and editor integration
- Settings panels (LLM, Git, MCP, API keys, etc)
- Browser preview
- Diff viewer for code changes
- Agent trajectory/history visualization
- Analytics and metrics display
- Feedback collection

---

## 7. EVENT STREAM & MESSAGING ARCHITECTURE

### Core Event System
**Location**: `/home/user/OpenHands/openhands/events/`

**EventStream** is the backbone:
- Pub/Sub messaging for all components
- Actions: requests from client/agent
- Observations: responses from runtime

### Event Types

**Actions**:
- `initialize` - Initialize agent
- `start` - Start new task
- `read` - Read file
- `write` - Write file
- `run` - Execute command
- `browse` - Web browsing
- `think` - Agent reasoning
- `finish` - Task completion

**Observations**:
- `read` - File content result
- `browse` - HTML content result
- `run` - Command output
- `chat` - User messages
- `agent_state_changed` - Agent status updates

**Data Models**: 
- `/openhands/events/action/` - Action definitions
- `/openhands/events/observation/` - Observation definitions

---

## 8. STORAGE & DATA PERSISTENCE

### Storage Modules
**Location**: `/home/user/OpenHands/openhands/storage/`

```
storage/
├── conversation/              # Conversation history
│   └── conversation_store.py  # Abstract store interface
├── data_models/              # ORM-like models
├── settings/                 # User settings storage
├── secrets/                  # Encrypted credentials
├── google_cloud.py           # GCP backend
├── s3.py                     # AWS S3 backend
├── local.py                  # Local filesystem
└── web_hook.py               # Webhook callbacks
```

### Supported Backends
1. **Local Filesystem**: Default for development
2. **S3**: AWS S3 compatible storage
3. **Google Cloud**: Cloud Storage and Firestore
4. **SQLite/PostgreSQL**: Via enterprise layer
5. **Redis**: Caching and session management

### Data Models
- **ConversationMetadata**: Conversation information (title, status, timestamps)
- **ConversationStatus**: Running, completed, failed, etc.
- **EventStore**: Immutable event log (all actions and observations)
- **Settings**: User configuration
- **Secrets**: Encrypted credentials

---

## 9. CORE MODULES & COMPONENTS

### Controller - Agent Orchestration
**Location**: `/home/user/OpenHands/openhands/controller/`

**AgentController** (56KB):
- Main orchestration engine
- Initializes agent instance
- Manages execution loop
- Handles state transitions
- Coordinates with runtime

**Components**:
- State machine management
- Event handling
- Agent lifecycle

### Runtime - Code Execution
**Location**: `/home/user/OpenHands/openhands/runtime/`

**Base Runtime** (47KB):
- Executes commands in sandbox
- File I/O operations
- Process management
- Browser automation

**Implementation Types**:
- `DockerRuntime` - Docker container sandbox
- `ProcessRuntime` - Local process execution
- `RemoteRuntime` - Remote sandbox server
- `BrowserRuntime` - Playwright-based browsing

**Sandbox Interfaces**:
- Command execution
- File operations
- Terminal emulation
- Browser automation
- Environment setup

### LLM Integration
**Location**: `/home/user/OpenHands/openhands/llm/`

Uses **LiteLLM** for provider abstraction:
- Supports 100+ LLM providers
- OpenAI, Anthropic, Gemini, Azure, etc.
- Streaming and non-streaming
- Cost tracking
- Token counting

### Core Configuration
**Location**: `/home/user/OpenHands/openhands/core/`

- Logger setup (structured logging)
- Configuration loading
- Message formatting
- Schema definitions

---

## 10. CONVERSATION MANAGEMENT DEEP DIVE

### Full Conversation Lifecycle

1. **Creation** - User starts new task
   - Route: `POST /api/conversations`
   - Creates ConversationMetadata
   - Initializes EventStore
   - Creates AgentSession

2. **Execution** - Agent processes task
   - WebSocket: `ws://host/ws/{conversation_id}`
   - EventStream pub/sub
   - Actions → Runtime → Observations

3. **Persistence** - Events stored
   - ConversationStore saves all events
   - Metadata updated periodically
   - Snapshots for recovery

4. **Querying** - Retrieve conversation data
   - Route: `GET /api/conversations/{id}`
   - Route: `GET /api/conversations` (list)
   - Filters and pagination supported

5. **Export/Archive** - Save conversation
   - Route: `POST /api/conversations/{id}/export`
   - Export to JSON, markdown, etc.

### Related Routes
```python
POST   /api/conversations              # Create conversation
GET    /api/conversations              # List all
GET    /api/conversations/{id}         # Get details
PUT    /api/conversations/{id}         # Update (title, etc)
DELETE /api/conversations/{id}         # Archive/delete
POST   /api/conversations/{id}/export  # Export conversation
GET    /api/conversations/{id}/events  # Get event history
```

---

## 11. CURRENT GAPS & OPPORTUNITIES

### What OpenHands Has
- Rich chat interface
- File management
- Code execution
- Settings management
- Conversation history
- Event-based architecture

### What's Missing (Opportunities for "Center")
1. **Metrics & Analytics**
   - Agent performance metrics
   - Task success rates
   - Token usage tracking
   - Latency metrics
   - Error rates

2. **Debug & Analysis**
   - Event stream inspection
   - Prompt/response logging
   - Execution traces
   - Performance profiling
   - Error diagnosis

3. **Research Tools**
   - Batch evaluation
   - A/B testing support
   - Agent behavior analysis
   - Dataset management
   - Experiment tracking

4. **Scripting & Automation**
   - Batch task execution
   - Scheduled tasks
   - Workflow automation
   - API scripting

---

## 12. ARCHITECTURE RECOMMENDATIONS FOR HUMMINGBOT CENTER

### Option A: Sidebar Panel Extension (Lightweight, Quick)

**Location**: Create new feature component at `/frontend/src/components/features/hummingbot-center/`

**Architecture**:
```
Frontend: New "Hummingbot Center" tab in conversation panel
    ↓
New API Endpoints: `/api/hummingbot/metrics`, `/api/hummingbot/debug`, etc.
    ↓
Backend Service Layer: New service in `/openhands/server/services/`
    ↓
EventStream Integration: Listen to conversation events
    ↓
Storage Layer: Persist metrics in conversation storage
```

**Pros**:
- Minimal changes to core
- Fast implementation
- Reuses existing UI framework
- Easy deployment

**Cons**:
- Limited to single conversation view
- Less isolation

### Option B: Workspace Module (Recommended)

**Location**: Create new module at `/openhands/center/` with:

```
openhands/center/
├── api/                      # FastAPI routers
│   ├── metrics_router.py    # Metrics endpoints
│   ├── debug_router.py      # Debug/analysis endpoints
│   ├── research_router.py   # Research tools endpoints
│   └── scripting_router.py  # Scripting endpoints
├── services/                 # Business logic
│   ├── metrics_service.py   # Metrics collection
│   ├── event_analyzer.py    # Event analysis
│   ├── profiler.py          # Performance profiling
│   └── experiment_manager.py # Experiment tracking
├── models/                   # Data models
│   ├── metric_model.py
│   ├── debug_event.py
│   └── experiment.py
└── storage/                  # Persistence
    └── center_store.py       # Center-specific storage
```

**Frontend**: `/frontend/src/components/features/hummingbot-center/`

**Integration Points**:
1. Hook into EventStream for all events
2. Create new conversation-agnostic workspace views
3. Add new tab in main UI
4. Extend storage layer for metrics

**Pros**:
- Clean separation of concerns
- Scalable architecture
- Reusable across conversations
- Can operate independently
- Clear API boundaries

**Cons**:
- More development effort
- Requires careful integration

### Option C: Full Center Application (Enterprise)

Separate application that:
- Connects to OpenHands via its API
- Monitors multiple conversations
- Provides dashboard interface
- Aggregates metrics
- Runs batch operations

**Pros**:
- Complete separation
- Can scale independently
- Monitor multiple OpenHands instances

**Cons**:
- Highest effort
- Requires separate deployment

---

## 13. IMPLEMENTATION ROADMAP FOR HUMMINGBOT CENTER

### Phase 1: Core Infrastructure (Week 1-2)

**Backend**:
1. Create `/openhands/center/` module structure
2. Implement metrics collection service
3. Create data models for metrics/events
4. Extend storage to support center data
5. Add API routers for center endpoints

**Frontend**:
1. Create `/frontend/src/components/features/hummingbot-center/`
2. Design panel/tab component
3. Create API client for center endpoints
4. Add routing for center pages

### Phase 2: Metrics & Analytics (Week 2-3)

**Implement**:
1. Token usage tracking
2. Request latency metrics
3. Task success/failure rates
4. Error rate tracking
5. Performance graphs

**Features**:
- Real-time metrics dashboard
- Historical data visualization
- Export capabilities

### Phase 3: Debug & Analysis (Week 3-4)

**Implement**:
1. Event stream inspector
2. Prompt/response logging
3. Execution trace viewer
4. Performance profiler
5. Error diagnosis tools

### Phase 4: Research Tools (Week 4-5)

**Implement**:
1. Experiment manager
2. Batch task runner
3. Dataset management
4. A/B testing framework

### Phase 5: Scripting & Automation (Week 5-6)

**Implement**:
1. Python script runner
2. Task scheduling
3. Workflow automation
4. API client examples

---

## 14. TECHNICAL INTEGRATION DETAILS

### EventStream Integration
The center should subscribe to all events:

```python
# In center_service.py
event_stream.subscribe(
    lambda event: metrics_service.process_event(event),
    filter_=lambda e: True  # Subscribe to all events
)
```

### Storage Integration
Add center-specific storage:

```python
# Extend ConversationStore to include center data
conversation_store.save_center_data(
    conversation_id, 
    metrics, 
    debug_data
)
```

### API Integration
New route group:

```python
# In openhands/server/app.py
from openhands.center.api import metrics_router, debug_router

app.include_router(metrics_router)
app.include_router(debug_router)
```

---

## 15. KEY FILE REFERENCES

### Backend Critical Files
- `/openhands/server/app.py` - Main FastAPI setup
- `/openhands/server/routes/manage_conversations.py` - Conversation management patterns
- `/openhands/server/routes/conversation.py` - Chat/execution patterns
- `/openhands/controller/agent_controller.py` - Agent execution loop
- `/openhands/events/event_store.py` - Event persistence
- `/openhands/runtime/base.py` - Runtime/sandbox interface

### Frontend Critical Files
- `/frontend/src/api/` - API client patterns
- `/frontend/src/components/features/conversation/` - Conversation UI patterns
- `/frontend/src/components/features/settings/` - Settings UI patterns
- `/frontend/src/routes/conversation.tsx` - Main conversation route

### Configuration
- `/pyproject.toml` - Python dependencies
- `/frontend/package.json` - Frontend dependencies
- `docker-compose.yml` - Local deployment
- `/kind/manifests/` - Kubernetes manifests

---

## 16. DEVELOPMENT SETUP

### Backend Development
```bash
# Install dependencies
make build

# Run backend only
make start-backend

# Backend runs on http://localhost:3000/api
```

### Frontend Development
```bash
# Run frontend only
make start-frontend

# Frontend runs on http://localhost:3001
```

### Full Stack
```bash
make run  # Both backend and frontend
```

### Testing
```bash
# Unit tests
poetry run pytest ./tests/unit/test_*.py
```

---

## 17. DEPLOYMENT CONSIDERATIONS

### Docker
- Center module needs to be included in main Dockerfile
- New environment variables for center configuration
- Consider separate center sidecar container for heavy analysis

### Kubernetes
- Add center service to k8s manifests
- Consider separate pod for metrics collection
- Storage class for persistent metrics

### Enterprise
- Leverage `/enterprise/` patterns for multi-tenant support
- Add center data to tenant isolation
- Consider separate database tables for center data

---

## SUMMARY & RECOMMENDATION

**Recommended Approach**: **Option B - Workspace Module**

This provides:
1. Clean separation of the center from core OpenHands
2. Ability to expand without impacting main application
3. Clear API boundaries for future enhancements
4. Easy to test and maintain
5. Scalable to monitor multiple conversations
6. Can eventually become separate service if needed

**Next Steps**:
1. Design Center API schema
2. Create data models for metrics/experiments
3. Implement event collector service
4. Build frontend dashboard
5. Add batch execution engine
6. Integrate research tools

**Estimated Timeline**: 4-6 weeks for full implementation
**Complexity**: Medium (assumes familiarity with FastAPI and React)
**Risk**: Low (module is isolated from core functionality)

