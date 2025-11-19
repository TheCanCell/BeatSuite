"""Pydantic models for Pediatric Ambient Control System.

This module defines all data models used for API requests, responses,
and internal data structures. All models use Pydantic v2 for validation.

Type Hints:
- All models are fully type-hinted for mypy compatibility
- Use Python 3.11+ features where appropriate
- Validation happens automatically on instantiation
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, field_validator, model_validator

from .enums import (
    AgeGroup,
    HeartRateBin,
    MovementBin,
    MedicalContext,
    ActivityLevel,
    validate_hr_movement_correlation
)


# ============================================================================
# Patient State Models
# ============================================================================

class PatientState(BaseModel):
    """Represents the current state of a pediatric patient.

    This is the core model that drives all AI agent decisions.
    All fields are validated to ensure physiologically reasonable states.

    Attributes:
        age_group: Patient age category
        heart_rate: Heart rate bin (40-50, 50-70, 70-90, 90-110, 110-130)
        movement: Movement level (M1-M5)
        medical_context: Current medical condition/context
        timestamp: When this state was recorded
    """

    age_group: AgeGroup = Field(
        ...,
        description="Patient age group for age-appropriate content selection"
    )

    heart_rate: HeartRateBin = Field(
        ...,
        description="Heart rate bin representing physiological activity"
    )

    movement: MovementBin = Field(
        ...,
        description="Movement level that must correlate with heart rate"
    )

    medical_context: MedicalContext = Field(
        default=MedicalContext.TYPICAL,
        description="Medical context influencing therapeutic decisions"
    )

    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="When this state was recorded"
    )

    @model_validator(mode='after')
    def validate_correlation(self) -> 'PatientState':
        """Validate that heart rate and movement are correlated.

        Heart rate and movement must be within ±1 bin of each other
        to represent physiologically reasonable states.

        Raises:
            ValueError: If HR and movement bins are not correlated
        """
        hr_index = self.heart_rate.bin_index
        movement_index = self.movement.bin_index

        if not validate_hr_movement_correlation(hr_index, movement_index):
            raise ValueError(
                f"Invalid state: HR bin {hr_index} ({self.heart_rate.value}) "
                f"and Movement bin {movement_index} ({self.movement.value}) "
                f"are not correlated. They must be within ±1 bin. "
                f"Example: HR 40-50 (bin 0) requires Movement M1 or M2 (bin 0-1)."
            )

        return self

    @property
    def activity_level(self) -> ActivityLevel:
        """Derive activity level from HR and movement.

        Returns:
            ActivityLevel enum based on averaged bin indices
        """
        from .enums import get_activity_level
        return get_activity_level(self.heart_rate, self.movement)

    @property
    def is_sleeping_state(self) -> bool:
        """Check if state indicates patient is likely sleeping.

        Returns:
            True if HR is 40-50 and movement is M1
        """
        return (
            self.heart_rate == HeartRateBin.BIN_0 and
            self.movement == MovementBin.M1
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for logging/serialization.

        Returns:
            Dictionary representation of patient state
        """
        return {
            "age_group": self.age_group.value,
            "heart_rate": self.heart_rate.value,
            "movement": self.movement.value,
            "medical_context": self.medical_context.value,
            "activity_level": self.activity_level.value,
            "timestamp": self.timestamp.isoformat()
        }


class StateHistory(BaseModel):
    """History of patient states for sleep detection and trends.

    Attributes:
        states: List of historical patient states
        window_minutes: Time window for analysis (default 15 minutes)
    """

    states: List[PatientState] = Field(
        default_factory=list,
        description="Chronological list of patient states"
    )

    window_minutes: int = Field(
        default=15,
        ge=1,
        le=60,
        description="Time window for state analysis in minutes"
    )

    def add_state(self, state: PatientState) -> None:
        """Add a new state to history.

        Args:
            state: Patient state to add
        """
        self.states.append(state)
        self._cleanup_old_states()

    def _cleanup_old_states(self) -> None:
        """Remove states outside the time window."""
        if not self.states:
            return

        cutoff = datetime.utcnow().timestamp() - (self.window_minutes * 60)
        self.states = [
            s for s in self.states
            if s.timestamp.timestamp() > cutoff
        ]

    def get_sleep_duration_minutes(self) -> int:
        """Calculate continuous sleep duration.

        Returns:
            Number of minutes in continuous sleeping state
        """
        if not self.states:
            return 0

        # Check from most recent backwards
        sleep_count = 0
        for state in reversed(self.states):
            if state.is_sleeping_state:
                sleep_count += 1
            else:
                break

        # Assume states are recorded every minute (or adjust based on actual interval)
        return sleep_count


