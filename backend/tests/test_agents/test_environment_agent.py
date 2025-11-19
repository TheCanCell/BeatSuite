"""Unit tests for EnvironmentAgent.

This module tests the Environment agent including:
- Agent initialization
- Lighting decisions
- Color and lux recommendations
- Age-specific considerations
- Medical context handling
- Fallback mechanisms
"""

import pytest
from unittest.mock import Mock

from backend.agents.environment_agent import (
    EnvironmentAgent,
    get_environment_agent,
    reset_environment_agent
)
from backend.models.enums import AgeGroup, MedicalContext, ActivityLevel
from backend.models.schemas import PatientState


# ============================================================================
# Initialization Tests
# ============================================================================

class TestEnvironmentAgentInitialization:
    """Tests for Environment agent initialization."""

    def test_initialization_with_vertex_service(self, mock_vertex_service):
        """Test agent initializes with provided Vertex AI service."""
        agent = EnvironmentAgent(vertex_service=mock_vertex_service)

        assert agent.vertex_service == mock_vertex_service

    def test_initialization_without_vertex_service(self, mocker):
        """Test agent initializes with default Vertex AI service."""
        mock_get_service = mocker.patch(
            'backend.agents.environment_agent.get_vertex_ai_service'
        )
        mock_service = Mock()
        mock_get_service.return_value = mock_service

        agent = EnvironmentAgent()

        assert agent.vertex_service == mock_service
        mock_get_service.assert_called_once()


# ============================================================================
# Lighting Decision Tests
# ============================================================================

class TestLightingDecisions:
    """Tests for lighting decision making."""

    def test_decide_lighting_returns_valid_response(
        self,
        mock_vertex_service,
        mock_lighting_response,
        sleeping_infant_state
    ):
        """Test lighting decision returns valid response structure."""
        mock_vertex_service.generate_structured_content.return_value = mock_lighting_response

        agent = EnvironmentAgent(vertex_service=mock_vertex_service)
        result = agent.decide_lighting(sleeping_infant_state)

        assert "color" in result
        assert "lux" in result
        assert "reasoning" in result
        assert result["color"].startswith("#")
        assert 0 <= result["lux"] <= 1000

    def test_decide_lighting_for_sleeping(
        self,
        mock_vertex_service,
        sleeping_infant_state
    ):
        """Test lighting decision for sleeping state uses low lux."""
        response = {
            "color": "#1A237E",
            "color_name": "Deep Blue",
            "lux": 50,
            "transition_seconds": 3,
            "reasoning": "Dim blue for sleep"
        }
        mock_vertex_service.generate_structured_content.return_value = response

        agent = EnvironmentAgent(vertex_service=mock_vertex_service)
        result = agent.decide_lighting(sleeping_infant_state)

        assert result["lux"] <= 150  # Low lux for sleeping
        assert result["color"] == "#1A237E"

    def test_decide_lighting_for_active(
        self,
        mock_vertex_service,
        active_child_state
    ):
        """Test lighting decision for active state uses higher lux."""
        response = {
            "color": "#FFD54F",
            "color_name": "Cheerful Yellow",
            "lux": 650,
            "transition_seconds": 3,
            "reasoning": "Bright energizing light"
        }
        mock_vertex_service.generate_structured_content.return_value = response

        agent = EnvironmentAgent(vertex_service=mock_vertex_service)
        result = agent.decide_lighting(active_child_state)

        assert result["lux"] >= 500  # Higher lux for active
        assert result["color"] == "#FFD54F"

    def test_decide_lighting_validates_lux_range(
        self,
        mock_vertex_service,
        sleeping_infant_state
    ):
        """Test lux is constrained to valid range (0-1000)."""
        # Mock returns value outside range
        response = {
            "color": "#FFFFFF",
            "color_name": "White",
            "lux": 2000,  # Too high
            "transition_seconds": 3,
            "reasoning": "Test"
        }
        mock_vertex_service.generate_structured_content.return_value = response

        agent = EnvironmentAgent(vertex_service=mock_vertex_service)
        result = agent.decide_lighting(sleeping_infant_state)

        # Should be constrained to max
        assert result["lux"] <= 1000

    def test_decide_lighting_validates_color_format(
        self,
        mock_vertex_service,
        sleeping_infant_state
    ):
        """Test color is in valid hex format."""
        response = {
            "color": "#4FC3F7",
            "color_name": "Light Blue",
            "lux": 300,
            "transition_seconds": 3,
            "reasoning": "Calming blue"
        }
        mock_vertex_service.generate_structured_content.return_value = response

        agent = EnvironmentAgent(vertex_service=mock_vertex_service)
        result = agent.decide_lighting(sleeping_infant_state)

        assert result["color"].startswith("#")
        assert len(result["color"]) == 7  # #RRGGBB format

    def test_decide_lighting_uses_cache(
        self,
        mock_vertex_service,
        mock_lighting_response,
        sleeping_infant_state
    ):
        """Test lighting decisions use cache keys."""
        mock_vertex_service.generate_structured_content.return_value = mock_lighting_response

        agent = EnvironmentAgent(vertex_service=mock_vertex_service)
        result = agent.decide_lighting(sleeping_infant_state)

        # Verify cache key was used
        call_args = mock_vertex_service.generate_structured_content.call_args
        assert call_args[1]["cache_key"] is not None
        assert "lighting_" in call_args[1]["cache_key"]

    def test_decide_lighting_fallback_on_error(
        self,
        mock_vertex_service,
        sleeping_infant_state
    ):
        """Test lighting falls back to rule-based on AI error."""
        mock_vertex_service.generate_structured_content.side_effect = Exception("AI Error")

        agent = EnvironmentAgent(vertex_service=mock_vertex_service)
        result = agent.decide_lighting(sleeping_infant_state)

        # Should return fallback lighting
        assert "color" in result
        assert "lux" in result
        assert result["lux"] <= 150  # Sleeping state uses low lux
        assert "fallback" in result["reasoning"].lower()


