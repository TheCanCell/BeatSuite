"""Unit tests for SafetyMonitorAgent.

This module tests the Safety Monitor agent including:
- Agent initialization
- Patient state validation
- Rule-based and AI-powered validation
- Intervention safety assessment
- Fallback handling
"""

import pytest
from unittest.mock import Mock

from backend.agents.safety_monitor import (
    SafetyMonitorAgent,
    get_safety_monitor_agent,
    reset_safety_monitor_agent
)
from backend.models.enums import AgeGroup, HeartRateBin, MovementBin, MedicalContext
from backend.models.schemas import PatientState


# ============================================================================
# Initialization Tests
# ============================================================================

class TestSafetyMonitorInitialization:
    """Tests for Safety Monitor agent initialization."""

    def test_initialization_with_vertex_service(self, mock_vertex_service):
        """Test agent initializes with provided Vertex AI service."""
        agent = SafetyMonitorAgent(vertex_service=mock_vertex_service)

        assert agent.vertex_service == mock_vertex_service

    def test_initialization_without_vertex_service(self, mocker):
        """Test agent initializes with default Vertex AI service."""
        mock_get_service = mocker.patch(
            'backend.agents.safety_monitor.get_vertex_ai_service'
        )
        mock_service = Mock()
        mock_get_service.return_value = mock_service

        agent = SafetyMonitorAgent()

        assert agent.vertex_service == mock_service
        mock_get_service.assert_called_once()


# ============================================================================
# State Validation Tests
# ============================================================================

class TestStateValidation:
    """Tests for patient state validation."""

    def test_validate_valid_state(
        self,
        mock_vertex_service,
        sleeping_infant_state,
        mock_gemini_response
    ):
        """Test validation of valid patient state."""
        mock_vertex_service.generate_structured_content.return_value = mock_gemini_response

        agent = SafetyMonitorAgent(vertex_service=mock_vertex_service)
        result = agent.validate_state(sleeping_infant_state)

        assert result["is_valid"] == True
        assert result["safety_level"] == "safe"
        assert "message" in result
        assert "reasoning" in result
        assert "recommendations" in result

    def test_validate_invalid_correlation(self, mock_vertex_service, mock_gemini_response):
        """Test validation rejects invalid HR-movement correlation."""
        # Create state with invalid correlation (HR bin 0, Movement bin 4)
        invalid_state = PatientState(
            age_group=AgeGroup.INFANT,
            heart_rate=HeartRateBin.BIN_0,  # 40-50
            movement=MovementBin.M4,         # Very active (bin 3)
            medical_context=MedicalContext.TYPICAL
        )

        mock_vertex_service.generate_structured_content.return_value = mock_gemini_response

        agent = SafetyMonitorAgent(vertex_service=mock_vertex_service)
        result = agent.validate_state(invalid_state)

        # Rule-based validation should override AI validation
        assert result["is_valid"] == False
        assert result["safety_level"] == "unsafe"
        assert "not physiologically correlated" in result["message"]

    def test_validate_valid_correlation_boundaries(
        self,
        mock_vertex_service,
        mock_gemini_response
    ):
        """Test validation accepts states at correlation boundaries (±1 bin)."""
        # Test HR bin 2, Movement bin 1 (within ±1)
        valid_state = PatientState(
            age_group=AgeGroup.PRESCHOOL,
            heart_rate=HeartRateBin.BIN_2,  # 70-90
            movement=MovementBin.M2,         # bin 1
            medical_context=MedicalContext.TYPICAL
        )

        mock_vertex_service.generate_structured_content.return_value = mock_gemini_response

        agent = SafetyMonitorAgent(vertex_service=mock_vertex_service)
        result = agent.validate_state(valid_state)

        assert result["is_valid"] == True

    def test_validate_different_medical_contexts(
        self,
        mock_vertex_service,
        mock_gemini_response,
        anxious_teen_state,
        post_surgery_state
    ):
        """Test validation handles different medical contexts."""
        mock_vertex_service.generate_structured_content.return_value = mock_gemini_response

        agent = SafetyMonitorAgent(vertex_service=mock_vertex_service)

        # Test anxiety context
        result_anxiety = agent.validate_state(anxious_teen_state)
        assert result_anxiety is not None

        # Test post-surgery context
        result_surgery = agent.validate_state(post_surgery_state)
        assert result_surgery is not None

        # Verify Vertex AI was called with appropriate context
        assert mock_vertex_service.generate_structured_content.call_count == 2

    def test_validate_caches_responses(self, mock_vertex_service, sleeping_infant_state):
        """Test validation uses cache keys for repeated states."""
        mock_vertex_service.generate_structured_content.return_value = {
            "is_valid": True,
            "safety_level": "safe",
            "message": "Valid",
            "reasoning": "Test",
            "recommendations": []
        }

        agent = SafetyMonitorAgent(vertex_service=mock_vertex_service)

        # First validation
        result1 = agent.validate_state(sleeping_infant_state)

        # Verify cache key was used
        call_args = mock_vertex_service.generate_structured_content.call_args
        assert call_args[1]["cache_key"] is not None
        assert "safety_" in call_args[1]["cache_key"]

    def test_validate_fallback_on_ai_failure(self, mock_vertex_service):
        """Test validation falls back to rule-based on AI failure."""
        # Mock AI failure
        mock_vertex_service.generate_structured_content.side_effect = Exception("AI Error")

        # Valid state (should pass rule-based validation)
        valid_state = PatientState(
            age_group=AgeGroup.PRESCHOOL,
            heart_rate=HeartRateBin.BIN_2,
            movement=MovementBin.M2,
            medical_context=MedicalContext.TYPICAL
        )

        agent = SafetyMonitorAgent(vertex_service=mock_vertex_service)
        result = agent.validate_state(valid_state)

        # Should still validate successfully with fallback
        assert result["is_valid"] == True
        assert result["safety_level"] == "caution"
        assert "rule-based" in result["reasoning"].lower()

    def test_validate_fallback_rejects_invalid(self, mock_vertex_service):
        """Test fallback correctly rejects invalid states."""
        mock_vertex_service.generate_structured_content.side_effect = Exception("AI Error")

        # Invalid state
        invalid_state = PatientState(
            age_group=AgeGroup.INFANT,
            heart_rate=HeartRateBin.BIN_0,
            movement=MovementBin.M4,
            medical_context=MedicalContext.TYPICAL
        )

        agent = SafetyMonitorAgent(vertex_service=mock_vertex_service)
        result = agent.validate_state(invalid_state)

        assert result["is_valid"] == False
        assert result["safety_level"] == "unsafe"


