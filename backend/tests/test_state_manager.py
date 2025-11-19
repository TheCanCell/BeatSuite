"""Unit tests for StateManager service.

This module tests all state validation, sleep detection, and history
management functionality in the StateManager service.

Test Coverage:
- State validation (HR-movement correlation)
- Sleep detection (10-minute rule)
- State history tracking
- Sleep fade schedule
- Edge cases and error handling
"""

import pytest
from datetime import datetime, timedelta

from backend.models.enums import HeartRateBin, MovementBin, AgeGroup, MedicalContext
from backend.models.schemas import PatientState
from backend.services.state_manager import (
    StateManager,
    quick_validate,
    get_validation_message,
    get_state_manager
)


# ============================================================================
# State Validation Tests
# ============================================================================

class TestStateValidation:
    """Test suite for state validation functionality."""

    def test_validate_valid_bins(self, state_manager, valid_bins):
        """Test validation passes for valid bin combinations.

        Args:
            state_manager: StateManager fixture
            valid_bins: Parametrized valid bin combinations
        """
        hr_bin, movement_bin = valid_bins

        result = state_manager.validate_state_bins(hr_bin, movement_bin)

        assert result.valid is True
        assert result.hr_bin == hr_bin
        assert result.movement_bin == movement_bin
        assert "valid" in result.message.lower() or "correlated" in result.message.lower()

    def test_validate_invalid_bins(self, state_manager, invalid_bins):
        """Test validation fails for invalid bin combinations.

        Args:
            state_manager: StateManager fixture
            invalid_bins: Parametrized invalid bin combinations
        """
        hr_bin, movement_bin = invalid_bins

        result = state_manager.validate_state_bins(hr_bin, movement_bin)

        assert result.valid is False
        assert result.hr_bin == hr_bin
        assert result.movement_bin == movement_bin
        assert "invalid" in result.message.lower()

    def test_validate_out_of_range_bins(self, state_manager, out_of_range_bins):
        """Test validation fails for out-of-range bins.

        Args:
            state_manager: StateManager fixture
            out_of_range_bins: Parametrized out-of-range bins
        """
        hr_bin, movement_bin = out_of_range_bins

        result = state_manager.validate_state_bins(hr_bin, movement_bin)

        assert result.valid is False
        assert "invalid" in result.message.lower()

    def test_validate_boundary_cases(self, state_manager):
        """Test validation at boundary conditions."""
        # Test minimum valid values
        result = state_manager.validate_state_bins(0, 0)
        assert result.valid is True

        # Test maximum valid values
        result = state_manager.validate_state_bins(4, 4)
        assert result.valid is True

        # Test adjacent bins at boundaries
        result = state_manager.validate_state_bins(0, 1)
        assert result.valid is True

        result = state_manager.validate_state_bins(4, 3)
        assert result.valid is True

    def test_validate_patient_state_valid(self, state_manager, sleeping_infant_state):
        """Test validation of a complete valid patient state.

        Args:
            state_manager: StateManager fixture
            sleeping_infant_state: Valid patient state fixture
        """
        is_valid, message = state_manager.validate_patient_state(sleeping_infant_state)

        assert is_valid is True
        assert "valid" in message.lower() or "correlated" in message.lower()

    def test_validate_patient_state_invalid(self, state_manager):
        """Test validation of an invalid patient state."""
        # This should raise ValueError during PatientState creation
        with pytest.raises(ValueError) as exc_info:
            PatientState(
                age_group=AgeGroup.INFANT,
                heart_rate=HeartRateBin.BIN_0,  # HR bin 0
                movement=MovementBin.M5,         # Movement bin 4 (too far)
                medical_context=MedicalContext.TYPICAL
            )

        assert "not correlated" in str(exc_info.value).lower()

    def test_quick_validate_helper(self):
        """Test quick_validate helper function."""
        # Valid combinations
        assert quick_validate(0, 0) is True
        assert quick_validate(2, 2) is True
        assert quick_validate(1, 2) is True
        assert quick_validate(3, 4) is True

        # Invalid combinations
        assert quick_validate(0, 3) is False
        assert quick_validate(4, 0) is False

        # Out of range
        assert quick_validate(-1, 0) is False
        assert quick_validate(5, 0) is False

    def test_get_validation_message_helper(self):
        """Test get_validation_message helper function."""
        # Valid state
        message = get_validation_message(0, 0)
        assert "valid" in message.lower()

        # Invalid state
        message = get_validation_message(0, 4)
        assert "invalid" in message.lower()


