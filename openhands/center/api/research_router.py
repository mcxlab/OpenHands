"""API router for research and experimentation endpoints."""

from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from openhands.center.models.research_model import ExperimentStatus
from openhands.center.services.experiment_service import ExperimentService

research_router = APIRouter()

# Global service instance
_experiment_service: ExperimentService | None = None


def get_experiment_service() -> ExperimentService:
    """Get or create experiment service instance."""
    global _experiment_service
    if _experiment_service is None:
        _experiment_service = ExperimentService()
    return _experiment_service


class CreateExperimentRequest(BaseModel):
    """Request model for creating an experiment."""

    name: str
    description: str
    model: str
    config: dict[str, Any] | None = None
    dataset_id: str | None = None
    temperature: float = 0.0
    max_tokens: int | None = None
    system_prompt: str | None = None


class CreateBatchTasksRequest(BaseModel):
    """Request model for creating batch tasks."""

    experiment_id: str
    tasks: list[dict[str, Any]]


class RecordResultRequest(BaseModel):
    """Request model for recording an experiment result."""

    experiment_id: str
    task_id: str
    success: bool
    output: str
    tokens: dict[str, int]
    latency_ms: float
    cost_usd: float
    metadata: dict[str, Any] | None = None
    error: str | None = None


class CreateDatasetRequest(BaseModel):
    """Request model for creating a dataset."""

    name: str
    description: str
    tasks: list[dict[str, Any]]
    metadata: dict[str, Any] | None = None


@research_router.get('/experiments')
async def list_experiments() -> list[dict[str, Any]]:
    """List all experiments."""
    service = get_experiment_service()
    experiments = service.list_experiments()
    return [exp.model_dump() for exp in experiments]


@research_router.get('/experiments/{experiment_id}')
async def get_experiment(experiment_id: str) -> dict[str, Any]:
    """Get an experiment by ID."""
    service = get_experiment_service()
    experiment = service.get_experiment(experiment_id)
    if not experiment:
        raise HTTPException(status_code=404, detail='Experiment not found')
    return experiment.model_dump()


@research_router.post('/experiments')
async def create_experiment(request: CreateExperimentRequest) -> dict[str, Any]:
    """Create a new experiment."""
    service = get_experiment_service()
    experiment = service.create_experiment(
        name=request.name,
        description=request.description,
        model=request.model,
        config=request.config,
        dataset_id=request.dataset_id,
        temperature=request.temperature,
        max_tokens=request.max_tokens,
        system_prompt=request.system_prompt,
    )
    return experiment.model_dump()


@research_router.patch('/experiments/{experiment_id}/status')
async def update_experiment_status(
    experiment_id: str, status: ExperimentStatus
) -> dict[str, str]:
    """Update experiment status."""
    service = get_experiment_service()
    success = service.update_experiment_status(experiment_id, status)
    if not success:
        raise HTTPException(status_code=404, detail='Experiment not found')
    return {'status': 'updated'}


@research_router.post('/batch')
async def create_batch_tasks(request: CreateBatchTasksRequest) -> dict[str, Any]:
    """Create batch tasks for an experiment."""
    service = get_experiment_service()
    tasks = service.create_batch_tasks(request.experiment_id, request.tasks)
    return {'created_count': len(tasks), 'tasks': [t.model_dump() for t in tasks]}


@research_router.get('/results/{experiment_id}')
async def get_results(experiment_id: str) -> list[dict[str, Any]]:
    """Get results for an experiment."""
    service = get_experiment_service()
    results = service.get_results(experiment_id)
    return [r.model_dump() for r in results]


@research_router.post('/results')
async def record_result(request: RecordResultRequest) -> dict[str, Any]:
    """Record an experiment result."""
    service = get_experiment_service()
    result = service.record_result(
        experiment_id=request.experiment_id,
        task_id=request.task_id,
        success=request.success,
        output=request.output,
        tokens=request.tokens,
        latency_ms=request.latency_ms,
        cost_usd=request.cost_usd,
        metadata=request.metadata,
        error=request.error,
    )
    return result.model_dump()


@research_router.post('/compare')
async def compare_experiments(experiment_ids: list[str]) -> dict[str, Any]:
    """Compare multiple experiments."""
    service = get_experiment_service()
    return service.compare_experiments(experiment_ids)


@research_router.get('/datasets')
async def list_datasets() -> list[dict[str, Any]]:
    """List all datasets."""
    service = get_experiment_service()
    datasets = service.list_datasets()
    return [ds.model_dump() for ds in datasets]


@research_router.get('/datasets/{dataset_id}')
async def get_dataset(dataset_id: str) -> dict[str, Any]:
    """Get a dataset by ID."""
    service = get_experiment_service()
    dataset = service.get_dataset(dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail='Dataset not found')
    return dataset.model_dump()


@research_router.post('/datasets')
async def create_dataset(request: CreateDatasetRequest) -> dict[str, Any]:
    """Create a new dataset."""
    service = get_experiment_service()
    dataset = service.create_dataset(
        name=request.name,
        description=request.description,
        tasks=request.tasks,
        metadata=request.metadata,
    )
    return dataset.model_dump()
