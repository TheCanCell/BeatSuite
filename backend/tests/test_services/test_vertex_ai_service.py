"""Unit tests for VertexAIService.

This module tests the Vertex AI service integration including:
- Service initialization
- Content generation
- Structured content generation
- Response caching
- Error handling
"""

import pytest
import json
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock

from backend.services.vertex_ai_service import (
    VertexAIService,
    get_vertex_ai_service,
    reset_vertex_ai_service
)
from backend.config import Config


# ============================================================================
# Initialization Tests
# ============================================================================

class TestVertexAIServiceInitialization:
    """Tests for VertexAIService initialization."""

    def test_initialization_with_config(self, test_config, mocker):
        """Test service initializes correctly with provided config."""
        # Mock genai module
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_genai.GenerativeModel.return_value = Mock()

        service = VertexAIService(config=test_config)

        assert service.config == test_config
        assert service._cache_ttl_minutes == 5
        assert len(service._response_cache) == 0
        mock_genai.configure.assert_called_once()

    def test_initialization_without_config(self, mocker):
        """Test service initializes with default config when none provided."""
        # Mock Config and genai
        mock_config = Mock()
        mock_config.VERTEX_AI_API_KEY = "test_key"
        mock_config.VERTEX_AI_MODEL = "gemini-2.5-pro"
        mock_config.VERTEX_AI_TEMPERATURE = 0.7

        mocker.patch('backend.services.vertex_ai_service.Config', return_value=mock_config)
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_genai.GenerativeModel.return_value = Mock()

        service = VertexAIService()

        assert service.config == mock_config
        mock_genai.configure.assert_called_once()

    def test_initialization_sets_generation_config(self, test_config, mocker):
        """Test generation config is properly set."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_genai.GenerativeModel.return_value = Mock()

        service = VertexAIService(config=test_config)

        assert service.generation_config["temperature"] == test_config.VERTEX_AI_TEMPERATURE
        assert service.generation_config["top_p"] == 0.95
        assert service.generation_config["top_k"] == 40
        assert service.generation_config["max_output_tokens"] == 2048

    def test_initialization_sets_safety_settings(self, test_config, mocker):
        """Test safety settings are properly configured."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_genai.GenerativeModel.return_value = Mock()

        service = VertexAIService(config=test_config)

        assert len(service.safety_settings) == 4
        # All safety categories should be set to BLOCK_MEDIUM_AND_ABOVE
        for setting in service.safety_settings:
            assert setting["threshold"] == "BLOCK_MEDIUM_AND_ABOVE"

    def test_initialization_failure_raises_exception(self, test_config, mocker):
        """Test initialization raises exception on failure."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_genai.configure.side_effect = Exception("API Error")

        with pytest.raises(Exception, match="API Error"):
            VertexAIService(config=test_config)


# ============================================================================
# Content Generation Tests
# ============================================================================

class TestContentGeneration:
    """Tests for basic content generation."""

    def test_generate_content_success(self, test_config, mocker):
        """Test successful content generation."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = "Generated content"
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model

        service = VertexAIService(config=test_config)
        result = service.generate_content("Test prompt")

        assert result == "Generated content"
        mock_model.generate_content.assert_called_once_with("Test prompt")

    def test_generate_content_with_system_instruction(self, test_config, mocker):
        """Test content generation with system instruction."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = "Generated content with instruction"
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model

        service = VertexAIService(config=test_config)
        result = service.generate_content(
            "Test prompt",
            system_instruction="You are a medical assistant"
        )

        assert result == "Generated content with instruction"
        # Verify a new model was created with system instruction
        assert mock_genai.GenerativeModel.call_count >= 2

    def test_generate_content_empty_response(self, test_config, mocker):
        """Test handling of empty response."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = None
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model

        service = VertexAIService(config=test_config)
        result = service.generate_content("Test prompt")

        assert result == ""

    def test_generate_content_api_error(self, test_config, mocker):
        """Test error handling for API failures."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_model = Mock()
        mock_model.generate_content.side_effect = Exception("API Error")
        mock_genai.GenerativeModel.return_value = mock_model

        service = VertexAIService(config=test_config)

        with pytest.raises(Exception, match="API Error"):
            service.generate_content("Test prompt")


# ============================================================================
# Structured Content Generation Tests
# ============================================================================

class TestStructuredContentGeneration:
    """Tests for structured JSON content generation."""

    def test_generate_structured_content_success(self, test_config, mocker):
        """Test successful structured content generation."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_model = Mock()

        # Mock JSON response
        response_data = {"is_valid": True, "message": "Test"}
        mock_response = Mock()
        mock_response.text = json.dumps(response_data)
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model

        service = VertexAIService(config=test_config)
        result = service.generate_structured_content("Test prompt")

        assert result == response_data
        assert result["is_valid"] == True
        assert result["message"] == "Test"

    def test_generate_structured_content_removes_markdown(self, test_config, mocker):
        """Test markdown code blocks are removed from JSON response."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_model = Mock()

        # Mock JSON response with markdown
        response_data = {"is_valid": True}
        mock_response = Mock()
        mock_response.text = f"```json\n{json.dumps(response_data)}\n```"
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model

        service = VertexAIService(config=test_config)
        result = service.generate_structured_content("Test prompt")

        assert result == response_data

    def test_generate_structured_content_invalid_json(self, test_config, mocker):
        """Test error handling for invalid JSON response."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = "Invalid JSON {"
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model

        service = VertexAIService(config=test_config)

        with pytest.raises(ValueError, match="Invalid JSON response"):
            service.generate_structured_content("Test prompt")


# ============================================================================
# Caching Tests
# ============================================================================

class TestCaching:
    """Tests for response caching functionality."""

    def test_cache_stores_response(self, test_config, mocker):
        """Test responses are cached correctly."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = "Cached content"
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model

        service = VertexAIService(config=test_config)
        result = service.generate_content("Test prompt", cache_key="test_key")

        assert result == "Cached content"
        assert "test_key" in service._response_cache
        assert service._response_cache["test_key"]["response"] == "Cached content"

    def test_cache_returns_cached_response(self, test_config, mocker):
        """Test cached responses are returned without API call."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = "First call"
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model

        service = VertexAIService(config=test_config)

        # First call - should hit API
        result1 = service.generate_content("Test prompt", cache_key="test_key")
        call_count_1 = mock_model.generate_content.call_count

        # Second call - should use cache
        result2 = service.generate_content("Test prompt", cache_key="test_key")
        call_count_2 = mock_model.generate_content.call_count

        assert result1 == result2
        assert call_count_2 == call_count_1  # No additional API calls

    def test_cache_expires_after_ttl(self, test_config, mocker):
        """Test cache expires after TTL."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = "Content"
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model

        service = VertexAIService(config=test_config)

        # First call - should cache
        result1 = service.generate_content("Test prompt", cache_key="test_key")

        # Manually expire the cache by modifying timestamp
        service._response_cache["test_key"]["timestamp"] = datetime.now() - timedelta(minutes=10)

        # Second call - should hit API again due to expiration
        call_count_before = mock_model.generate_content.call_count
        result2 = service.generate_content("Test prompt", cache_key="test_key")
        call_count_after = mock_model.generate_content.call_count

        assert call_count_after > call_count_before

    def test_clear_cache(self, test_config, mocker):
        """Test cache can be cleared."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = "Cached content"
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model

        service = VertexAIService(config=test_config)

        # Cache a response
        service.generate_content("Test prompt", cache_key="test_key")
        assert len(service._response_cache) > 0

        # Clear cache
        service.clear_cache()
        assert len(service._response_cache) == 0

    def test_get_cache_stats(self, test_config, mocker):
        """Test cache statistics are returned correctly."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = "Content"
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model

        service = VertexAIService(config=test_config)

        # Cache some responses
        service.generate_content("Prompt 1", cache_key="key1")
        service.generate_content("Prompt 2", cache_key="key2")

        stats = service.get_cache_stats()

        assert stats["cache_size"] == 2
        assert "key1" in stats["cache_keys"]
        assert "key2" in stats["cache_keys"]
        assert stats["cache_ttl_minutes"] == 5


# ============================================================================
# Singleton Tests
# ============================================================================

class TestSingleton:
    """Tests for singleton pattern."""

    def test_get_vertex_ai_service_returns_singleton(self, test_config, mocker):
        """Test get_vertex_ai_service returns same instance."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_genai.GenerativeModel.return_value = Mock()

        # Reset singleton first
        reset_vertex_ai_service()

        instance1 = get_vertex_ai_service(test_config)
        instance2 = get_vertex_ai_service(test_config)

        assert instance1 is instance2

    def test_reset_vertex_ai_service(self, test_config, mocker):
        """Test reset_vertex_ai_service creates new instance."""
        mock_genai = mocker.patch('backend.services.vertex_ai_service.genai')
        mock_genai.GenerativeModel.return_value = Mock()

        instance1 = get_vertex_ai_service(test_config)
        reset_vertex_ai_service()
        instance2 = get_vertex_ai_service(test_config)

        assert instance1 is not instance2
