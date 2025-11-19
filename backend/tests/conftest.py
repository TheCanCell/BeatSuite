"""Pytest fixtures and configuration for testing.

This module provides shared fixtures for all tests, including:
- Patient state fixtures
- Service instance fixtures
- Mock API responses
- Test data factories
"""

import pytest
from datetime import datetime, timedelta
from typing import List

from backend.models.enums import (
    AgeGroup,
    HeartRateBin,
    MovementBin,
    MedicalContext,
    ActivityLevel
)
from backend.models.schemas import PatientState, StateHistory
from backend.services.state_manager import StateManager
from backend.config import Config


# ============================================================================
# Configuration Fixtures
# ============================================================================

@pytest.fixture
def test_config():
    """Provide test configuration.

    Returns:
        Config: Test configuration instance
    """
    # Mock configuration for testing
    import os
    os.environ["GCP_PROJECT_ID"] = "test-project"
    os.environ["GCP_REGION"] = "us-central1"
    os.environ["ENVIRONMENT"] = "dev"

    from backend.config import reload_config
    config = reload_config()
    return config


# ============================================================================
# Patient State Fixtures
# ============================================================================

@pytest.fixture
def sleeping_infant_state() -> PatientState:
    """Create a sleeping infant patient state.

    Returns:
        PatientState: Infant in sleeping state (HR: 40-50, M1)
    """
    return PatientState(
        age_group=AgeGroup.INFANT,
        heart_rate=HeartRateBin.BIN_0,
        movement=MovementBin.M1,
        medical_context=MedicalContext.TYPICAL
    )


@pytest.fixture
def resting_toddler_state() -> PatientState:
    """Create a resting toddler patient state.

    Returns:
        PatientState: Toddler in resting state (HR: 50-70, M2)
    """
    return PatientState(
        age_group=AgeGroup.TODDLER,
        heart_rate=HeartRateBin.BIN_1,
        movement=MovementBin.M2,
        medical_context=MedicalContext.TYPICAL
    )


@pytest.fixture
def active_child_state() -> PatientState:
    """Create an active child patient state.

    Returns:
        PatientState: Child in active state (HR: 90-110, M4)
    """
    return PatientState(
        age_group=AgeGroup.SCHOOL,
        heart_rate=HeartRateBin.BIN_3,
        movement=MovementBin.M4,
        medical_context=MedicalContext.TYPICAL
    )


@pytest.fixture
def anxious_teen_state() -> PatientState:
    """Create an anxious teenager patient state.

    Returns:
        PatientState: Teen with anxiety (HR: 70-90, M2)
    """
    return PatientState(
        age_group=AgeGroup.TEEN,
        heart_rate=HeartRateBin.BIN_2,
        movement=MovementBin.M2,
        medical_context=MedicalContext.ANXIETY
    )


@pytest.fixture
def post_surgery_state() -> PatientState:
    """Create a post-surgery patient state.

    Returns:
        PatientState: Preschool child post-surgery (HR: 50-70, M1)
    """
    return PatientState(
        age_group=AgeGroup.PRESCHOOL,
        heart_rate=HeartRateBin.BIN_1,
        movement=MovementBin.M1,
        medical_context=MedicalContext.POST_SURGERY
    )


# ============================================================================
# Service Fixtures
# ============================================================================

@pytest.fixture
def state_manager() -> StateManager:
    """Create a fresh StateManager instance for testing.

    Returns:
        StateManager: New instance with default settings
    """
    return StateManager(
        sleep_threshold_minutes=10,
        sleep_fade_minutes=15,
        history_window_minutes=20
    )


@pytest.fixture
def state_manager_with_history(sleeping_infant_state) -> StateManager:
    """Create a StateManager with some history.

    Returns:
        StateManager: Instance with 5 states in history
    """
    manager = StateManager()

    # Add 5 states with 2-minute intervals
    base_time = datetime.utcnow()
    for i in range(5):
        state = PatientState(
            age_group=AgeGroup.INFANT,
            heart_rate=HeartRateBin.BIN_1,
            movement=MovementBin.M2,
            medical_context=MedicalContext.TYPICAL,
            timestamp=base_time - timedelta(minutes=10-i*2)
        )
        manager.add_state(state)

    return manager


@pytest.fixture
def state_manager_sleeping() -> StateManager:
    """Create a StateManager with continuous sleeping states.

    Returns:
        StateManager: Instance with 12 minutes of sleep states
    """
    manager = StateManager(sleep_threshold_minutes=10)

    # Add 12 sleeping states (12 minutes of continuous sleep)
    base_time = datetime.utcnow()
    for i in range(12):
        state = PatientState(
            age_group=AgeGroup.INFANT,
            heart_rate=HeartRateBin.BIN_0,  # 40-50
            movement=MovementBin.M1,         # Minimal
            medical_context=MedicalContext.TYPICAL,
            timestamp=base_time - timedelta(minutes=12-i)
        )
        manager.add_state(state)

    return manager


