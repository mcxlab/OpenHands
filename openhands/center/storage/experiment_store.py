"""Storage for research experiments."""

from openhands.center.models.research_model import (
    BatchTask,
    Dataset,
    Experiment,
    ExperimentResult,
)
from openhands.center.storage.center_store import LocalFileStore


class ExperimentStore:
    """Store for research experiments."""

    def __init__(self, store: LocalFileStore | None = None):
        """Initialize experiment store."""
        from openhands.center.storage.center_store import CenterStore

        if store is None:
            center_store = CenterStore()
            store = center_store.get_experiment_store()
        self.store = store

    def save_experiment(self, experiment: Experiment) -> bool:
        """Save an experiment."""
        key = f'exp_{experiment.id}'
        return self.store.save(key, experiment.model_dump())

    def load_experiment(self, experiment_id: str) -> Experiment | None:
        """Load an experiment."""
        key = f'exp_{experiment_id}'
        data = self.store.load(key)
        if data:
            return Experiment(**data)
        return None

    def list_experiments(self) -> list[Experiment]:
        """List all experiments."""
        keys = self.store.list_keys('exp_')
        experiments = []

        for key in keys:
            data = self.store.load(key)
            if data:
                experiments.append(Experiment(**data))

        # Sort by created_at descending
        experiments.sort(key=lambda x: x.created_at, reverse=True)
        return experiments

    def delete_experiment(self, experiment_id: str) -> bool:
        """Delete an experiment."""
        key = f'exp_{experiment_id}'
        return self.store.delete(key)

    def save_result(self, result: ExperimentResult) -> bool:
        """Save an experiment result."""
        key = f'result_{result.id}'
        return self.store.save(key, result.model_dump())

    def load_result(self, result_id: str) -> ExperimentResult | None:
        """Load an experiment result."""
        key = f'result_{result_id}'
        data = self.store.load(key)
        if data:
            return ExperimentResult(**data)
        return None

    def list_results(self, experiment_id: str) -> list[ExperimentResult]:
        """List results for an experiment."""
        keys = self.store.list_keys('result_')
        results = []

        for key in keys:
            data = self.store.load(key)
            if data:
                result = ExperimentResult(**data)
                if result.experiment_id == experiment_id:
                    results.append(result)

        # Sort by timestamp descending
        results.sort(key=lambda x: x.timestamp, reverse=True)
        return results

    def save_batch_task(self, task: BatchTask) -> bool:
        """Save a batch task."""
        key = f'task_{task.id}'
        return self.store.save(key, task.model_dump())

    def load_batch_task(self, task_id: str) -> BatchTask | None:
        """Load a batch task."""
        key = f'task_{task_id}'
        data = self.store.load(key)
        if data:
            return BatchTask(**data)
        return None

    def list_batch_tasks(self, experiment_id: str | None = None) -> list[BatchTask]:
        """List batch tasks."""
        keys = self.store.list_keys('task_')
        tasks = []

        for key in keys:
            data = self.store.load(key)
            if data:
                task = BatchTask(**data)
                if experiment_id is None or task.experiment_id == experiment_id:
                    tasks.append(task)

        # Sort by created_at descending
        tasks.sort(key=lambda x: x.created_at, reverse=True)
        return tasks

    def save_dataset(self, dataset: Dataset) -> bool:
        """Save a dataset."""
        key = f'dataset_{dataset.id}'
        return self.store.save(key, dataset.model_dump())

    def load_dataset(self, dataset_id: str) -> Dataset | None:
        """Load a dataset."""
        key = f'dataset_{dataset_id}'
        data = self.store.load(key)
        if data:
            return Dataset(**data)
        return None

    def list_datasets(self) -> list[Dataset]:
        """List all datasets."""
        keys = self.store.list_keys('dataset_')
        datasets = []

        for key in keys:
            data = self.store.load(key)
            if data:
                datasets.append(Dataset(**data))

        # Sort by created_at descending
        datasets.sort(key=lambda x: x.created_at, reverse=True)
        return datasets
