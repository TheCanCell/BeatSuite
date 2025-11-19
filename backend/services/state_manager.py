"""State management service for patient state validation and sleep detection.

This service handles:
- State validation (HR-movement correlation)
- Sleep detection (10-minute rule)
- State history tracking
- Activity level determination

Medical Context:
- Valid states have HR bin within ±1 of movement bin
- Sleep detection: HR 40-50 + Movement M1 for 10+ consecutive minutes
- Sleep timer: After 10 minutes of sleep, initiate 15-minute fade to off
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

from backend.models.enums import (
    HeartRateBin,
    MovementBin,
    ActivityLevel,
    validate_hr_movement_correlation,
    get_activity_level
)
from backend.models.schemas import PatientState, StateHistory, StateValidationResponse

logger = logging.getLogger(__name__)


class StateManager:
    """Manages patient state validation, history, and sleep detection.

    This service maintains state history and provides validation logic
    that enforces physiological constraints.

    Attributes:
        state_history: Historical states for trend analysis
        sleep_threshold_minutes: Minutes of continuous sleep to trigger detection
        sleep_fade_minutes: Minutes to fade light after sleep detected
    """

    def __init__(
        self,
        sleep_threshold_minutes: int = 10,
        sleep_fade_minutes: int = 15,
        history_window_minutes: int = 20
    ):
        """Initialize StateManager.

        Args:
            sleep_threshold_minutes: Minutes of sleep to trigger detection (default: 10)
            sleep_fade_minutes: Minutes to fade light after sleep (default: 15)
            history_window_minutes: Time window for state history (default: 20)
        """
        self.sleep_threshold_minutes = sleep_threshold_minutes
        self.sleep_fade_minutes = sleep_fade_minutes
        self.state_history = StateHistory(window_minutes=history_window_minutes)

        logger.info(
            f"StateManager initialized: "
            f"sleep_threshold={sleep_threshold_minutes}min, "
            f"fade={sleep_fade_minutes}min, "
            f"history_window={history_window_minutes}min"
        )

    def validate_state_bins(
        self,
        hr_bin_index: int,
        movement_bin_index: int
    ) -> StateValidationResponse:
        """Validate heart rate and movement bin correlation.

        Args:
            hr_bin_index: Heart rate bin index (0-4)
            movement_bin_index: Movement bin index (0-4)

        Returns:
            StateValidationResponse with validation result

        Examples:
            >>> manager = StateManager()
            >>> result = manager.validate_state_bins(0, 0)
            >>> assert result.valid == True
            >>> result = manager.validate_state_bins(0, 3)
            >>> assert result.valid == False
        """
        # Validate bin indices are in range
        if not (0 <= hr_bin_index <= 4):
            return StateValidationResponse(
                valid=False,
                message=f"Invalid heart rate bin: {hr_bin_index}. Must be 0-4.",
                hr_bin=hr_bin_index,
                movement_bin=movement_bin_index
            )

        if not (0 <= movement_bin_index <= 4):
            return StateValidationResponse(
                valid=False,
                message=f"Invalid movement bin: {movement_bin_index}. Must be 0-4.",
                hr_bin=hr_bin_index,
                movement_bin=movement_bin_index
            )

        # Check correlation
        is_valid = validate_hr_movement_correlation(hr_bin_index, movement_bin_index)

        if is_valid:
            message = (
                f"Valid state: HR bin {hr_bin_index} and Movement bin {movement_bin_index} "
                f"are correlated (within ±1 bin)."
            )
        else:
            bin_diff = abs(hr_bin_index - movement_bin_index)
            message = (
                f"Invalid state: HR bin {hr_bin_index} and Movement bin {movement_bin_index} "
                f"are {bin_diff} bins apart. They must be within ±1 bin for physiological validity. "
                f"Example: HR bin 0 (40-50 bpm, sleeping) requires Movement bin 0 or 1 (M1 or M2)."
            )

        logger.debug(f"State validation: {message}")

        return StateValidationResponse(
            valid=is_valid,
            message=message,
            hr_bin=hr_bin_index,
            movement_bin=movement_bin_index
        )

    def validate_patient_state(self, state: PatientState) -> Tuple[bool, str]:
        """Validate a complete patient state.

        Args:
            state: Patient state to validate

        Returns:
            Tuple of (is_valid, message)
        """
        hr_index = state.heart_rate.bin_index
        movement_index = state.movement.bin_index

        validation = self.validate_state_bins(hr_index, movement_index)
        return validation.valid, validation.message

    def add_state(self, state: PatientState) -> None:
        """Add a new patient state to history.

        Args:
            state: Patient state to record
        """
        self.state_history.add_state(state)
        logger.debug(
            f"State added: HR={state.heart_rate.value}, "
            f"Movement={state.movement.value}, "
            f"Activity={state.activity_level.value}"
        )

    def detect_sleep(self) -> Tuple[bool, int]:
        """Detect if patient is in continuous sleep state.

        Sleep is detected when:
        - HR is 40-50 (bin 0)
        - Movement is M1 (bin 0)
        - Duration >= sleep_threshold_minutes

        Returns:
            Tuple of (is_sleeping, duration_minutes)

        Examples:
            >>> manager = StateManager(sleep_threshold_minutes=10)
            >>> # Assume 12 minutes of sleep states added
            >>> is_sleeping, duration = manager.detect_sleep()
            >>> assert is_sleeping == True
            >>> assert duration >= 10
        """
        if not self.state_history.states:
            return False, 0

        # Get continuous sleep duration from most recent states
        sleep_duration = self.state_history.get_sleep_duration_minutes()

        is_sleeping = sleep_duration >= self.sleep_threshold_minutes

        if is_sleeping:
            logger.info(
                f"Sleep detected: {sleep_duration} minutes of continuous sleep "
                f"(threshold: {self.sleep_threshold_minutes} minutes)"
            )
        else:
            logger.debug(
                f"No sleep detected: {sleep_duration} minutes "
                f"(need {self.sleep_threshold_minutes} minutes)"
            )

        return is_sleeping, sleep_duration

    def get_sleep_fade_schedule(self) -> Optional[Dict[str, any]]:
        """Get light fade schedule if sleep is detected.

        Returns:
            Dictionary with fade schedule, or None if not sleeping

        Example Response:
            {
                "should_fade": True,
                "fade_duration_minutes": 15,
                "current_sleep_minutes": 12,
                "fade_start_time": "2024-11-18T20:00:00Z",
                "fade_end_time": "2024-11-18T20:15:00Z"
            }
        """
        is_sleeping, sleep_duration = self.detect_sleep()

        if not is_sleeping:
            return None

        now = datetime.utcnow()
        fade_end = now + timedelta(minutes=self.sleep_fade_minutes)

        return {
            "should_fade": True,
            "fade_duration_minutes": self.sleep_fade_minutes,
            "current_sleep_minutes": sleep_duration,
            "fade_start_time": now.isoformat(),
            "fade_end_time": fade_end.isoformat(),
            "message": (
                f"Patient has been sleeping for {sleep_duration} minutes. "
                f"Initiating {self.sleep_fade_minutes}-minute fade to off."
            )
        }

    def get_activity_level_from_bins(
        self,
        hr_bin: HeartRateBin,
        movement_bin: MovementBin
    ) -> ActivityLevel:
        """Determine activity level from HR and movement bins.

        Args:
            hr_bin: Heart rate bin
            movement_bin: Movement bin

        Returns:
            Corresponding ActivityLevel enum
        """
        return get_activity_level(hr_bin, movement_bin)

    def get_state_summary(self) -> Dict[str, any]:
        """Get summary of current state and history.

        Returns:
            Dictionary with state summary

        Example Response:
            {
                "current_state": {...},
                "history_count": 15,
                "is_sleeping": True,
                "sleep_duration_minutes": 12,
                "activity_level": "sleeping"
            }
        """
        is_sleeping, sleep_duration = self.detect_sleep()

        current_state = None
        activity_level = None

        if self.state_history.states:
            latest = self.state_history.states[-1]
            current_state = latest.to_dict()
            activity_level = latest.activity_level.value

        return {
            "current_state": current_state,
            "history_count": len(self.state_history.states),
            "history_window_minutes": self.state_history.window_minutes,
            "is_sleeping": is_sleeping,
            "sleep_duration_minutes": sleep_duration,
            "activity_level": activity_level,
            "sleep_threshold_minutes": self.sleep_threshold_minutes
        }

    def clear_history(self) -> None:
        """Clear all state history.

        Useful for testing or resetting between patients.
        """
        self.state_history.states = []
        logger.info("State history cleared")

    def get_recent_states(self, count: int = 10) -> List[Dict[str, any]]:
        """Get most recent states from history.

        Args:
            count: Number of recent states to retrieve

        Returns:
            List of state dictionaries (most recent first)
        """
        recent = self.state_history.states[-count:] if self.state_history.states else []
        return [state.to_dict() for state in reversed(recent)]


# ============================================================================
# Singleton Instance (Optional - can also use dependency injection)
# ============================================================================

_state_manager_instance: Optional[StateManager] = None


def get_state_manager() -> StateManager:
    """Get or create StateManager singleton instance.

    This is useful for dependency injection in FastAPI.

    Returns:
        StateManager instance
    """
    global _state_manager_instance

    if _state_manager_instance is None:
        _state_manager_instance = StateManager()
        logger.info("StateManager singleton created")

    return _state_manager_instance


def reset_state_manager() -> None:
    """Reset the StateManager singleton.

    Useful for testing.
    """
    global _state_manager_instance
    _state_manager_instance = None
    logger.info("StateManager singleton reset")


# ============================================================================
# Helper Functions for Quick Validation
# ============================================================================

def quick_validate(hr_bin_index: int, movement_bin_index: int) -> bool:
    """Quick validation without creating StateManager instance.

    Args:
        hr_bin_index: Heart rate bin index (0-4)
        movement_bin_index: Movement bin index (0-4)

    Returns:
        True if valid, False otherwise

    Examples:
        >>> quick_validate(0, 0)
        True
        >>> quick_validate(0, 3)
        False
    """
    if not (0 <= hr_bin_index <= 4 and 0 <= movement_bin_index <= 4):
        return False

    return validate_hr_movement_correlation(hr_bin_index, movement_bin_index)


def get_validation_message(hr_bin_index: int, movement_bin_index: int) -> str:
    """Get validation message for given bins.

    Args:
        hr_bin_index: Heart rate bin index (0-4)
        movement_bin_index: Movement bin index (0-4)

    Returns:
        Human-readable validation message
    """
    manager = StateManager()
    result = manager.validate_state_bins(hr_bin_index, movement_bin_index)
    return result.message