# ============================================================================
# Intervention Safety Tests
# ============================================================================

class TestInterventionSafety:
    """Tests for intervention safety assessment."""

    def test_assess_intervention_safety_valid_state(
        self,
        mock_vertex_service,
        sleeping_infant_state
    ):
        """Test intervention safety assessment for valid state."""
        mock_response = {
            "is_safe": True,
            "lighting_safety": "safe",
            "music_safety": "safe",
            "recommendations": []
        }
        mock_vertex_service.generate_structured_content.return_value = mock_response

        agent = SafetyMonitorAgent(vertex_service=mock_vertex_service)
        result = agent.assess_intervention_safety(
            sleeping_infant_state,
            proposed_light_color="#1A237E",
            proposed_light_lux=50,
            proposed_music_energy=0.2
        )

        assert result["is_safe"] == True
        assert result["lighting_safety"] == "safe"
        assert result["music_safety"] == "safe"

    def test_assess_intervention_includes_parameters(
        self,
        mock_vertex_service,
        active_child_state
    ):
        """Test intervention assessment includes lighting and music params."""
        mock_response = {
            "is_safe": True,
            "lighting_safety": "safe",
            "music_safety": "safe",
            "recommendations": []
        }
        mock_vertex_service.generate_structured_content.return_value = mock_response

        agent = SafetyMonitorAgent(vertex_service=mock_vertex_service)
        result = agent.assess_intervention_safety(
            active_child_state,
            proposed_light_color="#FFD54F",
            proposed_light_lux=650,
            proposed_music_energy=0.8
        )

        # Verify the prompt included the parameters
        call_args = mock_vertex_service.generate_structured_content.call_args
        prompt = call_args[0][0]
        assert "650" in prompt  # lux value
        assert "0.8" in prompt  # energy value

    def test_assess_intervention_fallback_on_error(
        self,
        mock_vertex_service,
        sleeping_infant_state
    ):
        """Test intervention assessment falls back on AI error."""
        mock_vertex_service.generate_structured_content.side_effect = Exception("AI Error")

        agent = SafetyMonitorAgent(vertex_service=mock_vertex_service)
        result = agent.assess_intervention_safety(
            sleeping_infant_state,
            proposed_light_color="#1A237E",
            proposed_light_lux=50,
            proposed_music_energy=0.2
        )

        # Should return safe fallback
        assert result["is_safe"] == True
        assert result["lighting_safety"] == "safe"
        assert result["music_safety"] == "safe"
        assert "fallback" in result["recommendations"][0].lower()


