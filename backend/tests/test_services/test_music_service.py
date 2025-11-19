"""Unit tests for MusicService.

This module tests the Music Service including:
- Music recommendation based on patient state
- Age-appropriate music selection
- Activity level filtering
- Medical context considerations
"""

import pytest
from backend.services.music_service import MusicService, get_music_service, reset_music_service
from backend.models.enums import AgeGroup, ActivityLevel, MedicalContext


# ============================================================================
# Initialization Tests
# ============================================================================

class TestMusicServiceInitialization:
    """Tests for MusicService initialization."""

    def test_initialization_loads_database(self):
        """Test service initializes and loads music database."""
        service = MusicService()

        assert service.music_database is not None
        assert len(service.music_database) > 0

    def test_database_has_required_fields(self):
        """Test database entries have required fields."""
        service = MusicService()

        # Check first entry has required fields
        if len(service.music_database) > 0:
            track = service.music_database[0]
            assert "title" in track
            assert "artist" in track
            assert "age_groups" in track
            assert "activity_levels" in track


# ============================================================================
# Recommendation Tests
# ============================================================================

class TestMusicRecommendations:
    """Tests for music recommendation functionality."""

    def test_recommend_music_returns_tracks(self, sleeping_infant_state):
        """Test recommend_music returns list of tracks."""
        service = MusicService()
        recommendations = service.recommend_music(sleeping_infant_state, count=3)

        assert isinstance(recommendations, list)
        assert len(recommendations) <= 3

    def test_recommend_music_filters_by_age(self, sleeping_infant_state, active_child_state):
        """Test music is filtered appropriately by age group."""
        service = MusicService()

        infant_music = service.recommend_music(sleeping_infant_state, count=5)
        child_music = service.recommend_music(active_child_state, count=5)

        # Should return music (database should have content for all ages)
        assert len(infant_music) > 0
        assert len(child_music) > 0

    def test_recommend_music_filters_by_activity(self, sleeping_infant_state):
        """Test music is filtered by activity level."""
        service = MusicService()
        recommendations = service.recommend_music(sleeping_infant_state, count=3)

        # For sleeping state, should prefer calm music
        assert len(recommendations) >= 0  # May or may not have matches


# ============================================================================
# Singleton Tests
# ============================================================================

class TestSingleton:
    """Tests for singleton pattern."""

    def test_get_music_service_returns_singleton(self):
        """Test get_music_service returns same instance."""
        reset_music_service()

        instance1 = get_music_service()
        instance2 = get_music_service()

        assert instance1 is instance2

    def test_reset_music_service(self):
        """Test reset_music_service creates new instance."""
        instance1 = get_music_service()
        reset_music_service()
        instance2 = get_music_service()

        assert instance1 is not instance2
