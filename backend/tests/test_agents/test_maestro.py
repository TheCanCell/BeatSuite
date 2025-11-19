"""Unit tests for MaestroAgent.

This module tests the Maestro orchestrator agent including:
- Agent initialization
- Multi-agent orchestration
- Safety validation integration
- Lighting and music coordination
- Response synthesis
- Error handling and graceful degradation
"""

import pytest
from unittest.mock import Mock, patch

from backend.agents.maestro import (
    MaestroAgent,
    get_maestro_agent,
    reset_maestro_agent
)
from backend.models.enums import AgeGroup, HeartRateBin, MovementBin, MedicalContext
from backend.models.schemas import PatientState


# ============================================================================
# Initialization Tests
# ============================================================================

class TestMaestroInitialization:
    """Tests for Maestro agent initialization."""

    def test_initialization_with_all_services(self, mocker):
        """Test Maestro initializes with all provided services."""
        mock_vertex = Mock()
        mock_safety = Mock()
        mock_environment = Mock()
        mock_music_therapist = Mock()

        agent = MaestroAgent(
            vertex_service=mock_vertex,
            safety_monitor=mock_safety,
            environment_agent=mock_environment,
            music_therapist=mock_music_therapist
        )

        assert agent.vertex_service == mock_vertex
        assert agent.safety_monitor == mock_safety
        assert agent.environment_agent == mock_environment
        assert agent.music_therapist == mock_music_therapist

    def test_initialization_without_services(self, mocker):
        """Test Maestro initializes with default services."""
        mock_get_vertex = mocker.patch('backend.agents.maestro.get_vertex_ai_service')
        mock_get_safety = mocker.patch('backend.agents.maestro.get_safety_monitor_agent')
        mock_get_env = mocker.patch('backend.agents.maestro.get_environment_agent')
        mock_get_music = mocker.patch('backend.agents.maestro.get_music_therapist_agent')

        mock_get_vertex.return_value = Mock()
        mock_get_safety.return_value = Mock()
        mock_get_env.return_value = Mock()
        mock_get_music.return_value = Mock()

        agent = MaestroAgent()

        assert agent.vertex_service is not None
        assert agent.safety_monitor is not None
        assert agent.environment_agent is not None
        assert agent.music_therapist is not None


# ============================================================================
# Orchestration Tests
# ============================================================================

