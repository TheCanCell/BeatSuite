"""API routes for Pediatric Ambient Control System.

This module defines all API endpoints for the application.

Endpoints:
- GET  /health - Health check
- GET  /status - System status and configuration
- POST /validate - Validate patient state
- POST /orchestrate - Orchestrate ambient environment (Phase 2)
- GET  /activities - Get activity log
- GET  /presets - Get preset scenarios
"""

import logging
from typing import Dict, Any, List

from fastapi import APIRouter, Depends, HTTPException, status

from backend.config import Config
from backend.models.schemas import (
    HealthCheckResponse,
    StateValidationRequest,
    StateValidationResponse,
    OrchestrationRequest,
    PresetScenario
)
from backend.models.enums import (
    AgeGroup,
    HeartRateBin,
    MovementBin,
    MedicalContext
)
from backend.services.state_manager import StateManager
from backend.services.logging_service import LoggingService
from backend.agents.maestro import MaestroAgent
from backend.api.dependencies import (
    get_app_config,
    get_state_manager_dependency,
    get_logging_service_dependency,
    get_maestro_agent_dependency
)

logger = logging.getLogger(__name__)

# Create router
router = APIRouter()


# ============================================================================
# Health & Status Endpoints
# ============================================================================

@router.get(
    "/health",
    response_model=HealthCheckResponse,
    tags=["Health"],
    summary="Health check endpoint",
    description="Returns the health status of the API server"
)
async def health_check(
    config: Config = Depends(get_app_config)
) -> HealthCheckResponse:
    """Health check endpoint for monitoring.

    Returns:
        HealthCheckResponse with service status
    """
    return HealthCheckResponse(
        status="healthy",
        environment=config.ENVIRONMENT
    )


@router.get(
    "/status",
    tags=["Health"],
    summary="System status and configuration",
    description="Returns detailed system status including configuration and service availability"
)
async def get_status(
    config: Config = Depends(get_app_config),
    state_manager: StateManager = Depends(get_state_manager_dependency)
) -> Dict[str, Any]:
    """Get detailed system status.

    Returns:
        Dictionary with system status information including AI agents
    """
    state_summary = state_manager.get_state_summary()

    # Check Vertex AI availability
    vertex_ai_available = bool(config.VERTEX_AI_API_KEY)

    return {
        "status": "operational",
        "environment": config.ENVIRONMENT,
        "debug_mode": config.DEBUG,
        "version": "2.0.0",
        "services": {
            "state_manager": "operational",
            "logging_service": "operational",
            "music_service": "operational",
            "vertex_ai_service": "configured" if vertex_ai_available else "not_configured",
            "spotify_api": "configured" if config.has_spotify_credentials else "not_configured",
            "youtube_api": "configured" if config.has_youtube_credentials else "not_configured"
        },
        "ai_agents": {
            "maestro_agent": "operational" if vertex_ai_available else "fallback_mode",
            "safety_monitor": "operational" if vertex_ai_available else "rule_based_only",
            "environment_agent": "operational" if vertex_ai_available else "fallback_mode",
            "music_therapist": "operational" if vertex_ai_available else "fallback_mode",
            "status_note": "All agents have rule-based fallbacks for reliability"
        },
        "configuration": {
            "gcp_project": config.GCP_PROJECT_ID,
            "gcp_region": config.GCP_REGION,
            "vertex_ai_model": config.VERTEX_AI_MODEL,
            "vertex_ai_temperature": config.VERTEX_AI_TEMPERATURE,
            "vertex_ai_timeout": config.VERTEX_AI_TIMEOUT,
            "cors_origins": config.cors_origins_list
        },
        "state_manager": {
            "history_count": state_summary["history_count"],
            "sleep_threshold_minutes": state_summary["sleep_threshold_minutes"],
            "is_sleeping": state_summary["is_sleeping"],
            "sleep_duration_minutes": state_summary["sleep_duration_minutes"]
        },
        "features": {
            "multi_agent_orchestration": vertex_ai_available,
            "ai_powered_lighting": vertex_ai_available,
            "ai_powered_music": vertex_ai_available,
            "safety_validation": True,
            "sleep_detection": True,
            "state_tracking": True,
            "activity_logging": True
        }
    }


