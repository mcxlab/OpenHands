"""API router for scripting and automation endpoints."""

from typing import Any

from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from pydantic import BaseModel

from openhands.center.models.script_model import ScriptLanguage
from openhands.center.services.script_service import ScriptService

script_router = APIRouter()

# Global service instance
_script_service: ScriptService | None = None


def get_script_service() -> ScriptService:
    """Get or create script service instance."""
    global _script_service
    if _script_service is None:
        _script_service = ScriptService()
    return _script_service


class CreateScriptRequest(BaseModel):
    """Request model for creating a script."""

    name: str
    description: str
    language: ScriptLanguage
    content: str
    author: str | None = None
    tags: list[str] | None = None
    parameters: dict[str, Any] | None = None
    environment: dict[str, str] | None = None


class ExecuteScriptRequest(BaseModel):
    """Request model for executing a script."""

    script_id: str
    parameters: dict[str, Any] | None = None
    triggered_by: str | None = None


class CreateScheduledTaskRequest(BaseModel):
    """Request model for creating a scheduled task."""

    name: str
    description: str
    script_id: str
    schedule: str  # Cron expression
    parameters: dict[str, Any] | None = None


@script_router.get('/scripts')
async def list_scripts(
    tag: str | None = Query(None, description='Filter by tag'),
) -> list[dict[str, Any]]:
    """List all scripts."""
    service = get_script_service()
    scripts = service.list_scripts(tag)
    return [s.model_dump() for s in scripts]


@script_router.get('/scripts/{script_id}')
async def get_script(script_id: str) -> dict[str, Any]:
    """Get a script by ID."""
    service = get_script_service()
    script = service.get_script(script_id)
    if not script:
        raise HTTPException(status_code=404, detail='Script not found')
    return script.model_dump()


@script_router.post('/scripts')
async def create_script(request: CreateScriptRequest) -> dict[str, Any]:
    """Create a new script."""
    service = get_script_service()
    script = service.create_script(
        name=request.name,
        description=request.description,
        language=request.language,
        content=request.content,
        author=request.author,
        tags=request.tags,
        parameters=request.parameters,
        environment=request.environment,
    )
    return script.model_dump()


@script_router.put('/scripts/{script_id}')
async def update_script(script_id: str, request: CreateScriptRequest) -> dict[str, str]:
    """Update a script."""
    service = get_script_service()
    script = service.get_script(script_id)
    if not script:
        raise HTTPException(status_code=404, detail='Script not found')

    # Update fields
    script.name = request.name
    script.description = request.description
    script.language = request.language
    script.content = request.content
    script.author = request.author
    script.tags = request.tags or []
    script.parameters = request.parameters or {}
    script.environment = request.environment or {}

    success = service.update_script(script)
    if not success:
        raise HTTPException(status_code=500, detail='Failed to update script')

    return {'status': 'updated'}


@script_router.delete('/scripts/{script_id}')
async def delete_script(script_id: str) -> dict[str, str]:
    """Delete a script."""
    service = get_script_service()
    success = service.delete_script(script_id)
    if not success:
        raise HTTPException(status_code=404, detail='Script not found')
    return {'status': 'deleted'}


@script_router.post('/execute')
async def execute_script(
    request: ExecuteScriptRequest, background_tasks: BackgroundTasks
) -> dict[str, Any]:
    """Execute a script asynchronously."""
    service = get_script_service()

    # Start execution in background
    async def run_script():
        await service.execute_script(
            script_id=request.script_id,
            parameters=request.parameters,
            triggered_by=request.triggered_by,
        )

    background_tasks.add_task(run_script)

    return {
        'status': 'started',
        'message': 'Script execution started in background',
    }


@script_router.get('/executions')
async def list_executions(
    script_id: str | None = Query(None, description='Filter by script ID'),
    limit: int = Query(100, description='Maximum number of executions'),
) -> list[dict[str, Any]]:
    """List script executions."""
    service = get_script_service()
    executions = service.list_executions(script_id, limit)
    return [e.model_dump() for e in executions]


@script_router.get('/executions/{execution_id}')
async def get_execution(execution_id: str) -> dict[str, Any]:
    """Get a script execution by ID."""
    service = get_script_service()
    execution = service.get_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail='Execution not found')
    return execution.model_dump()


@script_router.get('/scheduled')
async def list_scheduled_tasks(
    enabled_only: bool = Query(False, description='Show only enabled tasks'),
) -> list[dict[str, Any]]:
    """List scheduled tasks."""
    service = get_script_service()
    tasks = service.list_scheduled_tasks(enabled_only)
    return [t.model_dump() for t in tasks]


@script_router.get('/scheduled/{task_id}')
async def get_scheduled_task(task_id: str) -> dict[str, Any]:
    """Get a scheduled task by ID."""
    service = get_script_service()
    task = service.get_scheduled_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail='Scheduled task not found')
    return task.model_dump()


@script_router.post('/scheduled')
async def create_scheduled_task(request: CreateScheduledTaskRequest) -> dict[str, Any]:
    """Create a scheduled task."""
    service = get_script_service()
    task = service.create_scheduled_task(
        name=request.name,
        description=request.description,
        script_id=request.script_id,
        schedule=request.schedule,
        parameters=request.parameters,
    )
    return task.model_dump()


@script_router.delete('/scheduled/{task_id}')
async def delete_scheduled_task(task_id: str) -> dict[str, str]:
    """Delete a scheduled task."""
    service = get_script_service()
    success = service.delete_scheduled_task(task_id)
    if not success:
        raise HTTPException(status_code=404, detail='Scheduled task not found')
    return {'status': 'deleted'}