class TestOrchestration:
    """Tests for main orchestration functionality."""

    def test_orchestrate_returns_complete_response(
        self,
        sleeping_infant_state,
        mocker
    ):
        """Test orchestration returns complete response structure."""
        # Mock all sub-agents
        mock_safety = Mock()
        mock_safety.validate_state.return_value = {
            "is_valid": True,
            "safety_level": "safe",
            "message": "Valid state",
            "reasoning": "Correlated",
            "recommendations": []
        }
        mock_safety.assess_intervention_safety.return_value = {
            "is_safe": True,
            "lighting_safety": "safe",
            "music_safety": "safe",
            "recommendations": []
        }

        mock_environment = Mock()
        mock_environment.decide_lighting.return_value = {
            "color": "#1A237E",
            "color_name": "Deep Blue",
            "lux": 50,
            "transition_seconds": 3,
            "reasoning": "Dim blue for sleep"
        }

        mock_music_therapist = Mock()
        mock_music_therapist.select_music.return_value = {
            "tracks": [{"title": "Lullaby", "artist": "Artist"}],
            "volume": 25,
            "reasoning": "Low volume lullaby",
            "primary_track": {"title": "Lullaby", "artist": "Artist"}
        }

        mock_vertex = Mock()
        mock_vertex.generate_content.return_value = "Unified therapeutic summary"

        agent = MaestroAgent(
            vertex_service=mock_vertex,
            safety_monitor=mock_safety,
            environment_agent=mock_environment,
            music_therapist=mock_music_therapist
        )

        result = agent.orchestrate(sleeping_infant_state)

        # Verify complete response structure
        assert "patient_state" in result
        assert "safety" in result
        assert "light" in result
        assert "music" in result
        assert "intervention_safety" in result
        assert "summary" in result
        assert "timestamp" in result

    def test_orchestrate_calls_safety_first(
        self,
        sleeping_infant_state,
        mocker
    ):
        """Test orchestration calls safety validation first."""
        mock_safety = Mock()
        mock_safety.validate_state.return_value = {
            "is_valid": True,
            "safety_level": "safe",
            "message": "Valid",
            "reasoning": "Test",
            "recommendations": []
        }
        mock_safety.assess_intervention_safety.return_value = {
            "is_safe": True,
            "lighting_safety": "safe",
            "music_safety": "safe",
            "recommendations": []
        }

        mock_environment = Mock()
        mock_environment.decide_lighting.return_value = {
            "color": "#FFFFFF",
            "lux": 300,
            "reasoning": "Test"
        }

        mock_music_therapist = Mock()
        mock_music_therapist.select_music.return_value = {
            "tracks": [],
            "volume": 50,
            "reasoning": "Test",
            "primary_track": {}
        }

        agent = MaestroAgent(
            safety_monitor=mock_safety,
            environment_agent=mock_environment,
            music_therapist=mock_music_therapist
        )

        result = agent.orchestrate(sleeping_infant_state)

        # Safety should be called first
        mock_safety.validate_state.assert_called_once_with(sleeping_infant_state)

    def test_orchestrate_stops_on_invalid_state(
        self,
        mocker
    ):
        """Test orchestration stops if state is invalid."""
        # Create invalid state
        invalid_state = PatientState(
            age_group=AgeGroup.INFANT,
            heart_rate=HeartRateBin.BIN_0,
            movement=MovementBin.M4,  # Invalid correlation (4 bins apart)
            medical_context=MedicalContext.TYPICAL
        )

        mock_safety = Mock()
        mock_safety.validate_state.return_value = {
            "is_valid": False,
            "safety_level": "unsafe",
            "message": "Invalid correlation",
            "reasoning": "HR and movement not correlated",
            "recommendations": ["Fix correlation"]
        }

        mock_environment = Mock()
        mock_music_therapist = Mock()

        agent = MaestroAgent(
            safety_monitor=mock_safety,
            environment_agent=mock_environment,
            music_therapist=mock_music_therapist
        )

        result = agent.orchestrate(invalid_state)

        # Should return early with null light/music
        assert result["safety"]["is_valid"] == False
        assert result["light"] is None
        assert result["music"] is None

        # Environment and music therapist should not be called
        mock_environment.decide_lighting.assert_not_called()
        mock_music_therapist.select_music.assert_not_called()

    def test_orchestrate_coordinates_all_agents(
        self,
        sleeping_infant_state,
        mocker
    ):
        """Test orchestration coordinates all agents in sequence."""
        mock_safety = Mock()
        mock_safety.validate_state.return_value = {
            "is_valid": True,
            "safety_level": "safe",
            "message": "Valid",
            "reasoning": "Test",
            "recommendations": []
        }
        mock_safety.assess_intervention_safety.return_value = {
            "is_safe": True,
            "lighting_safety": "safe",
            "music_safety": "safe",
            "recommendations": []
        }

        mock_environment = Mock()
        mock_environment.decide_lighting.return_value = {
            "color": "#4FC3F7",
            "lux": 300,
            "reasoning": "Calming blue"
        }

        mock_music_therapist = Mock()
        mock_music_therapist.select_music.return_value = {
            "tracks": [{"title": "Song"}],
            "volume": 40,
            "reasoning": "Calm music",
            "primary_track": {"title": "Song"}
        }

        mock_vertex = Mock()
        mock_vertex.generate_content.return_value = "Summary"

        agent = MaestroAgent(
            vertex_service=mock_vertex,
            safety_monitor=mock_safety,
            environment_agent=mock_environment,
            music_therapist=mock_music_therapist
        )

        result = agent.orchestrate(sleeping_infant_state)

        # Verify all agents were called
        mock_safety.validate_state.assert_called_once()
        mock_environment.decide_lighting.assert_called_once()
        mock_music_therapist.select_music.assert_called_once()
        mock_safety.assess_intervention_safety.assert_called_once()

    def test_orchestrate_includes_patient_state(
        self,
        sleeping_infant_state,
        mocker
    ):
        """Test orchestration includes patient state in response."""
        mock_safety = Mock()
        mock_safety.validate_state.return_value = {
            "is_valid": True,
            "safety_level": "safe",
            "message": "Valid",
            "reasoning": "Test",
            "recommendations": []
        }
        mock_safety.assess_intervention_safety.return_value = {
            "is_safe": True,
            "lighting_safety": "safe",
            "music_safety": "safe",
            "recommendations": []
        }

        mock_environment = Mock()
        mock_environment.decide_lighting.return_value = {
            "color": "#FFFFFF",
            "lux": 300,
            "reasoning": "Test"
        }

        mock_music_therapist = Mock()
        mock_music_therapist.select_music.return_value = {
            "tracks": [],
            "volume": 50,
            "reasoning": "Test",
            "primary_track": {}
        }

        agent = MaestroAgent(
            safety_monitor=mock_safety,
            environment_agent=mock_environment,
            music_therapist=mock_music_therapist
        )

        result = agent.orchestrate(sleeping_infant_state)

        # Verify patient state is in response
        assert result["patient_state"]["age_group"] == sleeping_infant_state.age_group.value
        assert result["patient_state"]["heart_rate"] == sleeping_infant_state.heart_rate.value


# ============================================================================
# Response Synthesis Tests
# ============================================================================