# ============================================================================
# State Validation Endpoints
# ============================================================================

@router.post(
    "/validate",
    response_model=StateValidationResponse,
    tags=["State Management"],
    summary="Validate patient state",
    description="Validates heart rate and movement bin correlation"
)
async def validate_state(
    request: StateValidationRequest,
    state_manager: StateManager = Depends(get_state_manager_dependency)
) -> StateValidationResponse:
    """Validate that heart rate and movement bins are correlated.

    Args:
        request: Validation request with HR and movement bins

    Returns:
        StateValidationResponse with validation result

    Example:
        POST /api/validate
        {
            "heart_rate_bin": 0,
            "movement_bin": 0
        }

        Response:
        {
            "valid": true,
            "message": "Valid state: HR bin 0 and Movement bin 0 are correlated",
            "hr_bin": 0,
            "movement_bin": 0
        }
    """
    logger.info(
        f"State validation request: HR bin={request.heart_rate_bin}, "
        f"Movement bin={request.movement_bin}"
    )

    result = state_manager.validate_state_bins(
        request.heart_rate_bin,
        request.movement_bin
    )

    logger.info(f"Validation result: {result.valid} - {result.message}")

    return result


@router.get(
    "/validate/examples",
    tags=["State Management"],
    summary="Get validation examples",
    description="Returns examples of valid and invalid state combinations"
)
async def get_validation_examples() -> Dict[str, Any]:
    """Get examples of valid and invalid state combinations.

    Returns:
        Dictionary with validation examples
    """
    return {
        "valid_states": [
            {
                "hr_bin": 0,
                "movement_bin": 0,
                "description": "Sleeping: HR 40-50, Movement M1"
            },
            {
                "hr_bin": 0,
                "movement_bin": 1,
                "description": "Deep rest: HR 40-50, Movement M2"
            },
            {
                "hr_bin": 2,
                "movement_bin": 2,
                "description": "Normal: HR 70-90, Movement M3"
            },
            {
                "hr_bin": 4,
                "movement_bin": 4,
                "description": "Active: HR 110-130, Movement M5"
            }
        ],
        "invalid_states": [
            {
                "hr_bin": 0,
                "movement_bin": 3,
                "description": "Invalid: Low HR (40-50) with high movement (M4)",
                "reason": "Bins are 3 apart (must be within ±1)"
            },
            {
                "hr_bin": 4,
                "movement_bin": 0,
                "description": "Invalid: High HR (110-130) with minimal movement (M1)",
                "reason": "Bins are 4 apart (must be within ±1)"
            }
        ],
        "rules": {
            "correlation": "HR bin and Movement bin must be within ±1 bin",
            "bins": "Both bins range from 0 to 4",
            "physiological": "States must be physiologically reasonable"
        }
    }


# ============================================================================
# Activity Log Endpoints
# ============================================================================

@router.get(
    "/activities",
    tags=["Activity Log"],
    summary="Get activity log",
    description="Returns recent activity log entries"
)
async def get_activities(
    count: int = 50,
    logging_service: LoggingService = Depends(get_logging_service_dependency)
) -> Dict[str, Any]:
    """Get recent activity log entries.

    Args:
        count: Number of entries to retrieve (default: 50)

    Returns:
        Dictionary with activity log entries
    """
    activities = logging_service.get_recent_activities(count)
    statistics = logging_service.get_statistics()

    return {
        "count": len(activities),
        "requested_count": count,
        "activities": activities,
        "statistics": statistics
    }


@router.delete(
    "/activities",
    tags=["Activity Log"],
    summary="Clear activity log",
    description="Clears all activity log entries"
)
async def clear_activities(
    logging_service: LoggingService = Depends(get_logging_service_dependency)
) -> Dict[str, Any]:
    """Clear all activity log entries.

    Returns:
        Dictionary with number of entries cleared
    """
    count = logging_service.clear_log()
    logger.info(f"Activity log cleared: {count} entries removed")

    return {
        "message": "Activity log cleared",
        "entries_removed": count
    }