# ============================================================================
# State History Tests
# ============================================================================

class TestStateHistory:
    """Test suite for state history management."""

    def test_add_state(self, state_manager, sleeping_infant_state):
        """Test adding a state to history.

        Args:
            state_manager: StateManager fixture
            sleeping_infant_state: Patient state fixture
        """
        assert len(state_manager.state_history.states) == 0

        state_manager.add_state(sleeping_infant_state)

        assert len(state_manager.state_history.states) == 1
        assert state_manager.state_history.states[0] == sleeping_infant_state

    def test_add_multiple_states(self, state_manager, patient_state_factory):
        """Test adding multiple states to history.

        Args:
            state_manager: StateManager fixture
            patient_state_factory: Factory fixture
        """
        states = patient_state_factory.create_batch(5)

        for state in states:
            state_manager.add_state(state)

        assert len(state_manager.state_history.states) == 5

    def test_history_window_cleanup(self, state_manager):
        """Test that old states are removed from history."""
        # Add states older than the window
        old_time = datetime.utcnow() - timedelta(minutes=30)
        old_state = PatientState(
            age_group=AgeGroup.INFANT,
            heart_rate=HeartRateBin.BIN_0,
            movement=MovementBin.M1,
            timestamp=old_time
        )

        state_manager.add_state(old_state)

        # Add a recent state
        recent_state = PatientState(
            age_group=AgeGroup.INFANT,
            heart_rate=HeartRateBin.BIN_0,
            movement=MovementBin.M1
        )
        state_manager.add_state(recent_state)

        # Old state should be cleaned up (window is 20 minutes by default)
        # Only recent state should remain
        assert len(state_manager.state_history.states) <= 1

    def test_get_recent_states(self, state_manager_with_history):
        """Test getting recent states from history.

        Args:
            state_manager_with_history: StateManager with history fixture
        """
        recent = state_manager_with_history.get_recent_states(count=3)

        assert len(recent) <= 3
        assert isinstance(recent, list)
        if recent:
            assert isinstance(recent[0], dict)

    def test_clear_history(self, state_manager_with_history):
        """Test clearing state history.

        Args:
            state_manager_with_history: StateManager with history fixture
        """
        assert len(state_manager_with_history.state_history.states) > 0

        state_manager_with_history.clear_history()

        assert len(state_manager_with_history.state_history.states) == 0


# ============================================================================
# Sleep Detection Tests
# ============================================================================

