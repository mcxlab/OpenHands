"""Service for script execution and automation."""

import asyncio
import subprocess
import uuid
from datetime import datetime
from typing import Any

from openhands.center.config import center_config
from openhands.center.models.script_model import (
    ScheduledTask,
    Script,
    ScriptExecution,
    ScriptLanguage,
    ScriptStatus,
)
from openhands.center.storage.script_store import ScriptStore


class ScriptService:
    """Service for script execution and automation."""

    def __init__(self, store: ScriptStore | None = None):
        """Initialize script service."""
        self.store = store or ScriptStore()
        self._running_executions: dict[str, asyncio.Task] = {}

    def create_script(
        self,
        name: str,
        description: str,
        language: ScriptLanguage,
        content: str,
        author: str | None = None,
        tags: list[str] | None = None,
        parameters: dict[str, Any] | None = None,
        environment: dict[str, str] | None = None,
    ) -> Script:
        """Create a new script."""
        script = Script(
            id=str(uuid.uuid4()),
            name=name,
            description=description,
            language=language,
            content=content,
            author=author,
            tags=tags or [],
            parameters=parameters or {},
            environment=environment or {},
        )

        self.store.save_script(script)
        return script

    def get_script(self, script_id: str) -> Script | None:
        """Get a script by ID."""
        return self.store.load_script(script_id)

    def list_scripts(self, tag: str | None = None) -> list[Script]:
        """List all scripts."""
        return self.store.list_scripts(tag)

    def update_script(self, script: Script) -> bool:
        """Update a script."""
        script.updated_at = datetime.utcnow()
        return self.store.save_script(script)

    def delete_script(self, script_id: str) -> bool:
        """Delete a script."""
        return self.store.delete_script(script_id)

    async def execute_script(
        self,
        script_id: str,
        parameters: dict[str, Any] | None = None,
        triggered_by: str | None = None,
    ) -> ScriptExecution:
        """Execute a script asynchronously."""
        script = self.store.load_script(script_id)
        if not script:
            raise ValueError(f'Script {script_id} not found')

        execution = ScriptExecution(
            id=str(uuid.uuid4()),
            script_id=script_id,
            parameters=parameters or {},
            triggered_by=triggered_by,
        )

        self.store.save_execution(execution)

        # Update status to running
        execution.status = ScriptStatus.RUNNING
        self.store.save_execution(execution)

        try:
            start_time = datetime.utcnow()

            if script.language == ScriptLanguage.PYTHON:
                result = await self._execute_python(script, execution.parameters)
            elif script.language == ScriptLanguage.BASH:
                result = await self._execute_bash(script, execution.parameters)
            elif script.language == ScriptLanguage.JAVASCRIPT:
                result = await self._execute_javascript(script, execution.parameters)
            else:
                raise ValueError(f'Unsupported language: {script.language}')

            end_time = datetime.utcnow()
            runtime_ms = (end_time - start_time).total_seconds() * 1000

            execution.completed_at = end_time
            execution.runtime_ms = runtime_ms
            execution.output = result.get('output', '')
            execution.error = result.get('error')
            execution.exit_code = result.get('exit_code', 0)
            execution.status = (
                ScriptStatus.COMPLETED
                if result.get('exit_code', 0) == 0
                else ScriptStatus.FAILED
            )

        except asyncio.TimeoutError:
            execution.status = ScriptStatus.TIMEOUT
            execution.error = 'Script execution timed out'
            execution.completed_at = datetime.utcnow()

        except Exception as e:
            execution.status = ScriptStatus.FAILED
            execution.error = str(e)
            execution.completed_at = datetime.utcnow()

        self.store.save_execution(execution)
        return execution

    def get_execution(self, execution_id: str) -> ScriptExecution | None:
        """Get a script execution by ID."""
        return self.store.load_execution(execution_id)

    def list_executions(
        self, script_id: str | None = None, limit: int = 100
    ) -> list[ScriptExecution]:
        """List script executions."""
        return self.store.list_executions(script_id, limit)

    def create_scheduled_task(
        self,
        name: str,
        description: str,
        script_id: str,
        schedule: str,
        parameters: dict[str, Any] | None = None,
    ) -> ScheduledTask:
        """Create a scheduled task."""
        task = ScheduledTask(
            id=str(uuid.uuid4()),
            name=name,
            description=description,
            script_id=script_id,
            schedule=schedule,
            parameters=parameters or {},
        )

        self.store.save_scheduled_task(task)
        return task

    def get_scheduled_task(self, task_id: str) -> ScheduledTask | None:
        """Get a scheduled task by ID."""
        return self.store.load_scheduled_task(task_id)

    def list_scheduled_tasks(
        self, enabled_only: bool = False
    ) -> list[ScheduledTask]:
        """List scheduled tasks."""
        return self.store.list_scheduled_tasks(enabled_only)

    def update_scheduled_task(self, task: ScheduledTask) -> bool:
        """Update a scheduled task."""
        task.updated_at = datetime.utcnow()
        return self.store.save_scheduled_task(task)

    def delete_scheduled_task(self, task_id: str) -> bool:
        """Delete a scheduled task."""
        return self.store.delete_scheduled_task(task_id)

    async def _execute_python(
        self, script: Script, parameters: dict[str, Any]
    ) -> dict[str, Any]:
        """Execute a Python script."""
        # In a real implementation, use a sandbox or restricted environment
        try:
            # Create a temporary file with the script
            import tempfile

            with tempfile.NamedTemporaryFile(
                mode='w', suffix='.py', delete=False
            ) as f:
                f.write(script.content)
                script_path = f.name

            # Execute with timeout
            env = {**script.environment}
            process = await asyncio.create_subprocess_exec(
                'python3',
                script_path,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env,
            )

            stdout, stderr = await asyncio.wait_for(
                process.communicate(), timeout=center_config.scripting_timeout_seconds
            )

            return {
                'output': stdout.decode('utf-8') if stdout else '',
                'error': stderr.decode('utf-8') if stderr else None,
                'exit_code': process.returncode,
            }

        except Exception as e:
            return {'output': '', 'error': str(e), 'exit_code': 1}

    async def _execute_bash(
        self, script: Script, parameters: dict[str, Any]
    ) -> dict[str, Any]:
        """Execute a Bash script."""
        try:
            env = {**script.environment}
            process = await asyncio.create_subprocess_shell(
                script.content,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env,
            )

            stdout, stderr = await asyncio.wait_for(
                process.communicate(), timeout=center_config.scripting_timeout_seconds
            )

            return {
                'output': stdout.decode('utf-8') if stdout else '',
                'error': stderr.decode('utf-8') if stderr else None,
                'exit_code': process.returncode,
            }

        except Exception as e:
            return {'output': '', 'error': str(e), 'exit_code': 1}

    async def _execute_javascript(
        self, script: Script, parameters: dict[str, Any]
    ) -> dict[str, Any]:
        """Execute a JavaScript script using Node.js."""
        try:
            env = {**script.environment}
            process = await asyncio.create_subprocess_exec(
                'node',
                '-e',
                script.content,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env,
            )

            stdout, stderr = await asyncio.wait_for(
                process.communicate(), timeout=center_config.scripting_timeout_seconds
            )

            return {
                'output': stdout.decode('utf-8') if stdout else '',
                'error': stderr.decode('utf-8') if stderr else None,
                'exit_code': process.returncode,
            }

        except Exception as e:
            return {'output': '', 'error': str(e), 'exit_code': 1}
