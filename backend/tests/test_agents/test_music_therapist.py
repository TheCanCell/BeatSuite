"""Unit tests for MusicTherapistAgent.

This module tests the Music Therapist agent including:
- Agent initialization
- Music selection based on patient state
- Volume recommendations
- Track prioritization
- Age-appropriate music selection
- Medical context handling
- Fallback mechanisms
"""

import pytest
from unittest.mock import Mock

from backend.agents.music_therapist import (
    MusicTherapistAgent,
    get_music_therapist_agent,
    reset_music_therapist_agent
)
from backend.models.enums import AgeGroup, MedicalContext
from backend.models.schemas import PatientState


# ============================================================================
# Initialization Tests
# ============================================================================

class TestMusicTherapistInitialization:
    """Tests for Music Therapist agent initialization."""

    def test_initialization_with_services(
        self,
        mock_vertex_service,
        mock_music_service
    ):
        """Test agent initializes with provided services."""
        agent = MusicTherapistAgent(
            vertex_service=mock_vertex_service,
            music_service=mock_music_service
        )

        assert agent.vertex_service == mock_vertex_service
        assert agent.music_service == mock_music_service

    def test_initialization_without_services(self, mocker):
        """Test agent initializes with default services."""
        mock_get_vertex = mocker.patch(
            'backend.agents.music_therapist.get_vertex_ai_service'
        )
        mock_get_music = mocker.patch(
            'backend.agents.music_therapist.get_music_service'
        )
        mock_get_vertex.return_value = Mock()
        mock_get_music.return_value = Mock()

        agent = MusicTherapistAgent()

        assert agent.vertex_service is not None
        assert agent.music_service is not None
        mock_get_vertex.assert_called_once()
        mock_get_music.assert_called_once()


# ============================================================================
# Music Selection Tests
# ============================================================================