# ============================================================================
# Preset Scenarios Endpoint
# ============================================================================

@router.get(
    "/presets",
    response_model=List[PresetScenario],
    tags=["Presets"],
    summary="Get preset scenarios",
    description="Returns predefined patient scenarios for testing and demo"
)
async def get_presets() -> List[PresetScenario]:
    """Get preset patient scenarios.

    Returns:
        List of preset scenarios with predefined states

    Presets:
        1. Sleeping Infant
        2. Resting Toddler
        3. Active Child
        4. Anxious Teen
        5. Post-Surgery Recovery
    """
    presets = [
        PresetScenario(
            name="Sleeping Infant",
            description="Infant (0-1 year) in deep sleep",
            patient_state=OrchestrationRequest(
                age_group=AgeGroup.INFANT,
                heart_rate=HeartRateBin.BIN_0,
                movement=MovementBin.M1,
                medical_context=MedicalContext.TYPICAL
            )
        ),
        PresetScenario(
            name="Resting Toddler",
            description="Toddler (1-3 years) resting quietly",
            patient_state=OrchestrationRequest(
                age_group=AgeGroup.TODDLER,
                heart_rate=HeartRateBin.BIN_1,
                movement=MovementBin.M2,
                medical_context=MedicalContext.TYPICAL
            )
        ),
        PresetScenario(
            name="Active Child",
            description="School-age child (7-10 years) playing actively",
            patient_state=OrchestrationRequest(
                age_group=AgeGroup.SCHOOL,
                heart_rate=HeartRateBin.BIN_3,
                movement=MovementBin.M4,
                medical_context=MedicalContext.TYPICAL
            )
        ),
        PresetScenario(
            name="Anxious Teen",
            description="Teenager (10-15 years) experiencing anxiety",
            patient_state=OrchestrationRequest(
                age_group=AgeGroup.TEEN,
                heart_rate=HeartRateBin.BIN_2,
                movement=MovementBin.M2,
                medical_context=MedicalContext.ANXIETY
            )
        ),
        PresetScenario(
            name="Post-Surgery Recovery",
            description="Preschool child (3-7 years) recovering from surgery",
            patient_state=OrchestrationRequest(
                age_group=AgeGroup.PRESCHOOL,
                heart_rate=HeartRateBin.BIN_1,
                movement=MovementBin.M1,
                medical_context=MedicalContext.POST_SURGERY
            )
        )
    ]

    return presets


# ============================================================================
# Orchestration Endpoint (AI Multi-Agent System)
# ============================================================================

