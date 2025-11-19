"""Enumerations for Pediatric Ambient Control System.

This module defines all enumerations used throughout the application for
patient states, medical contexts, and system configurations.

Medical Context:
- Heart rate bins are correlated with movement bins
- Valid states have HR bin within ±1 of movement bin
- Sleep detection: HR 40-50 + Movement M1 for 10+ minutes
"""

from enum import Enum


class AgeGroup(str, Enum):
    """Patient age groups with corresponding developmental stages.

    Age groups determine appropriate music selection and therapeutic approaches.
    """

    INFANT = "0-1"  # Infants (0-12 months)
    TODDLER = "1-3"  # Toddlers (1-3 years)
    PRESCHOOL = "3-7"  # Preschool children (3-7 years)
    SCHOOL = "7-10"  # School-age children (7-10 years)
    TEEN = "10-15"  # Teenagers (10-15 years)

    @property
    def description(self) -> str:
        """Get human-readable description of age group."""
        descriptions = {
            self.INFANT: "Infant (0-1 year)",
            self.TODDLER: "Toddler (1-3 years)",
            self.PRESCHOOL: "Preschool (3-7 years)",
            self.SCHOOL: "School-age (7-10 years)",
            self.TEEN: "Teenager (10-15 years)"
        }
        return descriptions[self]


class HeartRateBin(str, Enum):
    """Heart rate bins representing physiological activity levels.

    Bins are based on pediatric heart rate norms and correlate with movement.
    """

    BIN_0 = "40-50"  # Very low (sleeping/deep rest)
    BIN_1 = "50-70"  # Low (resting)
    BIN_2 = "70-90"  # Normal (quiet activity)
    BIN_3 = "90-110"  # Elevated (moderate activity)
    BIN_4 = "110-130"  # High (active/exercise)

    @property
    def bin_index(self) -> int:
        """Get the numeric bin index (0-4)."""
        mapping = {
            self.BIN_0: 0,
            self.BIN_1: 1,
            self.BIN_2: 2,
            self.BIN_3: 3,
            self.BIN_4: 4
        }
        return mapping[self]

    @property
    def description(self) -> str:
        """Get human-readable description of heart rate level."""
        descriptions = {
            self.BIN_0: "Very Low (sleeping/deep rest)",
            self.BIN_1: "Low (resting)",
            self.BIN_2: "Normal (quiet activity)",
            self.BIN_3: "Elevated (moderate activity)",
            self.BIN_4: "High (active/exercise)"
        }
        return descriptions[self]

    @classmethod
    def from_index(cls, index: int) -> "HeartRateBin":
        """Create HeartRateBin from numeric index.

        Args:
            index: Bin index (0-4)

        Returns:
            HeartRateBin enum value

        Raises:
            ValueError: If index is not in range 0-4
        """
        mapping = {
            0: cls.BIN_0,
            1: cls.BIN_1,
            2: cls.BIN_2,
            3: cls.BIN_3,
            4: cls.BIN_4
        }
        if index not in mapping:
            raise ValueError(f"Heart rate bin index must be 0-4, got {index}")
        return mapping[index]


class MovementBin(str, Enum):
    """Movement bins representing physical activity levels.

    Must correlate with heart rate bins (within ±1 bin for valid states).
    """

    M1 = "M1"  # Minimal movement (sleeping/still)
    M2 = "M2"  # Light movement (resting/fidgeting)
    M3 = "M3"  # Moderate movement (sitting/quiet play)
    M4 = "M4"  # Active movement (walking/active play)
    M5 = "M5"  # High movement (running/exercise)

    @property
    def bin_index(self) -> int:
        """Get the numeric bin index (0-4)."""
        mapping = {
            self.M1: 0,
            self.M2: 1,
            self.M3: 2,
            self.M4: 3,
            self.M5: 4
        }
        return mapping[self]

    @property
    def description(self) -> str:
        """Get human-readable description of movement level."""
        descriptions = {
            self.M1: "Minimal (sleeping/still)",
            self.M2: "Light (resting/fidgeting)",
            self.M3: "Moderate (sitting/quiet play)",
            self.M4: "Active (walking/active play)",
            self.M5: "High (running/exercise)"
        }
        return descriptions[self]

    @classmethod
    def from_index(cls, index: int) -> "MovementBin":
        """Create MovementBin from numeric index.

        Args:
            index: Bin index (0-4)

        Returns:
            MovementBin enum value

        Raises:
            ValueError: If index is not in range 0-4
        """
        mapping = {
            0: cls.M1,
            1: cls.M2,
            2: cls.M3,
            3: cls.M4,
            4: cls.M5
        }
        if index not in mapping:
            raise ValueError(f"Movement bin index must be 0-4, got {index}")
        return mapping[index]