class TestSleepDetection:
    """Test suite for sleep detection functionality."""

    def test_no_sleep_detection_empty_history(self, state_manager):
        """Test sleep detection with empty history.

        Args:
            state_manager: StateManager fixture
        """
        is_sleeping, duration = state_manager.detect_sleep()

        assert is_sleeping is False
        assert duration == 0

    def test_no_sleep_detection_insufficient_duration(self, state_manager):
        """Test sleep detection with insufficient duration."""
        # Add only 5 minutes of sleep (threshold is 10)
        base_time = datetime.utcnow()
        for i in range(5):
            state = PatientState(
                age_group=AgeGroup.INFANT,
                heart_rate=HeartRateBin.BIN_0,
                movement=MovementBin.M1,
                timestamp=base_time - timedelta(minutes=5-i)
            )
            state_manager.add_state(state)

        is_sleeping, duration = state_manager.detect_sleep()

        assert is_sleeping is False
        assert duration == 5

    def test_sleep_detection_threshold_met(self, state_manager_sleeping):
        """Test sleep detection when threshold is met.

        Args:
            state_manager_sleeping: StateManager with sleeping states
        """
        is_sleeping, duration = state_manager_sleeping.detect_sleep()

        assert is_sleeping is True
        assert duration >= 10  # At least 10 minutes

    def test_sleep_detection_interrupted(self, state_manager):
        """Test sleep detection with interrupted sleep."""
        base_time = datetime.utcnow()

        # Add 8 minutes of sleep
        for i in range(8):
            state = PatientState(
                age_group=AgeGroup.INFANT,
                heart_rate=HeartRateBin.BIN_0,
                movement=MovementBin.M1,
                timestamp=base_time - timedelta(minutes=10-i)
            )
            state_manager.add_state(state)

        # Add a non-sleeping state (interruption)
        awake_state = PatientState(
            age_group=AgeGroup.INFANT,
            heart_rate=HeartRateBin.BIN_2,
            movement=MovementBin.M3,
            timestamp=base_time - timedelta(minutes=2)
        )
        state_manager.add_state(awake_state)

        # Add 1 more sleep state
        state = PatientState(
            age_group=AgeGroup.INFANT,
            heart_rate=HeartRateBin.BIN_0,
            movement=MovementBin.M1,
            timestamp=base_time - timedelta(minutes=1)
        )
        state_manager.add_state(state)

        is_sleeping, duration = state_manager.detect_sleep()

        # Should only count continuous sleep from most recent
        assert is_sleeping is False  # Only 1 minute of continuous sleep
        assert duration == 1

    def test_sleep_detection_different_thresholds(self):
        """Test sleep detection with different threshold values."""
        # Manager with 5-minute threshold
        manager_5min = StateManager(sleep_threshold_minutes=5)

        base_time = datetime.utcnow()
        for i in range(6):
            state = PatientState(
                age_group=AgeGroup.INFANT,
                heart_rate=HeartRateBin.BIN_0,
                movement=MovementBin.M1,
                timestamp=base_time - timedelta(minutes=6-i)
            )
            manager_5min.add_state(state)

        is_sleeping, duration = manager_5min.detect_sleep()

        assert is_sleeping is True
        assert duration >= 5

    def test_sleep_state_property(self, sleeping_infant_state):
        """Test is_sleeping_state property.

        Args:
            sleeping_infant_state: Sleeping infant state fixture
        """
        assert sleeping_infant_state.is_sleeping_state is True

        # Non-sleeping state
        awake_state = PatientState(
            age_group=AgeGroup.INFANT,
            heart_rate=HeartRateBin.BIN_2,
            movement=MovementBin.M3
        )
        assert awake_state.is_sleeping_state is False


# ============================================================================
# Sleep Fade Schedule Tests
# ============================================================================

class TestSleepFadeSchedule:
    """Test suite for sleep fade schedule functionality."""

    def test_no_fade_when_not_sleeping(self, state_manager):
        """Test no fade schedule when not sleeping.

        Args:
            state_manager: StateManager fixture
        """
        schedule = state_manager.get_sleep_fade_schedule()

        assert schedule is None

    def test_fade_schedule_when_sleeping(self, state_manager_sleeping):
        """Test fade schedule is returned when sleeping.

        Args:
            state_manager_sleeping: StateManager with sleeping states
        """
        schedule = state_manager_sleeping.get_sleep_fade_schedule()

        assert schedule is not None
        assert schedule["should_fade"] is True
        assert schedule["fade_duration_minutes"] == 15
        assert schedule["current_sleep_minutes"] >= 10
        assert "fade_start_time" in schedule
        assert "fade_end_time" in schedule
        assert "message" in schedule

    def test_fade_schedule_timing(self, state_manager_sleeping):
        """Test fade schedule timing calculations.

        Args:
            state_manager_sleeping: StateManager with sleeping states
        """
        schedule = state_manager_sleeping.get_sleep_fade_schedule()

        # Parse timestamps
        start_time = datetime.fromisoformat(schedule["fade_start_time"])
        end_time = datetime.fromisoformat(schedule["fade_end_time"])

        # Calculate duration
        duration = (end_time - start_time).total_seconds() / 60

        assert duration == schedule["fade_duration_minutes"]

    def test_fade_schedule_custom_duration(self):
        """Test fade schedule with custom fade duration."""
        manager = StateManager(
            sleep_threshold_minutes=10,
            sleep_fade_minutes=20
        )

        # Add sleep states
        base_time = datetime.utcnow()
        for i in range(12):
            state = PatientState(
                age_group=AgeGroup.INFANT,
                heart_rate=HeartRateBin.BIN_0,
                movement=MovementBin.M1,
                timestamp=base_time - timedelta(minutes=12-i)
            )
            manager.add_state(state)

        schedule = manager.get_sleep_fade_schedule()

        assert schedule["fade_duration_minutes"] == 20


