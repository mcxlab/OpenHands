"""Service for research experiments and batch execution."""

import asyncio
import uuid
from datetime import datetime
from typing import Any, Callable

from openhands.center.config import center_config
from openhands.center.models.research_model import (
    BatchTask,
    Dataset,
    Experiment,
    ExperimentResult,
    ExperimentStatus,
)
from openhands.center.storage.experiment_store import ExperimentStore


class ExperimentService:
    """Service for research experiments and batch execution."""

    def __init__(self, store: ExperimentStore | None = None):
        """Initialize experiment service."""
        self.store = store or ExperimentStore()
        self._running_experiments: dict[str, Experiment] = {}

    def create_experiment(
        self,
        name: str,
        description: str,
        model: str,
        config: dict[str, Any] | None = None,
        dataset_id: str | None = None,
        temperature: float = 0.0,
        max_tokens: int | None = None,
        system_prompt: str | None = None,
    ) -> Experiment:
        """Create a new experiment."""
        experiment = Experiment(
            id=str(uuid.uuid4()),
            name=name,
            description=description,
            model=model,
            config=config or {},
            dataset_id=dataset_id,
            temperature=temperature,
            max_tokens=max_tokens,
            system_prompt=system_prompt,
        )

        self.store.save_experiment(experiment)
        return experiment

    def get_experiment(self, experiment_id: str) -> Experiment | None:
        """Get an experiment by ID."""
        return self.store.load_experiment(experiment_id)

    def list_experiments(self) -> list[Experiment]:
        """List all experiments."""
        return self.store.list_experiments()

    def update_experiment_status(
        self, experiment_id: str, status: ExperimentStatus
    ) -> bool:
        """Update experiment status."""
        experiment = self.store.load_experiment(experiment_id)
        if not experiment:
            return False

        experiment.status = status
        experiment.updated_at = datetime.utcnow()

        return self.store.save_experiment(experiment)

    def create_batch_tasks(
        self,
        experiment_id: str,
        tasks: list[dict[str, Any]],
    ) -> list[BatchTask]:
        """Create batch tasks for an experiment."""
        batch_tasks = []

        for task_data in tasks[: center_config.max_batch_size]:
            task = BatchTask(
                id=str(uuid.uuid4()),
                experiment_id=experiment_id,
                name=task_data.get('name', f'Task {len(batch_tasks) + 1}'),
                prompt=task_data['prompt'],
                config=task_data.get('config', {}),
            )
            self.store.save_batch_task(task)
            batch_tasks.append(task)

        # Update experiment
        experiment = self.store.load_experiment(experiment_id)
        if experiment:
            experiment.total_tasks = len(batch_tasks)
            experiment.tasks = [t.id for t in batch_tasks]
            self.store.save_experiment(experiment)

        return batch_tasks

    def record_result(
        self,
        experiment_id: str,
        task_id: str,
        success: bool,
        output: str,
        tokens: dict[str, int],
        latency_ms: float,
        cost_usd: float,
        metadata: dict[str, Any] | None = None,
        error: str | None = None,
    ) -> ExperimentResult:
        """Record an experiment result."""
        result = ExperimentResult(
            id=str(uuid.uuid4()),
            experiment_id=experiment_id,
            task_id=task_id,
            success=success,
            output=output,
            tokens=tokens,
            latency_ms=latency_ms,
            cost_usd=cost_usd,
            metadata=metadata or {},
            error=error,
        )

        self.store.save_result(result)

        # Update experiment progress
        experiment = self.store.load_experiment(experiment_id)
        if experiment:
            if success:
                experiment.completed_tasks += 1
            else:
                experiment.failed_tasks += 1

            # Update results summary
            results = self.store.list_results(experiment_id)
            experiment.results_summary = self._calculate_summary(results)

            self.store.save_experiment(experiment)

        return result

    def get_results(self, experiment_id: str) -> list[ExperimentResult]:
        """Get all results for an experiment."""
        return self.store.list_results(experiment_id)

    def compare_experiments(
        self, experiment_ids: list[str]
    ) -> dict[str, Any]:
        """Compare multiple experiments."""
        comparison = {
            'experiments': [],
            'summary': {
                'best_success_rate': None,
                'lowest_cost': None,
                'fastest_avg_latency': None,
            },
        }

        for exp_id in experiment_ids:
            experiment = self.store.load_experiment(exp_id)
            if not experiment:
                continue

            results = self.store.list_results(exp_id)
            summary = self._calculate_summary(results)

            comparison['experiments'].append(
                {
                    'id': exp_id,
                    'name': experiment.name,
                    'model': experiment.model,
                    'summary': summary,
                }
            )

        # Find best performers
        if comparison['experiments']:
            comparison['summary']['best_success_rate'] = max(
                comparison['experiments'],
                key=lambda x: x['summary'].get('success_rate', 0),
            )['id']
            comparison['summary']['lowest_cost'] = min(
                comparison['experiments'],
                key=lambda x: x['summary'].get('total_cost_usd', float('inf')),
            )['id']
            comparison['summary']['fastest_avg_latency'] = min(
                comparison['experiments'],
                key=lambda x: x['summary'].get('avg_latency_ms', float('inf')),
            )['id']

        return comparison

    def create_dataset(
        self,
        name: str,
        description: str,
        tasks: list[dict[str, Any]],
        metadata: dict[str, Any] | None = None,
    ) -> Dataset:
        """Create a dataset for experiments."""
        dataset = Dataset(
            id=str(uuid.uuid4()),
            name=name,
            description=description,
            tasks=tasks,
            total_items=len(tasks),
            metadata=metadata or {},
        )

        self.store.save_dataset(dataset)
        return dataset

    def get_dataset(self, dataset_id: str) -> Dataset | None:
        """Get a dataset by ID."""
        return self.store.load_dataset(dataset_id)

    def list_datasets(self) -> list[Dataset]:
        """List all datasets."""
        return self.store.list_datasets()

    async def run_experiment(
        self,
        experiment_id: str,
        executor: Callable[[str, dict[str, Any]], dict[str, Any]],
    ) -> dict[str, Any]:
        """Run an experiment with batch tasks.

        Args:
            experiment_id: Experiment ID
            executor: Async function that executes a task and returns result dict

        Returns:
            Summary of experiment execution
        """
        experiment = self.store.load_experiment(experiment_id)
        if not experiment:
            return {'error': 'Experiment not found'}

        self.update_experiment_status(experiment_id, ExperimentStatus.RUNNING)
        self._running_experiments[experiment_id] = experiment

        try:
            tasks = self.store.list_batch_tasks(experiment_id)

            # Execute tasks
            for task in tasks:
                try:
                    result_data = await executor(task.prompt, experiment.config)

                    self.record_result(
                        experiment_id=experiment_id,
                        task_id=task.id,
                        success=result_data.get('success', True),
                        output=result_data.get('output', ''),
                        tokens=result_data.get('tokens', {}),
                        latency_ms=result_data.get('latency_ms', 0.0),
                        cost_usd=result_data.get('cost_usd', 0.0),
                        metadata=result_data.get('metadata', {}),
                        error=result_data.get('error'),
                    )

                    task.status = ExperimentStatus.COMPLETED
                    task.result_id = result_data.get('result_id')
                    self.store.save_batch_task(task)

                except Exception as e:
                    self.record_result(
                        experiment_id=experiment_id,
                        task_id=task.id,
                        success=False,
                        output='',
                        tokens={},
                        latency_ms=0.0,
                        cost_usd=0.0,
                        error=str(e),
                    )

                    task.status = ExperimentStatus.FAILED
                    self.store.save_batch_task(task)

            self.update_experiment_status(experiment_id, ExperimentStatus.COMPLETED)

            # Get final summary
            results = self.store.list_results(experiment_id)
            return self._calculate_summary(results)

        except Exception as e:
            self.update_experiment_status(experiment_id, ExperimentStatus.FAILED)
            return {'error': str(e)}

        finally:
            if experiment_id in self._running_experiments:
                del self._running_experiments[experiment_id]

    def _calculate_summary(self, results: list[ExperimentResult]) -> dict[str, Any]:
        """Calculate summary statistics for results."""
        if not results:
            return {
                'total_results': 0,
                'success_rate': 0.0,
                'total_cost_usd': 0.0,
                'avg_latency_ms': 0.0,
                'total_tokens': 0,
            }

        successful = [r for r in results if r.success]
        total_tokens = sum(r.tokens.get('total', 0) for r in results)
        total_cost = sum(r.cost_usd for r in results)
        avg_latency = sum(r.latency_ms for r in results) / len(results)

        return {
            'total_results': len(results),
            'successful_results': len(successful),
            'success_rate': len(successful) / len(results),
            'total_cost_usd': total_cost,
            'avg_latency_ms': avg_latency,
            'total_tokens': total_tokens,
            'avg_tokens_per_result': total_tokens / len(results),
        }