# ============================================================================
# Light/Environment Response Models
# ============================================================================

class LightConfiguration(BaseModel):
    """Configuration for ambient lighting.

    Attributes:
        color: Hex color code for light
        lux: Illuminance level (0-10000)
        reasoning: AI agent's explanation for this choice
    """

    color: str = Field(
        ...,
        pattern=r'^#[0-9A-Fa-f]{6}$',
        description="Hex color code (e.g., #FF5733)"
    )

    lux: int = Field(
        ...,
        ge=0,
        le=10000,
        description="Illuminance in lux (0-10000)"
    )

    reasoning: str = Field(
        ...,
        min_length=10,
        max_length=500,
        description="Explanation of why this lighting was chosen"
    )

    @property
    def brightness_percent(self) -> float:
        """Get brightness as percentage.

        Returns:
            Brightness percentage (0-100)
        """
        return (self.lux / 10000) * 100


# ============================================================================
# Music Response Models
# ============================================================================

class MusicTrack(BaseModel):
    """Music track information.

    Attributes:
        title: Song title
        artist: Artist name
        youtube_id: YouTube video ID for playback
        spotify_id: Spotify track ID (optional)
        genre: Music genre
        energy_level: Energy level (very_low to very_high)
        tempo_bpm: Tempo in beats per minute
        duration_seconds: Track duration
        therapeutic_tags: Tags for therapeutic properties
        reasoning: Why this track was selected
    """

    title: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Song title"
    )

    artist: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Artist or composer name"
    )

    youtube_id: str = Field(
        ...,
        min_length=11,
        max_length=11,
        description="YouTube video ID (11 characters)"
    )

    spotify_id: Optional[str] = Field(
        default=None,
        description="Spotify track ID (optional)"
    )

    genre: str = Field(
        ...,
        description="Music genre (e.g., lullaby, pop, classical)"
    )

    energy_level: str = Field(
        ...,
        description="Energy level: very_low, low, medium, high, very_high"
    )

    tempo_bpm: Optional[int] = Field(
        default=None,
        ge=40,
        le=200,
        description="Tempo in beats per minute"
    )

    duration_seconds: Optional[int] = Field(
        default=None,
        ge=0,
        description="Track duration in seconds"
    )

    therapeutic_tags: List[str] = Field(
        default_factory=list,
        description="Tags like 'calming', 'energizing', 'anxiety-reducing'"
    )

    reasoning: str = Field(
        ...,
        min_length=10,
        max_length=500,
        description="Explanation of why this music was chosen"
    )

    @property
    def youtube_url(self) -> str:
        """Get full YouTube URL.

        Returns:
            Full YouTube watch URL
        """
        return f"https://www.youtube.com/watch?v={self.youtube_id}"

    @property
    def youtube_embed_url(self) -> str:
        """Get YouTube embed URL for iframe.

        Returns:
            YouTube embed URL
        """
        return f"https://www.youtube.com/embed/{self.youtube_id}"


# ============================================================================
# API Request Models
# ============================================================================

class OrchestrationRequest(BaseModel):
    """Request to orchestrate ambient environment via AI agents.

    Attributes:
        age_group: Patient age category
        heart_rate: Heart rate bin
        movement: Movement level
        medical_context: Medical condition context
    """

    age_group: AgeGroup = Field(
        ...,
        description="Patient age group"
    )

    heart_rate: HeartRateBin = Field(
        ...,
        description="Heart rate bin"
    )

    movement: MovementBin = Field(
        ...,
        description="Movement level"
    )

    medical_context: MedicalContext = Field(
        default=MedicalContext.TYPICAL,
        description="Medical context"
    )

    def to_patient_state(self) -> PatientState:
        """Convert to PatientState model.

        Returns:
            PatientState instance

        Raises:
            ValueError: If state validation fails
        """
        return PatientState(
            age_group=self.age_group,
            heart_rate=self.heart_rate,
            movement=self.movement,
            medical_context=self.medical_context
        )


