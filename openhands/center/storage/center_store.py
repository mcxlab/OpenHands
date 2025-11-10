"""Base storage abstraction for Hummingbot Center."""

import json
import os
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Generic, TypeVar

from openhands.center.config import center_config

T = TypeVar('T')


class BaseStore(ABC, Generic[T]):
    """Base storage interface."""

    def __init__(self, storage_path: str | None = None):
        """Initialize store.

        Args:
            storage_path: Base path for storage. If None, uses config default.
        """
        self.storage_path = Path(storage_path or center_config.storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

    @abstractmethod
    def save(self, key: str, data: T) -> bool:
        """Save data with key."""
        pass

    @abstractmethod
    def load(self, key: str) -> T | None:
        """Load data by key."""
        pass

    @abstractmethod
    def delete(self, key: str) -> bool:
        """Delete data by key."""
        pass

    @abstractmethod
    def list_keys(self, prefix: str = '') -> list[str]:
        """List all keys with optional prefix."""
        pass

    @abstractmethod
    def exists(self, key: str) -> bool:
        """Check if key exists."""
        pass


class LocalFileStore(BaseStore[dict[str, Any]]):
    """Local file-based storage."""

    def __init__(self, storage_path: str | None = None, subdir: str = ''):
        """Initialize local file store.

        Args:
            storage_path: Base path for storage
            subdir: Subdirectory within storage_path
        """
        super().__init__(storage_path)
        self.data_path = self.storage_path / subdir
        self.data_path.mkdir(parents=True, exist_ok=True)

    def _get_file_path(self, key: str) -> Path:
        """Get file path for key."""
        # Sanitize key for filesystem
        safe_key = key.replace('/', '_').replace('\\', '_')
        return self.data_path / f'{safe_key}.json'

    def save(self, key: str, data: dict[str, Any]) -> bool:
        """Save data to file."""
        try:
            file_path = self._get_file_path(key)
            with open(file_path, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            return True
        except Exception as e:
            print(f'Error saving to store: {e}')
            return False

    def load(self, key: str) -> dict[str, Any] | None:
        """Load data from file."""
        try:
            file_path = self._get_file_path(key)
            if not file_path.exists():
                return None
            with open(file_path) as f:
                return json.load(f)
        except Exception as e:
            print(f'Error loading from store: {e}')
            return None

    def delete(self, key: str) -> bool:
        """Delete file."""
        try:
            file_path = self._get_file_path(key)
            if file_path.exists():
                file_path.unlink()
                return True
            return False
        except Exception as e:
            print(f'Error deleting from store: {e}')
            return False

    def list_keys(self, prefix: str = '') -> list[str]:
        """List all keys."""
        try:
            files = list(self.data_path.glob(f'{prefix}*.json'))
            return [f.stem for f in files]
        except Exception as e:
            print(f'Error listing keys: {e}')
            return []

    def exists(self, key: str) -> bool:
        """Check if key exists."""
        return self._get_file_path(key).exists()

    def cleanup_old_files(self, days: int) -> int:
        """Delete files older than specified days.

        Args:
            days: Files older than this will be deleted

        Returns:
            Number of files deleted
        """
        cutoff = datetime.utcnow() - timedelta(days=days)
        deleted = 0
        try:
            for file_path in self.data_path.glob('*.json'):
                if datetime.fromtimestamp(file_path.stat().st_mtime) < cutoff:
                    file_path.unlink()
                    deleted += 1
        except Exception as e:
            print(f'Error during cleanup: {e}')
        return deleted


class CenterStore:
    """Main store aggregator for Hummingbot Center."""

    def __init__(self, storage_path: str | None = None):
        """Initialize center store.

        Args:
            storage_path: Base path for all center storage
        """
        self.storage_path = storage_path or center_config.storage_path
        Path(self.storage_path).mkdir(parents=True, exist_ok=True)

    def get_metrics_store(self) -> LocalFileStore:
        """Get metrics store."""
        return LocalFileStore(self.storage_path, 'metrics')

    def get_debug_store(self) -> LocalFileStore:
        """Get debug store."""
        return LocalFileStore(self.storage_path, 'debug')

    def get_experiment_store(self) -> LocalFileStore:
        """Get experiment store."""
        return LocalFileStore(self.storage_path, 'experiments')

    def get_script_store(self) -> LocalFileStore:
        """Get script store."""
        return LocalFileStore(self.storage_path, 'scripts')