class TestMusicSelection:
    """Tests for music selection functionality."""

    def test_select_music_returns_valid_response(
        self,
        mock_vertex_service,
        mock_music_service,
        mock_music_response,
        sleeping_infant_state
    ):
        """Test music selection returns valid response structure."""
        mock_vertex_service.generate_structured_content.return_value = mock_music_response

        agent = MusicTherapistAgent(
            vertex_service=mock_vertex_service,
            music_service=mock_music_service
        )
        result = agent.select_music(sleeping_infant_state, count=3)

        assert "tracks" in result
        assert "volume" in result
        assert "reasoning" in result
        assert "primary_track" in result
        assert len(result["tracks"]) > 0
        assert 0 <= result["volume"] <= 100

    def test_select_music_calls_music_service(
        self,
        mock_vertex_service,
        mock_music_service,
        mock_music_response,
        sleeping_infant_state
    ):
        """Test music selection calls MusicService."""
        mock_vertex_service.generate_structured_content.return_value = mock_music_response

        agent = MusicTherapistAgent(
            vertex_service=mock_vertex_service,
            music_service=mock_music_service
        )
        result = agent.select_music(sleeping_infant_state, count=3)

        # Verify MusicService was called
        mock_music_service.recommend_music.assert_called_once_with(
            sleeping_infant_state,
            count=3
        )

    def test_select_music_for_sleeping_uses_low_volume(
        self,
        mock_vertex_service,
        mock_music_service,
        sleeping_infant_state
    ):
        """Test music for sleeping uses low volume."""
        response = {
            "volume": 25,
            "reasoning": "Low volume for sleep",
            "primary_track_index": 0
        }
        mock_vertex_service.generate_structured_content.return_value = response

        agent = MusicTherapistAgent(
            vertex_service=mock_vertex_service,
            music_service=mock_music_service
        )
        result = agent.select_music(sleeping_infant_state)

        assert result["volume"] <= 35  # Low volume for sleeping

    def test_select_music_for_active_uses_higher_volume(
        self,
        mock_vertex_service,
        mock_music_service,
        active_child_state
    ):
        """Test music for active state uses higher volume."""
        response = {
            "volume": 65,
            "reasoning": "Moderate-high volume for activity",
            "primary_track_index": 0
        }
        mock_vertex_service.generate_structured_content.return_value = response

        agent = MusicTherapistAgent(
            vertex_service=mock_vertex_service,
            music_service=mock_music_service
        )
        result = agent.select_music(active_child_state)

        assert result["volume"] >= 50  # Higher volume for active

    def test_select_music_constrains_volume(
        self,
        mock_vertex_service,
        mock_music_service,
        sleeping_infant_state
    ):
        """Test volume is constrained to 0-100 range."""
        # Mock returns value outside range
        response = {
            "volume": 150,  # Too high
            "reasoning": "Test",
            "primary_track_index": 0
        }
        mock_vertex_service.generate_structured_content.return_value = response

        agent = MusicTherapistAgent(
            vertex_service=mock_vertex_service,
            music_service=mock_music_service
        )
        result = agent.select_music(sleeping_infant_state)

        assert 0 <= result["volume"] <= 100

    def test_select_music_identifies_primary_track(
        self,
        mock_vertex_service,
        mock_music_service,
        sleeping_infant_state
    ):
        """Test primary track is correctly identified."""
        response = {
            "volume": 30,
            "reasoning": "Calming lullaby",
            "primary_track_index": 1  # Second track
        }
        mock_vertex_service.generate_structured_content.return_value = response

        agent = MusicTherapistAgent(
            vertex_service=mock_vertex_service,
            music_service=mock_music_service
        )
        result = agent.select_music(sleeping_infant_state, count=2)

        # Verify primary track is the second track
        assert result["primary_track"] == result["tracks"][1]

    def test_select_music_uses_cache(
        self,
        mock_vertex_service,
        mock_music_service,
        mock_music_response,
        sleeping_infant_state
    ):
        """Test music selection uses cache keys."""
        mock_vertex_service.generate_structured_content.return_value = mock_music_response

        agent = MusicTherapistAgent(
            vertex_service=mock_vertex_service,
            music_service=mock_music_service
        )
        result = agent.select_music(sleeping_infant_state)

        # Verify cache key was used
        call_args = mock_vertex_service.generate_structured_content.call_args
        assert call_args[1]["cache_key"] is not None
        assert "music_" in call_args[1]["cache_key"]

    def test_select_music_fallback_on_error(
        self,
        mock_vertex_service,
        mock_music_service,
        sleeping_infant_state
    ):
        """Test music selection falls back on AI error."""
        mock_vertex_service.generate_structured_content.side_effect = Exception("AI Error")

        agent = MusicTherapistAgent(
            vertex_service=mock_vertex_service,
            music_service=mock_music_service
        )
        result = agent.select_music(sleeping_infant_state)

        # Should return fallback music
        assert "tracks" in result
        assert "volume" in result
        assert result["volume"] <= 35  # Low for sleeping
        assert "fallback" in result["reasoning"].lower()


# ============================================================================
# Medical Context Tests
# ============================================================================

class TestMedicalContexts:
    """Tests for medical context-specific music."""

    def test_music_for_anxiety(
        self,
        mock_vertex_service,
        mock_music_service,
        anxious_teen_state
    ):
        """Test music for anxiety uses calming selections."""
        response = {
            "volume": 35,
            "reasoning": "Low-tempo calming music for anxiety",
            "primary_track_index": 0
        }
        mock_vertex_service.generate_structured_content.return_value = response

        agent = MusicTherapistAgent(
            vertex_service=mock_vertex_service,
            music_service=mock_music_service
        )
        result = agent.select_music(anxious_teen_state)

        # Verify anxiety context was included in prompt
        call_args = mock_vertex_service.generate_structured_content.call_args
        prompt = call_args[0][0]
        assert "anxiety" in prompt.lower()

    def test_music_for_post_surgery(
        self,
        mock_vertex_service,
        mock_music_service,
        post_surgery_state
    ):
        """Test music for post-surgery is soothing."""
        response = {
            "volume": 30,
            "reasoning": "Gentle soothing music for recovery",
            "primary_track_index": 0
        }
        mock_vertex_service.generate_structured_content.return_value = response

        agent = MusicTherapistAgent(
            vertex_service=mock_vertex_service,
            music_service=mock_music_service
        )
        result = agent.select_music(post_surgery_state)

        assert result["volume"] <= 40  # Gentle volume


