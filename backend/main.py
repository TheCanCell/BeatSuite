"""FastAPI application for Pediatric Ambient Control System.

This is the main entry point for the backend API server.

Features:
- RESTful API endpoints
- CORS middleware for frontend integration
- Structured logging
- Health check and monitoring
- Error handling

Usage:
    Development:
        uvicorn main:app --reload --host 0.0.0.0 --port 8000

    Production:
        gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
"""

import logging
import sys
import time
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError

from backend.config import get_config
from backend.api import routes
from backend.services.logging_service import log_request, log_response, log_error

# ============================================================================
# Logging Configuration
# ============================================================================

# Configure root logger
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


# ============================================================================
# Application Lifecycle
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager.

    Handles startup and shutdown events.

    Args:
        app: FastAPI application instance
    """
    # Startup
    logger.info("=" * 70)
    logger.info("Pediatric Ambient Control System - Backend Starting")
    logger.info("=" * 70)

    try:
        config = get_config()
        logger.info(f"Environment: {config.ENVIRONMENT}")
        logger.info(f"Debug Mode: {config.DEBUG}")
        logger.info(f"GCP Project: {config.GCP_PROJECT_ID}")
        logger.info(f"GCP Region: {config.GCP_REGION}")
        logger.info(f"Vertex AI Model: {config.VERTEX_AI_MODEL}")

        # Log service status
        logger.info(f"Spotify API: {'✓ Configured' if config.has_spotify_credentials else '✗ Not configured'}")
        logger.info(f"YouTube API: {'✓ Configured' if config.has_youtube_credentials else '✗ Not configured'}")

        logger.info("✓ Application startup complete")
        logger.info("=" * 70)

    except Exception as e:
        logger.error(f"✗ Startup failed: {e}")
        raise

    yield

    # Shutdown
    logger.info("Application shutting down...")
    logger.info("✓ Shutdown complete")


# ============================================================================
# FastAPI Application
# ============================================================================

# Load configuration
config = get_config()

# Create FastAPI app
app = FastAPI(
    title="Pediatric Ambient Control System API",
    description=(
        "AI-driven multi-agent system for intelligent control of lighting and music "
        "in pediatric patient rooms using Google Vertex AI and Gemini 2.5."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)


# ============================================================================
# CORS Middleware
# ============================================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

logger.info(f"CORS configured for origins: {config.cors_origins_list}")


# ============================================================================
# Request Logging Middleware
# ============================================================================

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Middleware to log all HTTP requests and responses.

    Args:
        request: Incoming HTTP request
        call_next: Next middleware/route handler

    Returns:
        HTTP response
    """
    # Generate unique request ID
    request_id = f"{int(time.time() * 1000)}-{id(request)}"

    # Log request
    log_request(
        endpoint=str(request.url.path),
        method=request.method,
        request_id=request_id,
        params=dict(request.query_params)
    )

    # Process request and measure duration
    start_time = time.time()

    try:
        response = await call_next(request)

        # Calculate duration
        duration_ms = (time.time() - start_time) * 1000

        # Log response
        log_response(
            endpoint=str(request.url.path),
            method=request.method,
            request_id=request_id,
            status_code=response.status_code,
            duration_ms=duration_ms
        )

        # Add request ID to response headers
        response.headers["X-Request-ID"] = request_id

        return response

    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        log_error(
            error_type=type(e).__name__,
            message=str(e),
            request_id=request_id,
            details={"endpoint": str(request.url.path), "method": request.method}
        )
        raise


# ============================================================================
# Exception Handlers
# ============================================================================

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle Pydantic validation errors.

    Args:
        request: HTTP request
        exc: Validation error

    Returns:
        JSON error response
    """
    errors = []
    for error in exc.errors():
        field = " -> ".join(str(loc) for loc in error["loc"])
        message = error["msg"]
        errors.append(f"{field}: {message}")

    log_error(
        error_type="ValidationError",
        message="Request validation failed",
        details={"errors": errors}
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "ValidationError",
            "message": "Request validation failed",
            "details": errors
        }
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle ValueError exceptions.

    Args:
        request: HTTP request
        exc: ValueError exception

    Returns:
        JSON error response
    """
    log_error(
        error_type="ValueError",
        message=str(exc)
    )

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "ValueError",
            "message": str(exc)
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle all other exceptions.

    Args:
        request: HTTP request
        exc: Exception

    Returns:
        JSON error response
    """
    log_error(
        error_type=type(exc).__name__,
        message=str(exc),
        details={"endpoint": str(request.url.path)}
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": type(exc).__name__,
            "message": "Internal server error. Please check logs for details.",
            "detail": str(exc) if config.DEBUG else None
        }
    )


# ============================================================================
# Include Routers
# ============================================================================

app.include_router(routes.router, prefix="/api")

logger.info("API routes registered under /api prefix")


# ============================================================================
# Root Endpoint
# ============================================================================

@app.get("/", tags=["Root"])
async def root() -> Dict[str, Any]:
    """Root endpoint with API information.

    Returns:
        API information and links
    """
    return {
        "name": "Pediatric Ambient Control System API",
        "version": "1.0.0",
        "description": "AI-driven multi-agent system for pediatric patient ambient control",
        "docs": "/docs",
        "health": "/api/health",
        "status": "/api/status",
        "github": "https://github.com/your-repo/pediatric-ambient-system"
    }


# ============================================================================
# Application Entry Point
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    # Run with uvicorn
    uvicorn.run(
        "main:app",
        host=config.HOST,
        port=config.PORT,
        reload=config.DEBUG,
        log_level=config.LOG_LEVEL.lower()
    )