# ============================================================================
# Activity Level Tests
# ============================================================================

class TestActivityLevel:
    """Test suite for activity level determination."""

    def test_activity_level_from_bins(self, state_manager):
        """Test activity level determination from bins.

        Args:
            state_manager: StateManager fixture
        """
        # Sleeping (bins 0,0)
        activity = state_manager.get_activity_level_from_bins(
            HeartRateBin.BIN_0,
            MovementBin.M1
        )
        assert activity.value == "sleeping"

        # Resting (bins 1,1)
        activity = state_manager.get_activity_level_from_bins(
            HeartRateBin.BIN_1,
            MovementBin.M2
        )
        assert activity.value == "resting"

        # Active (bins 3,4)
        activity = state_manager.get_activity_level_from_bins(
            HeartRateBin.BIN_3,
            MovementBin.M4
        )
        assert activity.value == "active"

    def test_patient_state_activity_level(self):
        """Test activity level property on PatientState."""
        # Sleeping state
        state = PatientState(
            age_group=AgeGroup.INFANT,
            heart_rate=HeartRateBin.BIN_0,
            movement=MovementBin.M1
        )
        assert state.activity_level.value == "sleeping"

        # Active state
        state = PatientState(
            age_group=AgeGroup.SCHOOL,
            heart_rate=HeartRateBin.BIN_3,
            movement=MovementBin.M4
        )
        assert state.activity_level.value == "active"


# ============================================================================
# State Summary Tests
# ============================================================================

class TestStateSummary:
    """Test suite for state summary functionality."""

    def test_state_summary_empty(self, state_manager):
        """Test state summary with empty history.

        Args:
            state_manager: StateManager fixture
        """
        summary = state_manager.get_state_summary()

        assert summary["current_state"] is None
        assert summary["history_count"] == 0
        assert summary["is_sleeping"] is False
        assert summary["sleep_duration_minutes"] == 0
        assert summary["activity_level"] is None

    def test_state_summary_with_history(self, state_manager_with_history):
        """Test state summary with history.

        Args:
            state_manager_with_history: StateManager with history
        """
        summary = state_manager_with_history.get_state_summary()

        assert summary["current_state"] is not None
        assert summary["history_count"] == 5
        assert "is_sleeping" in summary
        assert "sleep_duration_minutes" in summary
        assert summary["activity_level"] is not None

    def test_state_summary_sleeping(self, state_manager_sleeping):
        """Test state summary when sleeping.

        Args:
            state_manager_sleeping: StateManager with sleeping states
        """
        summary = state_manager_sleeping.get_state_summary()

        assert summary["is_sleeping"] is True
        assert summary["sleep_duration_minutes"] >= 10
        assert summary["activity_level"] == "sleeping"


# ============================================================================
# Singleton Tests
# ============================================================================

class TestSingleton:
    """Test suite for StateManager singleton functionality."""

    def test_singleton_instance(self):
        """Test that get_state_manager returns singleton."""
        manager1 = get_state_manager()
        manager2 = get_state_manager()

        assert manager1 is manager2

    def test_singleton_state_persistence(self):
        """Test that singleton persists state."""
        manager = get_state_manager()
        state = PatientState(
            age_group=AgeGroup.INFANT,
            heart_rate=HeartRateBin.BIN_0,
            movement=MovementBin.M1
        )
        manager.add_state(state)

        # Get singleton again
        manager2 = get_state_manager()

        assert len(manager2.state_history.states) == 1


# ============================================================================
# Edge Cases and Error Handling
# ============================================================================

