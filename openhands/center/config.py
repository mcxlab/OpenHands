"""Configuration for Hummingbot Center."""

import os
from dataclasses import dataclass, field
from typing import Literal


@dataclass
class CenterConfig:
    """Configuration for Hummingbot Center."""

    # Feature flags
    enabled: bool = field(
        default_factory=lambda: os.getenv('HUMMINGBOT_CENTER_ENABLED', 'true').lower()
        == 'true'
    )
    metrics_enabled: bool = True
    debug_enabled: bool = True
    research_enabled: bool = True
    scripting_enabled: bool = True

    # Metrics configuration
    metrics_retention_days: int = field(
        default_factory=lambda: int(os.getenv('METRICS_RETENTION_DAYS', '30'))
    )
    metrics_aggregation_interval_seconds: int = 60

    # Debug configuration
    debug_log_level: str = field(
        default_factory=lambda: os.getenv('DEBUG_LOG_LEVEL', 'INFO')
    )
    debug_max_events: int = 10000
    debug_retention_days: int = 7

    # Research configuration
    experiment_storage_backend: Literal['local', 's3', 'cloud'] = field(
        default_factory=lambda: os.getenv('EXPERIMENT_STORAGE_BACKEND', 'local')
    )
    max_batch_size: int = field(
        default_factory=lambda: int(os.getenv('CENTER_MAX_BATCH_SIZE', '100'))
    )
    max_experiments: int = field(
        default_factory=lambda: int(os.getenv('CENTER_MAX_EXPERIMENTS', '50'))
    )

    # Scripting configuration
    scripting_timeout_seconds: int = 300
    scripting_max_concurrent: int = 5
    scripting_sandbox_enabled: bool = True

    # Storage configuration
    storage_path: str = field(
        default_factory=lambda: os.getenv(
            'CENTER_STORAGE_PATH', '/tmp/hummingbot_center'
        )
    )


# Global config instance
center_config = CenterConfig()
