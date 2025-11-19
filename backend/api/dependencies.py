"""Dependency injection for FastAPI routes.

This module provides dependency functions that can be injected into
route handlers for accessing services and configuration.

Usage:
    from fastapi import Depends
    from backend.api.dependencies import get_state_manager

    @app.get("/endpoint")
    async def endpoint(state_manager: StateManager = Depends(get_state_manager)):
        # Use state_manager here
        pass
"""

from typing import Generator

from backend.config import Config, get_config
from backend.services.state_manager import StateManager, get_state_manager
from backend.services.logging_service import LoggingService, get_logging_service
from backend.services.music_service import MusicService, get_music_service
from backend.services.vertex_ai_service import VertexAIService, get_vertex_ai_service
from backend.agents.maestro import MaestroAgent, get_maestro_agent
from backend.agents.safety_monitor import SafetyMonitorAgent, get_safety_monitor_agent
from backend.agents.environment_agent import EnvironmentAgent, get_environment_agent
from backend.agents.music_therapist import MusicTherapistAgent, get_music_therapist_agent


# ============================================================================
# Configuration Dependency
# ============================================================================

def get_app_config() -> Config:
    """Get application configuration.

    Returns:
        Config instance

    Usage:
        @app.get("/endpoint")
        async def endpoint(config: Config = Depends(get_app_config)):
            project_id = config.GCP_PROJECT_ID
    """
    return get_config()


# ============================================================================
# Service Dependencies
# ============================================================================

def get_state_manager_dependency() -> StateManager:
    """Get StateManager service instance.

    Returns:
        StateManager instance

    Usage:
        @app.get("/endpoint")
        async def endpoint(state_mgr: StateManager = Depends(get_state_manager_dependency)):
            validation = state_mgr.validate_state_bins(0, 0)
    """
    return get_state_manager()


def get_logging_service_dependency() -> LoggingService:
    """Get LoggingService instance.

    Returns:
        LoggingService instance

    Usage:
        @app.get("/endpoint")
        async def endpoint(log_svc: LoggingService = Depends(get_logging_service_dependency)):
            activities = log_svc.get_recent_activities(10)
    """
    return get_logging_service()


def get_music_service_dependency() -> MusicService:
    """Get MusicService instance.

    Returns:
        MusicService instance

    Usage:
        @app.get("/endpoint")
        async def endpoint(music_svc: MusicService = Depends(get_music_service_dependency)):
            recommendations = music_svc.recommend_music(patient_state, count=3)
    """
    return get_music_service()


# ============================================================================
# Vertex AI Service Dependency
# ============================================================================

def get_vertex_ai_service_dependency() -> VertexAIService:
    """Get VertexAI service instance.

    Returns:
        VertexAIService instance

    Usage:
        @app.get("/endpoint")
        async def endpoint(vertex_svc: VertexAIService = Depends(get_vertex_ai_service_dependency)):
            response = vertex_svc.generate_content("prompt")
    """
    return get_vertex_ai_service()


# ============================================================================
# AI Agent Dependencies
# ============================================================================

def get_maestro_agent_dependency() -> MaestroAgent:
    """Get MaestroAgent instance (main orchestrator).

    Returns:
        MaestroAgent instance

    Usage:
        @app.post("/orchestrate")
        async def orchestrate(maestro: MaestroAgent = Depends(get_maestro_agent_dependency)):
            response = maestro.orchestrate(patient_state)
    """
    return get_maestro_agent()


def get_safety_monitor_dependency() -> SafetyMonitorAgent:
    """Get SafetyMonitorAgent instance.

    Returns:
        SafetyMonitorAgent instance

    Usage:
        @app.post("/validate")
        async def validate(safety: SafetyMonitorAgent = Depends(get_safety_monitor_dependency)):
            result = safety.validate_state(patient_state)
    """
    return get_safety_monitor_agent()


def get_environment_agent_dependency() -> EnvironmentAgent:
    """Get EnvironmentAgent instance.

    Returns:
        EnvironmentAgent instance

    Usage:
        @app.post("/lighting")
        async def lighting(env_agent: EnvironmentAgent = Depends(get_environment_agent_dependency)):
            lighting = env_agent.decide_lighting(patient_state)
    """
    return get_environment_agent()


def get_music_therapist_dependency() -> MusicTherapistAgent:
    """Get MusicTherapistAgent instance.

    Returns:
        MusicTherapistAgent instance

    Usage:
        @app.post("/music")
        async def music(therapist: MusicTherapistAgent = Depends(get_music_therapist_dependency)):
            music = therapist.select_music(patient_state, count=3)
    """
    return get_music_therapist_agent()