class TestEdgeCases:
    """Test suite for edge cases and error handling."""

    def test_validation_with_none_values(self, state_manager):
        """Test validation handles None values gracefully."""
        # This should be caught by type checking, but test for safety
        with pytest.raises((TypeError, AttributeError)):
            state_manager.validate_state_bins(None, 0)

    def test_empty_state_history_operations(self, state_manager):
        """Test operations on empty state history."""
        # Should not raise errors
        recent = state_manager.get_recent_states(10)
        assert recent == []

        summary = state_manager.get_state_summary()
        assert summary["history_count"] == 0

    def test_large_history_performance(self, state_manager):
        """Test performance with large state history."""
        # Add 100 states
        base_time = datetime.utcnow()
        for i in range(100):
            state = PatientState(
                age_group=AgeGroup.INFANT,
                heart_rate=HeartRateBin.BIN_1,
                movement=MovementBin.M2,
                timestamp=base_time - timedelta(seconds=100-i)
            )
            state_manager.add_state(state)

        # Should still work efficiently
        summary = state_manager.get_state_summary()
        assert summary["history_count"] <= 100  # Some may be cleaned up

    def test_state_with_all_medical_contexts(self, state_manager, medical_context):
        """Test states with all medical contexts.

        Args:
            state_manager: StateManager fixture
            medical_context: Parametrized medical context
        """
        state = PatientState(
            age_group=AgeGroup.PRESCHOOL,
            heart_rate=HeartRateBin.BIN_2,
            movement=MovementBin.M2,
            medical_context=medical_context
        )

        is_valid, message = state_manager.validate_patient_state(state)
        assert is_valid is True

    def test_state_with_all_age_groups(self, state_manager, age_group):
        """Test states with all age groups.

        Args:
            state_manager: StateManager fixture
            age_group: Parametrized age group
        """
        state = PatientState(
            age_group=age_group,
            heart_rate=HeartRateBin.BIN_2,
            movement=MovementBin.M2
        )

        is_valid, message = state_manager.validate_patient_state(state)
        assert is_valid is True


# ============================================================================
# Integration Tests (within StateManager)
# ============================================================================

class TestStateManagerIntegration:
    """Test suite for integrated StateManager workflows."""

    def test_complete_sleep_workflow(self):
        """Test complete workflow from awake to sleep detection."""
        manager = StateManager(sleep_threshold_minutes=10)

        # Start with awake states
        base_time = datetime.utcnow()
        for i in range(5):
            state = PatientState(
                age_group=AgeGroup.INFANT,
                heart_rate=HeartRateBin.BIN_2,
                movement=MovementBin.M3,
                timestamp=base_time - timedelta(minutes=20-i)
            )
            manager.add_state(state)

        # Verify not sleeping
        is_sleeping, duration = manager.detect_sleep()
        assert is_sleeping is False

        # Transition to sleep
        for i in range(12):
            state = PatientState(
                age_group=AgeGroup.INFANT,
                heart_rate=HeartRateBin.BIN_0,
                movement=MovementBin.M1,
                timestamp=base_time - timedelta(minutes=15-i) + timedelta(minutes=5)
            )
            manager.add_state(state)

        # Verify sleeping detected
        is_sleeping, duration = manager.detect_sleep()
        assert is_sleeping is True

        # Verify fade schedule available
        schedule = manager.get_sleep_fade_schedule()
        assert schedule is not None

    def test_state_summary_accuracy(self, state_manager):
        """Test accuracy of state summary across operations."""
        # Add various states
        states_data = [
            (AgeGroup.INFANT, HeartRateBin.BIN_0, MovementBin.M1),
            (AgeGroup.TODDLER, HeartRateBin.BIN_1, MovementBin.M2),
            (AgeGroup.PRESCHOOL, HeartRateBin.BIN_2, MovementBin.M2),
        ]

        for age, hr, mv in states_data:
            state = PatientState(age_group=age, heart_rate=hr, movement=mv)
            state_manager.add_state(state)

        summary = state_manager.get_state_summary()

        assert summary["history_count"] == 3
        assert summary["current_state"]["age_group"] == AgeGroup.PRESCHOOL.value
