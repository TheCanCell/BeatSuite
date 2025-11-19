"""Vertex AI Service for Gemini 2.5 integration.

This module provides a wrapper for interacting with Google's Gemini 2.5 model
through Vertex AI for multi-agent orchestration in the pediatric ambient control system.
"""

import json
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta

import google.generativeai as genai
from google.ai.generativelanguage_v1beta.types import content

from backend.config import Config
from backend.models.schemas import PatientState

logger = logging.getLogger(__name__)


class VertexAIService:
    """Service for interacting with Vertex AI and Gemini 2.5 models.

    This service provides methods for calling Gemini models with structured
    prompts and parsing responses for the multi-agent pediatric ambient
    control system.

    Attributes:
        config: Configuration instance with Vertex AI settings
        model: Configured Gemini model instance
        _response_cache: Cache for agent responses to minimize API calls
    """

    def __init__(self, config: Optional[Config] = None):
        """Initialize Vertex AI service.

        Args:
            config: Optional configuration instance. If not provided,
                   creates new config from environment.
        """
        self.config = config or Config()
        self._response_cache: Dict[str, Dict[str, Any]] = {}
        self._cache_ttl_minutes = 5  # Cache responses for 5 minutes

        # Initialize Gemini API
        try:
            genai.configure(api_key=self.config.VERTEX_AI_API_KEY)

            # Configure model with generation parameters
            self.generation_config = {
                "temperature": self.config.VERTEX_AI_TEMPERATURE,
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 2048,
            }

            # Safety settings for medical application
            self.safety_settings = [
                {
                    "category": "HARM_CATEGORY_HARASSMENT",
                    "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                },
                {
                    "category": "HARM_CATEGORY_HATE_SPEECH",
                    "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                },
                {
                    "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                    "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                },
                {
                    "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                    "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                },
            ]

            self.model = genai.GenerativeModel(
                model_name=self.config.VERTEX_AI_MODEL,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings,
            )

            logger.info(f"Vertex AI service initialized with model: {self.config.VERTEX_AI_MODEL}")

        except Exception as e:
            logger.error(f"Failed to initialize Vertex AI service: {e}")
            raise

    def generate_content(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        cache_key: Optional[str] = None
    ) -> str:
        """Generate content using Gemini model.

        Args:
            prompt: The prompt to send to the model
            system_instruction: Optional system instruction for the model
            cache_key: Optional key for caching the response

        Returns:
            Generated text response from the model

        Raises:
            Exception: If API call fails after retries
        """
        # Check cache first
        if cache_key and cache_key in self._response_cache:
            cached = self._response_cache[cache_key]
            cache_time = cached.get("timestamp", datetime.min)
            if datetime.now() - cache_time < timedelta(minutes=self._cache_ttl_minutes):
                logger.info(f"Returning cached response for key: {cache_key}")
                return cached["response"]

        try:
            # Create model with system instruction if provided
            if system_instruction:
                model = genai.GenerativeModel(
                    model_name=self.config.VERTEX_AI_MODEL,
                    generation_config=self.generation_config,
                    safety_settings=self.safety_settings,
                    system_instruction=system_instruction,
                )
            else:
                model = self.model

            # Generate content
            response = model.generate_content(prompt)

            # Extract text from response
            if response and response.text:
                result = response.text

                # Cache the response
                if cache_key:
                    self._response_cache[cache_key] = {
                        "response": result,
                        "timestamp": datetime.now()
                    }

                return result
            else:
                logger.warning("Empty response from Gemini model")
                return ""

        except Exception as e:
            logger.error(f"Error generating content: {e}")
            raise

    def generate_structured_content(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        response_schema: Optional[Dict[str, Any]] = None,
        cache_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate structured JSON content using Gemini model.

        Args:
            prompt: The prompt to send to the model
            system_instruction: Optional system instruction for the model
            response_schema: Optional JSON schema for structured output
            cache_key: Optional key for caching the response

        Returns:
            Parsed JSON response as dictionary

        Raises:
            ValueError: If response cannot be parsed as JSON
            Exception: If API call fails after retries
        """
        # Add JSON instruction to prompt
        json_prompt = f"{prompt}\n\nRespond with valid JSON only. No markdown formatting."

        # Generate content
        response_text = self.generate_content(
            prompt=json_prompt,
            system_instruction=system_instruction,
            cache_key=cache_key
        )

        # Parse JSON from response
        try:
            # Remove markdown code blocks if present
            response_text = response_text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]

            response_text = response_text.strip()

            result = json.loads(response_text)
            return result

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.error(f"Response text: {response_text}")
            raise ValueError(f"Invalid JSON response from model: {e}")

    def clear_cache(self):
        """Clear the response cache."""
        self._response_cache.clear()
        logger.info("Response cache cleared")

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics.

        Returns:
            Dictionary with cache statistics
        """
        return {
            "cache_size": len(self._response_cache),
            "cache_keys": list(self._response_cache.keys()),
            "cache_ttl_minutes": self._cache_ttl_minutes
        }


# Singleton instance
_vertex_ai_service: Optional[VertexAIService] = None


def get_vertex_ai_service(config: Optional[Config] = None) -> VertexAIService:
    """Get or create singleton VertexAIService instance.

    Args:
        config: Optional configuration instance

    Returns:
        VertexAIService singleton instance
    """
    global _vertex_ai_service
    if _vertex_ai_service is None:
        _vertex_ai_service = VertexAIService(config)
    return _vertex_ai_service


def reset_vertex_ai_service():
    """Reset the singleton instance (useful for testing)."""
    global _vertex_ai_service
    _vertex_ai_service = None