class MedicalContext(str, Enum):
    """Medical contexts that influence ambient environment decisions.

    These contexts help the AI agents make appropriate therapeutic choices.
    """

    TYPICAL = "typical"  # Normal patient condition
    ANXIETY = "anxiety"  # Patient experiencing anxiety
    POST_SURGERY = "post_surgery"  # Post-operative recovery
    PAIN = "pain"  # Patient in pain
    NAUSEA = "nausea"  # Patient experiencing nausea
    INSOMNIA = "insomnia"  # Difficulty sleeping
    AGITATION = "agitation"  # Patient agitated or restless

    @property
    def description(self) -> str:
        """Get human-readable description of medical context."""
        descriptions = {
            self.TYPICAL: "Typical/Normal condition",
            self.ANXIETY: "Experiencing anxiety",
            self.POST_SURGERY: "Post-operative recovery",
            self.PAIN: "In pain",
            self.NAUSEA: "Experiencing nausea",
            self.INSOMNIA: "Difficulty sleeping",
            self.AGITATION: "Agitated or restless"
        }
        return descriptions[self]

    @property
    def therapeutic_note(self) -> str:
        """Get therapeutic guidance for this context."""
        notes = {
            self.TYPICAL: "Standard age-appropriate environment",
            self.ANXIETY: "Calming colors (blue), soft music, lower lux",
            self.POST_SURGERY: "Warm dim lighting, gentle music",
            self.PAIN: "Distraction with bright colors, engaging music",
            self.NAUSEA: "Cool colors (green/blue), minimal stimulation",
            self.INSOMNIA: "Warm dim light, lullabies, gradual fade",
            self.AGITATION: "Calming blue light, soft rhythmic music"
        }
        return notes[self]


class ActivityLevel(str, Enum):
    """Activity levels derived from heart rate and movement combination.

    Used for music selection and environmental decisions.
    """

    SLEEPING = "sleeping"  # Deep sleep (HR 40-50, M1, 10+ min)
    RESTING = "resting"  # Resting/calm
    QUIET = "quiet"  # Quiet activity
    ACTIVE = "active"  # Moderately active
    EXERCISE = "exercise"  # High activity/exercise

    @property
    def description(self) -> str:
        """Get human-readable description of activity level."""
        descriptions = {
            self.SLEEPING: "Sleeping/Deep rest",
            self.RESTING: "Resting/Calm",
            self.QUIET: "Quiet activity",
            self.ACTIVE: "Moderately active",
            self.EXERCISE: "High activity/Exercise"
        }
        return descriptions[self]

    @property
    def music_energy(self) -> str:
        """Get recommended music energy level."""
        energy = {
            self.SLEEPING: "very_low",
            self.RESTING: "low",
            self.QUIET: "medium",
            self.ACTIVE: "high",
            self.EXERCISE: "very_high"
        }
        return energy[self]

    @property
    def lux_range(self) -> tuple[int, int]:
        """Get recommended lux range for this activity level."""
        ranges = {
            self.SLEEPING: (0, 500),
            self.RESTING: (500, 2000),
            self.QUIET: (2000, 5000),
            self.ACTIVE: (5000, 7500),
            self.EXERCISE: (7500, 10000)
        }
        return ranges[self]


class Environment(str, Enum):
    """Environment types for deployment and configuration."""

    DEVELOPMENT = "dev"
    STAGING = "staging"
    PRODUCTION = "prod"

    @property
    def is_production(self) -> bool:
        """Check if this is production environment."""
        return self == self.PRODUCTION


# Helper functions for bin operations

def validate_hr_movement_correlation(hr_bin_index: int, movement_bin_index: int) -> bool:
    """Validate that heart rate and movement bins are correlated.

    Valid states have HR bin within ±1 of movement bin (physiologically reasonable).

    Args:
        hr_bin_index: Heart rate bin index (0-4)
        movement_bin_index: Movement bin index (0-4)

    Returns:
        True if correlation is valid, False otherwise

    Examples:
        >>> validate_hr_movement_correlation(0, 0)  # Both sleeping/minimal
        True
        >>> validate_hr_movement_correlation(0, 1)  # Adjacent bins
        True
        >>> validate_hr_movement_correlation(0, 3)  # Too far apart
        False
    """
    if not (0 <= hr_bin_index <= 4 and 0 <= movement_bin_index <= 4):
        return False

    return abs(hr_bin_index - movement_bin_index) <= 1


def get_activity_level(hr_bin: HeartRateBin, movement_bin: MovementBin) -> ActivityLevel:
    """Determine activity level from HR and movement bins.

    Args:
        hr_bin: Heart rate bin
        movement_bin: Movement bin

    Returns:
        Corresponding activity level
    """
    # Average the bin indices
    avg_bin = (hr_bin.bin_index + movement_bin.bin_index) / 2

    if avg_bin <= 0.5:
        return ActivityLevel.SLEEPING
    elif avg_bin <= 1.5:
        return ActivityLevel.RESTING
    elif avg_bin <= 2.5:
        return ActivityLevel.QUIET
    elif avg_bin <= 3.5:
        return ActivityLevel.ACTIVE
    else:
        return ActivityLevel.EXERCISE