# ============================================================================
# Test Data Factories
# ============================================================================

class PatientStateFactory:
    """Factory for creating test patient states."""

    @staticmethod
    def create(
        age_group: AgeGroup = AgeGroup.PRESCHOOL,
        heart_rate: HeartRateBin = HeartRateBin.BIN_2,
        movement: MovementBin = MovementBin.M2,
        medical_context: MedicalContext = MedicalContext.TYPICAL
    ) -> PatientState:
        """Create a patient state with given parameters.

        Args:
            age_group: Age group
            heart_rate: Heart rate bin
            movement: Movement bin
            medical_context: Medical context

        Returns:
            PatientState: New patient state
        """
        return PatientState(
            age_group=age_group,
            heart_rate=heart_rate,
            movement=movement,
            medical_context=medical_context
        )

    @staticmethod
    def create_batch(count: int = 10) -> List[PatientState]:
        """Create a batch of patient states.

        Args:
            count: Number of states to create

        Returns:
            List of PatientState instances
        """
        states = []
        base_time = datetime.utcnow()

        for i in range(count):
            state = PatientState(
                age_group=AgeGroup.PRESCHOOL,
                heart_rate=HeartRateBin.BIN_2,
                movement=MovementBin.M2,
                medical_context=MedicalContext.TYPICAL,
                timestamp=base_time - timedelta(minutes=count-i)
            )
            states.append(state)

        return states


@pytest.fixture
def patient_state_factory():
    """Provide PatientStateFactory for tests.

    Returns:
        PatientStateFactory: Factory instance
    """
    return PatientStateFactory()


# ============================================================================
# Parametrized Test Data
# ============================================================================

# Valid state combinations (HR and Movement within ±1 bin)
VALID_STATE_COMBINATIONS = [
    (0, 0),  # Both at bin 0
    (0, 1),  # HR 0, Movement 1 (within ±1)
    (1, 0),  # HR 1, Movement 0 (within ±1)
    (1, 1),  # Both at bin 1
    (1, 2),  # HR 1, Movement 2 (within ±1)
    (2, 1),  # HR 2, Movement 1 (within ±1)
    (2, 2),  # Both at bin 2
    (2, 3),  # HR 2, Movement 3 (within ±1)
    (3, 2),  # HR 3, Movement 2 (within ±1)
    (3, 3),  # Both at bin 3
    (3, 4),  # HR 3, Movement 4 (within ±1)
    (4, 3),  # HR 4, Movement 3 (within ±1)
    (4, 4),  # Both at bin 4
]

# Invalid state combinations (HR and Movement > ±1 bin apart)
INVALID_STATE_COMBINATIONS = [
    (0, 2),  # 2 bins apart
    (0, 3),  # 3 bins apart
    (0, 4),  # 4 bins apart
    (1, 3),  # 2 bins apart
    (1, 4),  # 3 bins apart
    (2, 0),  # 2 bins apart
    (2, 4),  # 2 bins apart
    (3, 0),  # 3 bins apart
    (3, 1),  # 2 bins apart
    (4, 0),  # 4 bins apart
    (4, 1),  # 3 bins apart
    (4, 2),  # 2 bins apart
]

# Out of range bins (invalid bin indices)
OUT_OF_RANGE_BINS = [
    (-1, 0),   # Negative HR bin
    (0, -1),   # Negative movement bin
    (5, 0),    # HR bin too high
    (0, 5),    # Movement bin too high
    (-1, -1),  # Both negative
    (5, 5),    # Both too high
]


@pytest.fixture(params=VALID_STATE_COMBINATIONS)
def valid_bins(request):
    """Parametrized fixture for valid bin combinations.

    Yields:
        Tuple[int, int]: (hr_bin, movement_bin)
    """
    return request.param


@pytest.fixture(params=INVALID_STATE_COMBINATIONS)
def invalid_bins(request):
    """Parametrized fixture for invalid bin combinations.

    Yields:
        Tuple[int, int]: (hr_bin, movement_bin)
    """
    return request.param


@pytest.fixture(params=OUT_OF_RANGE_BINS)
def out_of_range_bins(request):
    """Parametrized fixture for out-of-range bin combinations.

    Yields:
        Tuple[int, int]: (hr_bin, movement_bin)
    """
    return request.param


# ============================================================================
# Age Group Test Data
# ============================================================================

ALL_AGE_GROUPS = [
    AgeGroup.INFANT,
    AgeGroup.TODDLER,
    AgeGroup.PRESCHOOL,
    AgeGroup.SCHOOL,
    AgeGroup.TEEN
]

