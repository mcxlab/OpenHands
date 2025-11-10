"""Data models for scripting and automation."""

from datetime import datetime
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field


class ScriptLanguage(str, Enum):
    """Supported script languages."""

    PYTHON = 'python'
    BASH = 'bash'
    JAVASCRIPT = 'javascript'


class ScriptStatus(str, Enum):
    """Status of script execution."""

    PENDING = 'pending'
    RUNNING = 'running'
    COMPLETED = 'completed'
    FAILED = 'failed'
    TIMEOUT = 'timeout'
    CANCELLED = 'cancelled'


class Script(BaseModel):
    """Script definition."""

    id: str
    name: str
    description: str
    language: ScriptLanguage
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    author: str | None = None
    tags: list[str] = Field(default_factory=list)
    parameters: dict[str, Any] = Field(default_factory=dict)
    environment: dict[str, str] = Field(default_factory=dict)


class ScriptExecution(BaseModel):
    """Script execution record."""

    id: str
    script_id: str
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: datetime | None = None
    status: ScriptStatus = ScriptStatus.PENDING
    parameters: dict[str, Any] = Field(default_factory=dict)
    output: str = ''
    error: str | None = None
    exit_code: int | None = None
    runtime_ms: float | None = None
    triggered_by: str | None = None  # user_id or 'schedule'


class ScheduledTask(BaseModel):
    """Scheduled task definition."""

    id: str
    name: str
    description: str
    script_id: str
    schedule: str  # Cron expression
    enabled: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_run: datetime | None = None
    next_run: datetime | None = None
    parameters: dict[str, Any] = Field(default_factory=dict)
    execution_history: list[str] = Field(default_factory=list)  # Execution IDs