class StateValidationRequest(BaseModel):
    """Request to validate a patient state.

    Attributes:
        heart_rate_bin: HR bin index (0-4)
        movement_bin: Movement bin index (0-4)
    """

    heart_rate_bin: int = Field(
        ...,
        ge=0,
        le=4,
        description="Heart rate bin index (0-4)"
    )

    movement_bin: int = Field(
        ...,
        ge=0,
        le=4,
        description="Movement bin index (0-4)"
    )


# ============================================================================
# API Response Models
# ============================================================================

class StateValidationResponse(BaseModel):
    """Response for state validation.

    Attributes:
        valid: Whether the state is valid
        message: Explanation of validation result
        hr_bin: Heart rate bin index
        movement_bin: Movement bin index
    """

    valid: bool = Field(
        ...,
        description="Whether state is physiologically valid"
    )

    message: str = Field(
        ...,
        description="Explanation of validation result"
    )

    hr_bin: int = Field(
        ...,
        description="Heart rate bin index"
    )

    movement_bin: int = Field(
        ...,
        description="Movement bin index"
    )


class OrchestrationResponse(BaseModel):
    """Complete response from agent orchestration.

    Attributes:
        light: Light configuration
        music: Music track selection
        patient_state: The patient state that was processed
        sleep_detected: Whether sleep was detected
        sleep_duration_minutes: Minutes in continuous sleep state
    """

    light: LightConfiguration = Field(
        ...,
        description="Lighting configuration from Environment Agent"
    )

    music: MusicTrack = Field(
        ...,
        description="Music selection from Music Therapist Agent"
    )

    patient_state: Dict[str, Any] = Field(
        ...,
        description="Patient state that was processed"
    )

    sleep_detected: bool = Field(
        default=False,
        description="Whether continuous sleep was detected"
    )

    sleep_duration_minutes: int = Field(
        default=0,
        ge=0,
        description="Minutes in continuous sleeping state"
    )


class HealthCheckResponse(BaseModel):
    """Health check response.

    Attributes:
        status: Health status
        timestamp: Current server time
        version: API version
        environment: Deployment environment
    """

    status: str = Field(
        default="healthy",
        description="Health status: healthy, degraded, unhealthy"
    )

    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Current server timestamp"
    )

    version: str = Field(
        default="1.0.0",
        description="API version"
    )

    environment: str = Field(
        ...,
        description="Deployment environment"
    )


class ErrorResponse(BaseModel):
    """Error response model.

    Attributes:
        error: Error type/code
        message: Human-readable error message
        detail: Additional error details
        timestamp: When the error occurred
    """

    error: str = Field(
        ...,
        description="Error type or code"
    )

    message: str = Field(
        ...,
        description="Human-readable error message"
    )

    detail: Optional[str] = Field(
        default=None,
        description="Additional error details"
    )

    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Error timestamp"
    )


# ============================================================================
# Preset Models
# ============================================================================

class PresetScenario(BaseModel):
    """Predefined scenario for quick testing/demo.

    Attributes:
        name: Scenario name
        description: Scenario description
        patient_state: Pre-configured patient state
    """

    name: str = Field(
        ...,
        description="Scenario name (e.g., 'Sleeping Infant')"
    )

    description: str = Field(
        ...,
        description="Brief description of scenario"
    )

    patient_state: OrchestrationRequest = Field(
        ...,
        description="Pre-configured patient state"
    )


# ============================================================================
# Logging Models
# ============================================================================

class ActivityLogEntry(BaseModel):
    """Entry in the activity log.

    Attributes:
        timestamp: When the activity occurred
        patient_state: Patient state at time of activity
        light_config: Light configuration applied
        music_track: Music track selected
        agent_reasoning: Combined reasoning from agents
    """

    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Activity timestamp"
    )

    patient_state: Dict[str, Any] = Field(
        ...,
        description="Patient state snapshot"
    )

    light_config: Dict[str, Any] = Field(
        ...,
        description="Light configuration applied"
    )

    music_track: Dict[str, Any] = Field(
        ...,
        description="Music track information"
    )

    agent_reasoning: Dict[str, str] = Field(
        default_factory=dict,
        description="Reasoning from each agent"
    )