# ============================================================================
# Medical Context Tests
# ============================================================================

class TestMedicalContexts:
    """Tests for medical context-specific lighting."""

    def test_lighting_for_anxiety(self, mock_vertex_service, anxious_teen_state):
        """Test lighting for anxiety uses calming colors."""
        response = {
            "color": "#4FC3F7",  # Calming blue
            "color_name": "Calming Blue",
            "lux": 250,
            "transition_seconds": 3,
            "reasoning": "Blue light for anxiety reduction"
        }
        mock_vertex_service.generate_structured_content.return_value = response

        agent = EnvironmentAgent(vertex_service=mock_vertex_service)
        result = agent.decide_lighting(anxious_teen_state)

        # Verify anxiety context was included in prompt
        call_args = mock_vertex_service.generate_structured_content.call_args
        prompt = call_args[0][0]
        assert "anxiety" in prompt.lower()

    def test_lighting_for_post_surgery(self, mock_vertex_service, post_surgery_state):
        """Test lighting for post-surgery is gentle."""
        response = {
            "color": "#FFF3E0",  # Warm white
            "color_name": "Warm White",
            "lux": 200,
            "transition_seconds": 5,
            "reasoning": "Gentle warm light for recovery"
        }
        mock_vertex_service.generate_structured_content.return_value = response

        agent = EnvironmentAgent(vertex_service=mock_vertex_service)
        result = agent.decide_lighting(post_surgery_state)

        assert result["lux"] <= 300  # Gentle lighting
        assert result["transition_seconds"] >= 3  # Slow transition


# ============================================================================
# Age Group Tests
# ============================================================================

class TestAgeGroups:
    """Tests for age-specific lighting decisions."""

    @pytest.mark.parametrize("age_group,expected_considerations", [
        (AgeGroup.INFANT, "infant"),
        (AgeGroup.TODDLER, "toddler"),
        (AgeGroup.PRESCHOOL, "preschool"),
        (AgeGroup.SCHOOL, "school"),
        (AgeGroup.TEEN, "teen")
    ])
    def test_lighting_includes_age_considerations(
        self,
        mock_vertex_service,
        mock_lighting_response,
        age_group,
        expected_considerations
    ):
        """Test lighting decisions include age-specific considerations."""
        from backend.models.enums import HeartRateBin, MovementBin

        mock_vertex_service.generate_structured_content.return_value = mock_lighting_response

        state = PatientState(
            age_group=age_group,
            heart_rate=HeartRateBin.BIN_2,
            movement=MovementBin.M2,
            medical_context=MedicalContext.TYPICAL
        )

        agent = EnvironmentAgent(vertex_service=mock_vertex_service)
        result = agent.decide_lighting(state)

        # Verify age group was included in prompt
        call_args = mock_vertex_service.generate_structured_content.call_args
        prompt = call_args[0][0]
        assert age_group.value in prompt


# ============================================================================
# Activity Level Tests
# ============================================================================

class TestActivityLevels:
    """Tests for activity level-based lighting."""

    def test_fallback_lighting_for_sleeping(self, mock_vertex_service):
        """Test fallback lighting for sleeping state uses low lux."""
        from backend.models.enums import HeartRateBin, MovementBin

        # Force fallback by causing AI error
        mock_vertex_service.generate_structured_content.side_effect = Exception("AI Error")

        # Sleeping state: HR 40-50 (BIN_0), Movement M1
        state = PatientState(
            age_group=AgeGroup.PRESCHOOL,
            heart_rate=HeartRateBin.BIN_0,
            movement=MovementBin.M1,
            medical_context=MedicalContext.TYPICAL
        )

        agent = EnvironmentAgent(vertex_service=mock_vertex_service)
        result = agent.decide_lighting(state)

        # Verify lux is appropriate for sleeping
        assert 50 <= result["lux"] <= 150

    def test_fallback_lighting_for_active(self, mock_vertex_service):
        """Test fallback lighting for active state uses higher lux."""
        from backend.models.enums import HeartRateBin, MovementBin

        # Force fallback by causing AI error
        mock_vertex_service.generate_structured_content.side_effect = Exception("AI Error")

        # Active state: HR 90-110 (BIN_3), Movement M4
        state = PatientState(
            age_group=AgeGroup.PRESCHOOL,
            heart_rate=HeartRateBin.BIN_3,
            movement=MovementBin.M4,
            medical_context=MedicalContext.TYPICAL
        )

        agent = EnvironmentAgent(vertex_service=mock_vertex_service)
        result = agent.decide_lighting(state)

        # Verify lux is appropriate for active
        assert 500 <= result["lux"] <= 1000


# ============================================================================
# Singleton Tests
# ============================================================================

class TestSingleton:
    """Tests for singleton pattern."""

    def test_get_environment_agent_returns_singleton(self, mocker):
        """Test get_environment_agent returns same instance."""
        mock_get_service = mocker.patch(
            'backend.agents.environment_agent.get_vertex_ai_service'
        )
        mock_get_service.return_value = Mock()

        reset_environment_agent()

        instance1 = get_environment_agent()
        instance2 = get_environment_agent()

        assert instance1 is instance2

    def test_reset_environment_agent(self, mocker):
        """Test reset_environment_agent creates new instance."""
        mock_get_service = mocker.patch(
            'backend.agents.environment_agent.get_vertex_ai_service'
        )
        mock_get_service.return_value = Mock()

        instance1 = get_environment_agent()
        reset_environment_agent()
        instance2 = get_environment_agent()

        assert instance1 is not instance2
