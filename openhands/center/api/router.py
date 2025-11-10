"""Main router for Hummingbot Center API."""

from fastapi import APIRouter, HTTPException, Query
from typing import Any

from openhands.center.api.metrics_router import metrics_router
from openhands.center.api.debug_router import debug_router
from openhands.center.api.research_router import research_router
from openhands.center.api.script_router import script_router

# Create main center router
center_router = APIRouter(prefix='/api/hummingbot', tags=['hummingbot-center'])

# Include sub-routers
center_router.include_router(metrics_router, prefix='/metrics', tags=['metrics'])
center_router.include_router(debug_router, prefix='/debug', tags=['debug'])
center_router.include_router(research_router, prefix='/research', tags=['research'])
center_router.include_router(script_router, prefix='/scripts', tags=['scripts'])


@center_router.get('/')
async def get_center_info() -> dict[str, Any]:
    """Get Hummingbot Center information and status."""
    from openhands.center.config import center_config

    return {
        'name': 'Hummingbot Center',
        'version': '1.0.0',
        'description': 'Comprehensive workspace for research, debug, metrics, dev, and scripting',
        'enabled': center_config.enabled,
        'modules': {
            'metrics': center_config.metrics_enabled,
            'debug': center_config.debug_enabled,
            'research': center_config.research_enabled,
            'scripting': center_config.scripting_enabled,
        },
        'endpoints': {
            'metrics': '/api/hummingbot/metrics',
            'debug': '/api/hummingbot/debug',
            'research': '/api/hummingbot/research',
            'scripts': '/api/hummingbot/scripts',
        },
    }


@center_router.get('/health')
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {'status': 'healthy', 'service': 'hummingbot-center'}