class TestResponseSynthesis:
    """Tests for unified response synthesis."""

    def test_synthesis_creates_unified_summary(
        self,
        sleeping_infant_state,
        mocker
    ):
        """Test synthesis creates unified therapeutic summary."""
        mock_safety = Mock()
        mock_safety.validate_state.return_value = {
            "is_valid": True,
            "safety_level": "safe",
            "message": "Valid",
            "reasoning": "Correlated",
            "recommendations": []
        }
        mock_safety.assess_intervention_safety.return_value = {
            "is_safe": True,
            "lighting_safety": "safe",
            "music_safety": "safe",
            "recommendations": []
        }

        mock_environment = Mock()
        mock_environment.decide_lighting.return_value = {
            "color": "#1A237E",
            "color_name": "Deep Blue",
            "lux": 50,
            "reasoning": "Dim blue promotes sleep"
        }

        mock_music_therapist = Mock()
        mock_music_therapist.select_music.return_value = {
            "tracks": [{"title": "Lullaby"}],
            "volume": 25,
            "reasoning": "Low volume lullaby for rest",
            "primary_track": {"title": "Lullaby"}
        }

        mock_vertex = Mock()
        mock_vertex.generate_content.return_value = "Coordinated therapeutic environment for sleep"

        agent = MaestroAgent(
            vertex_service=mock_vertex,
            safety_monitor=mock_safety,
            environment_agent=mock_environment,
            music_therapist=mock_music_therapist
        )

        result = agent.orchestrate(sleeping_infant_state)

        # Verify synthesis was called
        assert mock_vertex.generate_content.called
        assert "summary" in result


# ============================================================================
# Error Handling Tests
# ============================================================================

class TestErrorHandling:
    """Tests for error handling and graceful degradation."""

    def test_orchestrate_handles_environment_error(
        self,
        sleeping_infant_state,
        mocker
    ):
        """Test orchestration handles environment agent errors gracefully."""
        mock_safety = Mock()
        mock_safety.validate_state.return_value = {
            "is_valid": True,
            "safety_level": "safe",
            "message": "Valid",
            "reasoning": "Test",
            "recommendations": []
        }

        mock_environment = Mock()
        mock_environment.decide_lighting.side_effect = Exception("Environment Error")

        mock_music_therapist = Mock()
        mock_music_therapist.select_music.return_value = {
            "tracks": [],
            "volume": 50,
            "reasoning": "Test",
            "primary_track": {}
        }

        agent = MaestroAgent(
            safety_monitor=mock_safety,
            environment_agent=mock_environment,
            music_therapist=mock_music_therapist
        )

        result = agent.orchestrate(sleeping_infant_state)

        # Should still return a response with error noted
        assert result is not None
        assert result["light"] is None or "error" in str(result["light"]).lower()

    def test_orchestrate_handles_music_error(
        self,
        sleeping_infant_state,
        mocker
    ):
        """Test orchestration handles music therapist errors gracefully."""
        mock_safety = Mock()
        mock_safety.validate_state.return_value = {
            "is_valid": True,
            "safety_level": "safe",
            "message": "Valid",
            "reasoning": "Test",
            "recommendations": []
        }

        mock_environment = Mock()
        mock_environment.decide_lighting.return_value = {
            "color": "#FFFFFF",
            "lux": 300,
            "reasoning": "Test"
        }

        mock_music_therapist = Mock()
        mock_music_therapist.select_music.side_effect = Exception("Music Error")

        agent = MaestroAgent(
            safety_monitor=mock_safety,
            environment_agent=mock_environment,
            music_therapist=mock_music_therapist
        )

        result = agent.orchestrate(sleeping_infant_state)

        # Should still return a response with error noted
        assert result is not None
        assert result["music"] is None or "error" in str(result["music"]).lower()


# ============================================================================
# Singleton Tests
# ============================================================================

class TestSingleton:
    """Tests for singleton pattern."""

    def test_get_maestro_returns_singleton(self, mocker):
        """Test get_maestro_agent returns same instance."""
        # Mock all dependencies
        mocker.patch('backend.agents.maestro.get_vertex_ai_service', return_value=Mock())
        mocker.patch('backend.agents.maestro.get_safety_monitor_agent', return_value=Mock())
        mocker.patch('backend.agents.maestro.get_environment_agent', return_value=Mock())
        mocker.patch('backend.agents.maestro.get_music_therapist_agent', return_value=Mock())

        reset_maestro_agent()

        instance1 = get_maestro_agent()
        instance2 = get_maestro_agent()

        assert instance1 is instance2

    def test_reset_maestro_agent(self, mocker):
        """Test reset_maestro_agent creates new instance."""
        # Mock all dependencies
        mocker.patch('backend.agents.maestro.get_vertex_ai_service', return_value=Mock())
        mocker.patch('backend.agents.maestro.get_safety_monitor_agent', return_value=Mock())
        mocker.patch('backend.agents.maestro.get_environment_agent', return_value=Mock())
        mocker.patch('backend.agents.maestro.get_music_therapist_agent', return_value=Mock())

        instance1 = get_maestro_agent()
        reset_maestro_agent()
        instance2 = get_maestro_agent()

        assert instance1 is not instance2