@router.post(
    "/orchestrate",
    tags=["Orchestration"],
    summary="Orchestrate ambient environment with AI agents",
    description="Uses Gemini 2.5 multi-agent system to determine therapeutic lighting and music"
)
async def orchestrate_environment(
    request: OrchestrationRequest,
    maestro: MaestroAgent = Depends(get_maestro_agent_dependency),
    state_manager: StateManager = Depends(get_state_manager_dependency),
    logging_service: LoggingService = Depends(get_logging_service_dependency)
) -> Dict[str, Any]:
    """Orchestrate ambient environment using multi-agent AI system.

    This endpoint coordinates 4 specialized AI agents:
    1. Safety Monitor - Validates patient state
    2. Environment Agent - Decides therapeutic lighting
    3. Music Therapist - Selects appropriate music
    4. Maestro - Orchestrates and synthesizes recommendations

    Args:
        request: Patient state information (age, heart rate, movement, context)
        maestro: MaestroAgent instance (injected)
        state_manager: StateManager instance (injected)
        logging_service: LoggingService instance (injected)

    Returns:
        Comprehensive orchestration response with:
        - patient_state: Validated patient state
        - safety: Safety validation results
        - light: Lighting configuration (color, lux, reasoning)
        - music: Music recommendations (tracks, volume, reasoning)
        - summary: Unified therapeutic narrative
        - timestamp: ISO timestamp

    Raises:
        HTTPException: 400 if patient state is invalid
        HTTPException: 500 if orchestration fails

    Example:
        POST /api/orchestrate
        {
            "age_group": "3-7",
            "heart_rate": "70-90",
            "movement": "M3",
            "medical_context": "anxiety"
        }
    """
    logger.info(
        f"Orchestration request: age={request.age_group}, hr={request.heart_rate}, "
        f"movement={request.movement}, context={request.medical_context}"
    )

    # Convert request to PatientState and validate
    try:
        patient_state = request.to_patient_state()
    except ValueError as e:
        logger.error(f"Invalid patient state: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid patient state: {str(e)}"
        )

    # Add to state history for sleep detection
    state_manager.add_state(patient_state)

    # Orchestrate using Maestro agent
    try:
        response = maestro.orchestrate(patient_state)

        # Log the orchestration
        logging_service.log_activity(
            activity_type="orchestration",
            details={
                "patient_state": patient_state.to_dict(),
                "safety_valid": response.get("safety", {}).get("is_valid"),
                "light_color": response.get("light", {}).get("color") if response.get("light") else None,
                "light_lux": response.get("light", {}).get("lux") if response.get("light") else None,
                "music_count": len(response.get("music", {}).get("tracks", [])),
                "music_volume": response.get("music", {}).get("volume")
            }
        )

        logger.info(
            f"Orchestration successful: safety={response.get('safety', {}).get('is_valid')}, "
            f"light={response.get('light', {}).get('color') if response.get('light') else 'N/A'}, "
            f"music_tracks={len(response.get('music', {}).get('tracks', []))}"
        )

        return response

    except Exception as e:
        logger.error(f"Orchestration failed: {e}", exc_info=True)

        # Log the failure
        logging_service.log_activity(
            activity_type="orchestration_error",
            details={
                "patient_state": patient_state.to_dict(),
                "error": str(e)
            }
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Orchestration failed: {str(e)}"
        )


# ============================================================================
# Information Endpoints
# ============================================================================

@router.get(
    "/info/age-groups",
    tags=["Information"],
    summary="Get age group information",
    description="Returns all available age groups with descriptions"
)
async def get_age_groups() -> List[Dict[str, str]]:
    """Get information about all age groups.

    Returns:
        List of age groups with descriptions
    """
    return [
        {
            "value": age.value,
            "description": age.description
        }
        for age in AgeGroup
    ]


@router.get(
    "/info/medical-contexts",
    tags=["Information"],
    summary="Get medical context information",
    description="Returns all available medical contexts with therapeutic notes"
)
async def get_medical_contexts() -> List[Dict[str, str]]:
    """Get information about all medical contexts.

    Returns:
        List of medical contexts with descriptions and therapeutic notes
    """
    return [
        {
            "value": context.value,
            "description": context.description,
            "therapeutic_note": context.therapeutic_note
        }
        for context in MedicalContext
    ]


@router.get(
    "/info/heart-rate-bins",
    tags=["Information"],
    summary="Get heart rate bin information",
    description="Returns all heart rate bins with descriptions"
)
async def get_heart_rate_bins() -> List[Dict[str, Any]]:
    """Get information about heart rate bins.

    Returns:
        List of heart rate bins with indices and descriptions
    """
    return [
        {
            "value": hr.value,
            "bin_index": hr.bin_index,
            "description": hr.description
        }
        for hr in HeartRateBin
    ]


@router.get(
    "/info/movement-bins",
    tags=["Information"],
    summary="Get movement bin information",
    description="Returns all movement bins with descriptions"
)
async def get_movement_bins() -> List[Dict[str, Any]]:
    """Get information about movement bins.

    Returns:
        List of movement bins with indices and descriptions
    """
    return [
        {
            "value": movement.value,
            "bin_index": movement.bin_index,
            "description": movement.description
        }
        for movement in MovementBin
    ]
