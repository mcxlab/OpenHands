"""Data models for debug and analysis."""

from datetime import datetime
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field


class EventType(str, Enum):
    """Types of debug events."""

    PROMPT = 'prompt'
    RESPONSE = 'response'
    ACTION = 'action'
    OBSERVATION = 'observation'
    ERROR = 'error'
    TOOL_CALL = 'tool_call'
    SYSTEM = 'system'


class DebugEvent(BaseModel):
    """Debug event capturing detailed execution information."""

    id: str
    conversation_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    event_type: EventType
    model: str | None = None
    tokens: int | None = None
    latency_ms: float | None = None
    content_preview: str = ''  # First 500 chars
    content_url: str | None = None  # Full content stored separately
    metadata: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    stack_trace: str | None = None


class ExecutionTrace(BaseModel):
    """Execution trace for a conversation or task."""

    id: str
    conversation_id: str
    start_time: datetime
    end_time: datetime | None = None
    events: list[str] = Field(default_factory=list)  # Event IDs
    total_events: int = 0
    actions_taken: int = 0
    tools_used: list[str] = Field(default_factory=list)
    success: bool = True
    error_summary: str | None = None
    performance_profile: dict[str, Any] = Field(default_factory=dict)


class PromptLog(BaseModel):
    """Detailed prompt/response log."""

    id: str
    conversation_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    model: str
    system_prompt: str
    user_prompt: str
    assistant_response: str
    tokens: dict[str, int] = Field(default_factory=dict)  # input, output, total
    latency_ms: float
    metadata: dict[str, Any] = Field(default_factory=dict)
    tools_called: list[str] = Field(default_factory=list)
