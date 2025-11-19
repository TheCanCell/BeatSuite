"""Configuration management for Pediatric Ambient Control System.

This module provides type-safe configuration management using Pydantic Settings.
All sensitive data must be provided via environment variables.

Environment variables are loaded from:
1. .env file (if present)
2. System environment variables (take precedence)
"""

import logging
from typing import Optional
from pathlib import Path

from pydantic import Field, field_validator, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Config(BaseSettings):
    """Application configuration with validation.

    All configuration values are loaded from environment variables.
    Required values will cause startup to fail if not provided.

    Attributes:
        # GCP Configuration
        GCP_PROJECT_ID: Google Cloud Project ID
        GCP_REGION: GCP region for Vertex AI (default: us-central1)
        GCP_SERVICE_ACCOUNT_KEY: Path to service account JSON key file

        # Vertex AI Configuration
        VERTEX_AI_MODEL: Gemini model name (default: gemini-2.5-pro)
        VERTEX_AI_TIMEOUT: Timeout for agent calls in seconds
        VERTEX_AI_MAX_RETRIES: Max retry attempts for failed calls

        # API Configuration
        SPOTIFY_CLIENT_ID: Spotify API client ID (optional)
        SPOTIFY_CLIENT_SECRET: Spotify API client secret (optional)
        YOUTUBE_API_KEY: YouTube Data API v3 key (optional)

        # Application Configuration
        ENVIRONMENT: Deployment environment (dev/staging/prod)
        DEBUG: Enable debug mode
        LOG_LEVEL: Logging level
        CORS_ORIGINS: Allowed CORS origins (comma-separated)

        # Server Configuration
        HOST: Server host address
        PORT: Server port number
        WORKERS: Number of worker processes
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    # ============================================================================
    # GCP Configuration (REQUIRED)
    # ============================================================================

    GCP_PROJECT_ID: str = Field(
        ...,
        description="Google Cloud Project ID where Vertex AI is enabled"
    )

    GCP_REGION: str = Field(
        default="us-central1",
        description="GCP region for Vertex AI services"
    )

    GCP_SERVICE_ACCOUNT_KEY: Optional[str] = Field(
        default=None,
        description="Path to GCP service account JSON key file (optional if using default credentials)"
    )

    # ============================================================================
    # Vertex AI Configuration
    # ============================================================================

    VERTEX_AI_MODEL: str = Field(
        default="gemini-2.5-pro",
        description="Gemini model to use for agents"
    )

    VERTEX_AI_TIMEOUT: int = Field(
        default=10,
        ge=5,
        le=60,
        description="Timeout for agent API calls in seconds"
    )

    VERTEX_AI_MAX_RETRIES: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Maximum retry attempts for failed agent calls"
    )

    VERTEX_AI_TEMPERATURE: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0,
        description="Temperature for agent responses (0.0 = deterministic, 2.0 = very random)"
    )

    VERTEX_AI_API_KEY: Optional[str] = Field(
        default=None,
        description="Gemini API key for direct API access (optional, uses default credentials if not provided)"
    )

    # ============================================================================
    # External API Configuration (OPTIONAL)
    # ============================================================================

    SPOTIFY_CLIENT_ID: Optional[str] = Field(
        default=None,
        description="Spotify Web API client ID (optional)"
    )

    SPOTIFY_CLIENT_SECRET: Optional[str] = Field(
        default=None,
        description="Spotify Web API client secret (optional)"
    )

    YOUTUBE_API_KEY: Optional[str] = Field(
        default=None,
        description="YouTube Data API v3 key (optional)"
    )

    # ============================================================================
    # Application Configuration
    # ============================================================================

    ENVIRONMENT: str = Field(
        default="dev",
        description="Deployment environment: dev, staging, or prod"
    )

    DEBUG: bool = Field(
        default=True,
        description="Enable debug mode (should be False in production)"
    )

    LOG_LEVEL: str = Field(
        default="INFO",
        description="Logging level: DEBUG, INFO, WARNING, ERROR, CRITICAL"
    )

    CORS_ORIGINS: str = Field(
        default="http://localhost:3000,http://localhost:5173",
        description="Comma-separated list of allowed CORS origins"
    )

    # ============================================================================
    # Server Configuration
    # ============================================================================

    HOST: str = Field(
        default="0.0.0.0",
        description="Server host address"
    )

    PORT: int = Field(
        default=8000,
        ge=1024,
        le=65535,
        description="Server port number"
    )

    WORKERS: int = Field(
        default=1,
        ge=1,
        le=8,
        description="Number of worker processes (Cloud Run uses 1)"
    )

    # ============================================================================
    # Validators
    # ============================================================================

    @field_validator("ENVIRONMENT")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        """Validate environment is one of the allowed values."""
        allowed = {"dev", "staging", "prod"}
        if v not in allowed:
            raise ValueError(f"ENVIRONMENT must be one of {allowed}, got '{v}'")
        return v

    @field_validator("LOG_LEVEL")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level is valid."""
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        v_upper = v.upper()
        if v_upper not in allowed:
            raise ValueError(f"LOG_LEVEL must be one of {allowed}, got '{v}'")
        return v_upper

    @field_validator("GCP_SERVICE_ACCOUNT_KEY")
    @classmethod
    def validate_service_account_key(cls, v: Optional[str]) -> Optional[str]:
        """Validate service account key file exists if provided."""
        if v is not None and v.strip():
            key_path = Path(v)
            if not key_path.exists():
                logger.warning(
                    f"GCP_SERVICE_ACCOUNT_KEY path does not exist: {v}. "
                    "Will attempt to use default credentials."
                )
        return v

    # ============================================================================
    # Computed Properties
    # ============================================================================

    @property
    def cors_origins_list(self) -> list[str]:
        """Return CORS origins as a list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.ENVIRONMENT == "prod"

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.ENVIRONMENT == "dev"

    @property
    def has_spotify_credentials(self) -> bool:
        """Check if Spotify API credentials are configured."""
        return bool(self.SPOTIFY_CLIENT_ID and self.SPOTIFY_CLIENT_SECRET)

    @property
    def has_youtube_credentials(self) -> bool:
        """Check if YouTube API credentials are configured."""
        return bool(self.YOUTUBE_API_KEY)

    # ============================================================================
    # Configuration Loading
    # ============================================================================

    def model_post_init(self, __context) -> None:
        """Post-initialization hook to log configuration status."""
        logger.info(f"Configuration loaded successfully")
        logger.info(f"  Environment: {self.ENVIRONMENT}")
        logger.info(f"  GCP Project: {self.GCP_PROJECT_ID}")
        logger.info(f"  GCP Region: {self.GCP_REGION}")
        logger.info(f"  Vertex AI Model: {self.VERTEX_AI_MODEL}")
        logger.info(f"  Debug Mode: {self.DEBUG}")
        logger.info(f"  Log Level: {self.LOG_LEVEL}")

        # Log optional API status
        if self.has_spotify_credentials:
            logger.info("  Spotify API: ✓ Configured")
        else:
            logger.warning("  Spotify API: ✗ Not configured (will use music database only)")

        if self.has_youtube_credentials:
            logger.info("  YouTube API: ✓ Configured")
        else:
            logger.warning("  YouTube API: ✗ Not configured (playback may be limited)")

        # Warn about production settings
        if self.is_production and self.DEBUG:
            logger.warning("⚠️  DEBUG=True in production environment! Set DEBUG=False for production.")


# ============================================================================
# Configuration Singleton
# ============================================================================

_config_instance: Optional[Config] = None


def get_config() -> Config:
    """Get or create configuration singleton.

    Returns:
        Config: The application configuration instance

    Raises:
        ValidationError: If required environment variables are missing
        RuntimeError: If configuration initialization fails
    """
    global _config_instance

    if _config_instance is None:
        try:
            _config_instance = Config()
            logger.info("✓ Configuration initialized successfully")
        except ValidationError as e:
            logger.error("✗ Configuration validation failed!")
            logger.error("Missing or invalid environment variables:")
            for error in e.errors():
                field = " -> ".join(str(loc) for loc in error["loc"])
                msg = error["msg"]
                logger.error(f"  • {field}: {msg}")
            logger.error("")
            logger.error("Please check your .env file or environment variables.")
            logger.error("See .env.example for required variables.")
            raise RuntimeError("Configuration validation failed") from e
        except Exception as e:
            logger.error(f"✗ Unexpected error loading configuration: {e}")
            raise RuntimeError("Failed to load configuration") from e

    return _config_instance


def reload_config() -> Config:
    """Reload configuration from environment variables.

    Useful for testing or when environment variables change.

    Returns:
        Config: A fresh configuration instance
    """
    global _config_instance
    _config_instance = None
    return get_config()


# ============================================================================
# Validation Script
# ============================================================================

if __name__ == "__main__":
    """Run configuration validation script."""
    print("=" * 70)
    print("Pediatric Ambient Control System - Configuration Validation")
    print("=" * 70)
    print()

    try:
        config = get_config()
        print("✓ Configuration is valid!")
        print()
        print("Configuration Summary:")
        print(f"  Environment: {config.ENVIRONMENT}")
        print(f"  GCP Project: {config.GCP_PROJECT_ID}")
        print(f"  GCP Region: {config.GCP_REGION}")
        print(f"  Model: {config.VERTEX_AI_MODEL}")
        print(f"  Server: {config.HOST}:{config.PORT}")
        print(f"  CORS Origins: {len(config.cors_origins_list)} configured")
        print()
        print(f"  Spotify API: {'✓ Enabled' if config.has_spotify_credentials else '✗ Disabled'}")
        print(f"  YouTube API: {'✓ Enabled' if config.has_youtube_credentials else '✗ Disabled'}")
        print()
        print("✓ All checks passed! You're ready to start the application.")

    except RuntimeError:
        print()
        print("✗ Configuration validation failed!")
        print()
        print("Quick Fix Steps:")
        print("  1. Copy .env.example to .env")
        print("  2. Fill in required values (at minimum: GCP_PROJECT_ID)")
        print("  3. Run this script again to verify")
        print()
        exit(1)
