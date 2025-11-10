"""Data models for research and experimentation."""

from datetime import datetime
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field


class ExperimentStatus(str, Enum):
    """Status of an experiment."""

    PENDING = 'pending'
    RUNNING = 'running'
    COMPLETED = 'completed'
    FAILED = 'failed'
    CANCELLED = 'cancelled'


class Experiment(BaseModel):
    """Research experiment definition."""

    id: str
    name: str
    description: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    status: ExperimentStatus = ExperimentStatus.PENDING
    config: dict[str, Any] = Field(default_factory=dict)
    # Experiment parameters
    model: str
    temperature: float = 0.0
    max_tokens: int | None = None
    system_prompt: str | None = None
    # Dataset and tasks
    dataset_id: str | None = None
    tasks: list[str] = Field(default_factory=list)  # Task IDs
    # Results
    total_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    results_summary: dict[str, Any] = Field(default_factory=dict)


class ExperimentResult(BaseModel):
    """Result from a single experiment task."""

    id: str
    experiment_id: str
    task_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    success: bool
    output: str
    tokens: dict[str, int] = Field(default_factory=dict)
    latency_ms: float
    cost_usd: float
    metadata: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None


class BatchTask(BaseModel):
    """Batch task for parallel execution."""

    id: str
    experiment_id: str | None = None
    name: str
    prompt: str
    config: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    status: ExperimentStatus = ExperimentStatus.PENDING
    result_id: str | None = None


class Dataset(BaseModel):
    """Dataset for experiments."""

    id: str
    name: str
    description: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    tasks: list[dict[str, Any]] = Field(default_factory=list)
    total_items: int = 0
    metadata: dict[str, Any] = Field(default_factory=dict)
