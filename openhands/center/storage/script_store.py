"""Storage for scripts and executions."""

from openhands.center.models.script_model import (
    ScheduledTask,
    Script,
    ScriptExecution,
)
from openhands.center.storage.center_store import LocalFileStore


class ScriptStore:
    """Store for scripts and executions."""

    def __init__(self, store: LocalFileStore | None = None):
        """Initialize script store."""
        from openhands.center.storage.center_store import CenterStore

        if store is None:
            center_store = CenterStore()
            store = center_store.get_script_store()
        self.store = store

    def save_script(self, script: Script) -> bool:
        """Save a script."""
        key = f'script_{script.id}'
        return self.store.save(key, script.model_dump())

    def load_script(self, script_id: str) -> Script | None:
        """Load a script."""
        key = f'script_{script_id}'
        data = self.store.load(key)
        if data:
            return Script(**data)
        return None

    def list_scripts(self, tag: str | None = None) -> list[Script]:
        """List all scripts, optionally filtered by tag."""
        keys = self.store.list_keys('script_')
        scripts = []

        for key in keys:
            data = self.store.load(key)
            if data:
                script = Script(**data)
                if tag is None or tag in script.tags:
                    scripts.append(script)

        # Sort by created_at descending
        scripts.sort(key=lambda x: x.created_at, reverse=True)
        return scripts

    def delete_script(self, script_id: str) -> bool:
        """Delete a script."""
        key = f'script_{script_id}'
        return self.store.delete(key)

    def save_execution(self, execution: ScriptExecution) -> bool:
        """Save a script execution."""
        key = f'exec_{execution.id}'
        return self.store.save(key, execution.model_dump())

    def load_execution(self, execution_id: str) -> ScriptExecution | None:
        """Load a script execution."""
        key = f'exec_{execution_id}'
        data = self.store.load(key)
        if data:
            return ScriptExecution(**data)
        return None

    def list_executions(
        self, script_id: str | None = None, limit: int = 100
    ) -> list[ScriptExecution]:
        """List script executions."""
        keys = self.store.list_keys('exec_')
        executions = []

        for key in keys:
            data = self.store.load(key)
            if data:
                execution = ScriptExecution(**data)
                if script_id is None or execution.script_id == script_id:
                    executions.append(execution)

        # Sort by started_at descending
        executions.sort(key=lambda x: x.started_at, reverse=True)
        return executions[:limit]

    def save_scheduled_task(self, task: ScheduledTask) -> bool:
        """Save a scheduled task."""
        key = f'sched_{task.id}'
        return self.store.save(key, task.model_dump())

    def load_scheduled_task(self, task_id: str) -> ScheduledTask | None:
        """Load a scheduled task."""
        key = f'sched_{task_id}'
        data = self.store.load(key)
        if data:
            return ScheduledTask(**data)
        return None

    def list_scheduled_tasks(self, enabled_only: bool = False) -> list[ScheduledTask]:
        """List scheduled tasks."""
        keys = self.store.list_keys('sched_')
        tasks = []

        for key in keys:
            data = self.store.load(key)
            if data:
                task = ScheduledTask(**data)
                if not enabled_only or task.enabled:
                    tasks.append(task)

        # Sort by created_at descending
        tasks.sort(key=lambda x: x.created_at, reverse=True)
        return tasks

    def delete_scheduled_task(self, task_id: str) -> bool:
        """Delete a scheduled task."""
        key = f'sched_{task_id}'
        return self.store.delete(key)