@pytest.fixture(params=ALL_AGE_GROUPS)
def age_group(request):
    """Parametrized fixture for all age groups.

    Yields:
        AgeGroup: Each age group
    """
    return request.param


# ============================================================================
# Medical Context Test Data
# ============================================================================

ALL_MEDICAL_CONTEXTS = [
    MedicalContext.TYPICAL,
    MedicalContext.ANXIETY,
    MedicalContext.POST_SURGERY,
    MedicalContext.PAIN,
    MedicalContext.NAUSEA,
    MedicalContext.INSOMNIA,
    MedicalContext.AGITATION
]

@pytest.fixture(params=ALL_MEDICAL_CONTEXTS)
def medical_context(request):
    """Parametrized fixture for all medical contexts.

    Yields:
        MedicalContext: Each medical context
    """
    return request.param


# ============================================================================
# Mock Fixtures for AI Services
# ============================================================================

@pytest.fixture
def mock_gemini_response():
    """Provide mock Gemini API response.

    Returns:
        Dict: Mock response data
    """
    return {
        "is_valid": True,
        "safety_level": "safe",
        "message": "Valid patient state",
        "reasoning": "Heart rate and movement are appropriately correlated",
        "recommendations": []
    }


@pytest.fixture
def mock_lighting_response():
    """Provide mock lighting decision response.

    Returns:
        Dict: Mock lighting parameters
    """
    return {
        "color": "#4FC3F7",
        "color_name": "Light Blue",
        "lux": 300,
        "transition_seconds": 3,
        "reasoning": "Calming blue light for anxiety reduction"
    }


@pytest.fixture
def mock_music_response():
    """Provide mock music selection response.

    Returns:
        Dict: Mock music recommendation
    """
    return {
        "volume": 35,
        "reasoning": "Low volume calming music for rest",
        "primary_track_index": 0
    }


@pytest.fixture
def mock_vertex_service(mocker, mock_gemini_response):
    """Provide a mock VertexAIService.

    Args:
        mocker: pytest-mock fixture
        mock_gemini_response: Mock response data

    Returns:
        Mock VertexAIService instance
    """
    mock_service = mocker.Mock()
    mock_service.generate_content.return_value = "Test response"
    mock_service.generate_structured_content.return_value = mock_gemini_response
    mock_service.clear_cache.return_value = None
    mock_service.get_cache_stats.return_value = {
        "cache_size": 0,
        "cache_keys": [],
        "cache_ttl_minutes": 5
    }
    return mock_service


@pytest.fixture
def mock_music_service(mocker):
    """Provide a mock MusicService.

    Args:
        mocker: pytest-mock fixture

    Returns:
        Mock MusicService instance
    """
    from backend.models.schemas import MusicTrack

    mock_service = mocker.Mock()
    mock_service.recommend_music.return_value = [
        MusicTrack(
            title="Brahms' Lullaby",
            artist="Classical Baby",
            youtube_id="dQw4w9WgXcQ",  # Valid 11-char YouTube ID
            genre="classical",
            energy_level="very_low",
            tempo_bpm=65,
            duration_seconds=180,
            therapeutic_tags=["calming", "soothing"],
            reasoning="Calming lullaby perfect for sleep promotion with slow tempo"
        ),
        MusicTrack(
            title="Twinkle Twinkle Little Star",
            artist="Nursery Rhymes",
            youtube_id="yCjJyiqpAuU",  # Valid 11-char YouTube ID
            genre="lullaby",
            energy_level="low",
            tempo_bpm=70,
            duration_seconds=150,
            therapeutic_tags=["calming", "familiar"],
            reasoning="Familiar melody that provides comfort and relaxation for children"
        )
    ]
    return mock_service


# ============================================================================
# Cleanup Fixtures
# ============================================================================

@pytest.fixture(autouse=True)
def reset_singletons():
    """Reset singleton instances between tests.

    This ensures tests don't interfere with each other.
    """
    yield

    # Reset singletons after each test
    from backend.services.state_manager import reset_state_manager
    from backend.services.logging_service import reset_logging_service

    reset_state_manager()
    reset_logging_service()

    # Reset agent singletons
    try:
        from backend.services.vertex_ai_service import reset_vertex_ai_service
        from backend.agents.maestro import reset_maestro_agent
        from backend.agents.safety_monitor import reset_safety_monitor_agent
        from backend.agents.environment_agent import reset_environment_agent
        from backend.agents.music_therapist import reset_music_therapist_agent

        reset_vertex_ai_service()
        reset_maestro_agent()
        reset_safety_monitor_agent()
        reset_environment_agent()
        reset_music_therapist_agent()
    except ImportError:
        pass  # Agents might not be fully implemented yet