# ============================================================================
# Age Group Tests
# ============================================================================

class TestAgeGroups:
    """Tests for age-specific music selection."""

    @pytest.mark.parametrize("age_group", [
        AgeGroup.INFANT,
        AgeGroup.TODDLER,
        AgeGroup.PRESCHOOL,
        AgeGroup.SCHOOL,
        AgeGroup.TEEN
    ])
    def test_music_for_all_age_groups(
        self,
        mock_vertex_service,
        mock_music_service,
        mock_music_response,
        age_group
    ):
        """Test music selection works for all age groups."""
        from backend.models.enums import HeartRateBin, MovementBin

        mock_vertex_service.generate_structured_content.return_value = mock_music_response

        state = PatientState(
            age_group=age_group,
            heart_rate=HeartRateBin.BIN_2,
            movement=MovementBin.M2,
            medical_context=MedicalContext.TYPICAL
        )

        agent = MusicTherapistAgent(
            vertex_service=mock_vertex_service,
            music_service=mock_music_service
        )
        result = agent.select_music(state)

        # Verify age group was considered
        call_args = mock_vertex_service.generate_structured_content.call_args
        prompt = call_args[0][0]
        assert age_group.value in prompt


# ============================================================================
# Track Count Tests
# ============================================================================

class TestTrackCount:
    """Tests for different track count requests."""

    @pytest.mark.parametrize("count", [1, 3, 5])
    def test_select_music_with_different_counts(
        self,
        mock_vertex_service,
        mock_music_service,
        mock_music_response,
        sleeping_infant_state,
        count
    ):
        """Test music selection respects requested track count."""
        # Adjust mock to return correct number of tracks
        tracks = mock_music_service.recommend_music.return_value
        mock_music_service.recommend_music.return_value = tracks[:count]
        mock_vertex_service.generate_structured_content.return_value = mock_music_response

        agent = MusicTherapistAgent(
            vertex_service=mock_vertex_service,
            music_service=mock_music_service
        )
        result = agent.select_music(sleeping_infant_state, count=count)

        # Verify MusicService was called with correct count
        mock_music_service.recommend_music.assert_called_with(
            sleeping_infant_state,
            count=count
        )


# ============================================================================
# Singleton Tests
# ============================================================================

class TestSingleton:
    """Tests for singleton pattern."""

    def test_get_music_therapist_returns_singleton(self, mocker):
        """Test get_music_therapist_agent returns same instance."""
        mock_get_vertex = mocker.patch(
            'backend.agents.music_therapist.get_vertex_ai_service'
        )
        mock_get_music = mocker.patch(
            'backend.agents.music_therapist.get_music_service'
        )
        mock_get_vertex.return_value = Mock()
        mock_get_music.return_value = Mock()

        reset_music_therapist_agent()

        instance1 = get_music_therapist_agent()
        instance2 = get_music_therapist_agent()

        assert instance1 is instance2

    def test_reset_music_therapist_agent(self, mocker):
        """Test reset_music_therapist_agent creates new instance."""
        mock_get_vertex = mocker.patch(
            'backend.agents.music_therapist.get_vertex_ai_service'
        )
        mock_get_music = mocker.patch(
            'backend.agents.music_therapist.get_music_service'
        )
        mock_get_vertex.return_value = Mock()
        mock_get_music.return_value = Mock()

        instance1 = get_music_therapist_agent()
        reset_music_therapist_agent()
        instance2 = get_music_therapist_agent()

        assert instance1 is not instance2