# ============================================================================
# All Age Groups Tests
# ============================================================================

class TestAllAgeGroups:
    """Tests validation works for all age groups."""

    @pytest.mark.parametrize("age_group", [
        AgeGroup.INFANT,
        AgeGroup.TODDLER,
        AgeGroup.PRESCHOOL,
        AgeGroup.SCHOOL,
        AgeGroup.TEEN
    ])
    def test_validate_all_age_groups(
        self,
        mock_vertex_service,
        mock_gemini_response,
        age_group
    ):
        """Test validation works for all age groups."""
        mock_vertex_service.generate_structured_content.return_value = mock_gemini_response

        state = PatientState(
            age_group=age_group,
            heart_rate=HeartRateBin.BIN_2,
            movement=MovementBin.M2,
            medical_context=MedicalContext.TYPICAL
        )

        agent = SafetyMonitorAgent(vertex_service=mock_vertex_service)
        result = agent.validate_state(state)

        assert result is not None
        assert "is_valid" in result
        assert "safety_level" in result


# ============================================================================
# All Medical Contexts Tests
# ============================================================================

class TestAllMedicalContexts:
    """Tests validation works for all medical contexts."""

    @pytest.mark.parametrize("medical_context", [
        MedicalContext.TYPICAL,
        MedicalContext.ANXIETY,
        MedicalContext.POST_SURGERY,
        MedicalContext.PAIN,
        MedicalContext.NAUSEA,
        MedicalContext.INSOMNIA,
        MedicalContext.AGITATION
    ])
    def test_validate_all_medical_contexts(
        self,
        mock_vertex_service,
        mock_gemini_response,
        medical_context
    ):
        """Test validation works for all medical contexts."""
        mock_vertex_service.generate_structured_content.return_value = mock_gemini_response

        state = PatientState(
            age_group=AgeGroup.PRESCHOOL,
            heart_rate=HeartRateBin.BIN_2,
            movement=MovementBin.M2,
            medical_context=medical_context
        )

        agent = SafetyMonitorAgent(vertex_service=mock_vertex_service)
        result = agent.validate_state(state)

        assert result is not None
        assert "is_valid" in result


# ============================================================================
# Singleton Tests
# ============================================================================

class TestSingleton:
    """Tests for singleton pattern."""

    def test_get_safety_monitor_returns_singleton(self, mocker):
        """Test get_safety_monitor_agent returns same instance."""
        mock_get_service = mocker.patch(
            'backend.agents.safety_monitor.get_vertex_ai_service'
        )
        mock_get_service.return_value = Mock()

        reset_safety_monitor_agent()

        instance1 = get_safety_monitor_agent()
        instance2 = get_safety_monitor_agent()

        assert instance1 is instance2

    def test_reset_safety_monitor(self, mocker):
        """Test reset_safety_monitor_agent creates new instance."""
        mock_get_service = mocker.patch(
            'backend.agents.safety_monitor.get_vertex_ai_service'
        )
        mock_get_service.return_value = Mock()

        instance1 = get_safety_monitor_agent()
        reset_safety_monitor_agent()
        instance2 = get_safety_monitor_agent()

        assert instance1 is not instance2
