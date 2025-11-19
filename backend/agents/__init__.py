"""Multi-agent system for pediatric ambient control.

This package contains all AI agents for the system:
- MaestroAgent: Main orchestrator coordinating all agents
- SafetyMonitorAgent: Patient state validation and safety checks
- EnvironmentAgent: Therapeutic lighting decisions
- MusicTherapistAgent: Evidence-based music selection
"""

from backend.agents.maestro import (
    MaestroAgent,
    get_maestro_agent,
    reset_maestro_agent
)
from backend.agents.safety_monitor import (
    SafetyMonitorAgent,
    get_safety_monitor_agent,
    reset_safety_monitor_agent
)
from backend.agents.environment_agent import (
    EnvironmentAgent,
    get_environment_agent,
    reset_environment_agent
)
from backend.agents.music_therapist import (
    MusicTherapistAgent,
    get_music_therapist_agent,
    reset_music_therapist_agent
)

__all__ = [
    # Main orchestrator
    "MaestroAgent",
    "get_maestro_agent",
    "reset_maestro_agent",
    # Specialized agents
    "SafetyMonitorAgent",
    "get_safety_monitor_agent",
    "reset_safety_monitor_agent",
    "EnvironmentAgent",
    "get_environment_agent",
    "reset_environment_agent",
    "MusicTherapistAgent",
    "get_music_therapist_agent",
    "reset_music_therapist_agent",
]
