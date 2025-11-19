"""Structured logging service for activity tracking and observability.

This service provides:
- Structured JSON logging for Cloud Logging
- Activity log for patient interactions
- Request/response logging
- Performance metrics

All logs are formatted for easy parsing and analysis in production.
"""

import logging
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

from backend.models.schemas import ActivityLogEntry, PatientState

logger = logging.getLogger(__name__)


class LoggingService:
    """Service for structured logging and activity tracking.

    Maintains an in-memory activity log and provides structured logging
    for all system events.

    Attributes:
        activity_log: In-memory list of activity entries
        max_entries: Maximum entries to keep in memory
    """

    def __init__(self, max_entries: int = 1000):
        """Initialize LoggingService.

        Args:
            max_entries: Maximum activity log entries to keep in memory
        """
        self.activity_log: List[ActivityLogEntry] = []
        self.max_entries = max_entries

        logger.info(f"LoggingService initialized with max_entries={max_entries}")

    def log_activity(
        self,
        patient_state: PatientState,
        light_config: Dict[str, Any],
        music_track: Dict[str, Any],
        agent_reasoning: Optional[Dict[str, str]] = None
    ) -> ActivityLogEntry:
        """Log a patient interaction activity.

        Args:
            patient_state: Patient state at time of interaction
            light_config: Light configuration applied
            music_track: Music track selected
            agent_reasoning: Reasoning from each agent (optional)

        Returns:
            Created ActivityLogEntry
        """
        entry = ActivityLogEntry(
            patient_state=patient_state.to_dict(),
            light_config=light_config,
            music_track=music_track,
            agent_reasoning=agent_reasoning or {}
        )

        self.activity_log.append(entry)

        # Trim to max_entries
        if len(self.activity_log) > self.max_entries:
            self.activity_log = self.activity_log[-self.max_entries:]

        # Log structured entry
        logger.info(
            "Activity logged",
            extra={
                "activity_type": "patient_interaction",
                "age_group": patient_state.age_group.value,
                "heart_rate": patient_state.heart_rate.value,
                "movement": patient_state.movement.value,
                "medical_context": patient_state.medical_context.value,
                "light_color": light_config.get("color"),
                "light_lux": light_config.get("lux"),
                "music_title": music_track.get("title"),
                "music_artist": music_track.get("artist")
            }
        )

        return entry

    def get_recent_activities(self, count: int = 50) -> List[Dict[str, Any]]:
        """Get most recent activity log entries.

        Args:
            count: Number of entries to retrieve

        Returns:
            List of activity log entries (most recent first)
        """
        recent = self.activity_log[-count:] if self.activity_log else []
        return [entry.model_dump() for entry in reversed(recent)]

    def get_all_activities(self) -> List[Dict[str, Any]]:
        """Get all activity log entries.

        Returns:
            List of all activity log entries
        """
        return [entry.model_dump() for entry in self.activity_log]

    def clear_log(self) -> int:
        """Clear all activity log entries.

        Returns:
            Number of entries cleared
        """
        count = len(self.activity_log)
        self.activity_log = []
        logger.info(f"Activity log cleared: {count} entries removed")
        return count

    def export_to_json(self, file_path: str) -> int:
        """Export activity log to JSON file.

        Args:
            file_path: Path to save JSON file

        Returns:
            Number of entries exported

        Raises:
            IOError: If file cannot be written
        """
        try:
            data = {
                "export_timestamp": datetime.utcnow().isoformat(),
                "entry_count": len(self.activity_log),
                "activities": self.get_all_activities()
            }

            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)

            with open(path, 'w') as f:
                json.dump(data, f, indent=2)

            count = len(self.activity_log)
            logger.info(f"Activity log exported to {file_path}: {count} entries")
            return count

        except Exception as e:
            logger.error(f"Failed to export activity log: {e}")
            raise

    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about logged activities.

        Returns:
            Dictionary with activity statistics
        """
        if not self.activity_log:
            return {
                "total_entries": 0,
                "message": "No activities logged yet"
            }

        # Count by age group
        age_groups: Dict[str, int] = {}
        medical_contexts: Dict[str, int] = {}
        activity_levels: Dict[str, int] = {}

        for entry in self.activity_log:
            state = entry.patient_state
            age_groups[state["age_group"]] = age_groups.get(state["age_group"], 0) + 1
            medical_contexts[state["medical_context"]] = medical_contexts.get(state["medical_context"], 0) + 1
            activity_levels[state.get("activity_level", "unknown")] = activity_levels.get(state.get("activity_level", "unknown"), 0) + 1

        return {
            "total_entries": len(self.activity_log),
            "oldest_entry": self.activity_log[0].timestamp.isoformat() if self.activity_log else None,
            "newest_entry": self.activity_log[-1].timestamp.isoformat() if self.activity_log else None,
            "by_age_group": age_groups,
            "by_medical_context": medical_contexts,
            "by_activity_level": activity_levels
        }


# ============================================================================
# Request/Response Logging Utilities
# ============================================================================

def log_request(
    endpoint: str,
    method: str,
    request_id: str,
    params: Optional[Dict[str, Any]] = None
) -> None:
    """Log an incoming API request.

    Args:
        endpoint: API endpoint path
        method: HTTP method
        request_id: Unique request identifier
        params: Request parameters (optional)
    """
    logger.info(
        f"API Request: {method} {endpoint}",
        extra={
            "event_type": "api_request",
            "endpoint": endpoint,
            "method": method,
            "request_id": request_id,
            "params": params or {}
        }
    )


def log_response(
    endpoint: str,
    method: str,
    request_id: str,
    status_code: int,
    duration_ms: float
) -> None:
    """Log an API response.

    Args:
        endpoint: API endpoint path
        method: HTTP method
        request_id: Unique request identifier
        status_code: HTTP status code
        duration_ms: Request duration in milliseconds
    """
    logger.info(
        f"API Response: {method} {endpoint} - {status_code} ({duration_ms:.2f}ms)",
        extra={
            "event_type": "api_response",
            "endpoint": endpoint,
            "method": method,
            "request_id": request_id,
            "status_code": status_code,
            "duration_ms": duration_ms
        }
    )


def log_error(
    error_type: str,
    message: str,
    request_id: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None
) -> None:
    """Log an error with structured context.

    Args:
        error_type: Type of error
        message: Error message
        request_id: Request ID if applicable
        details: Additional error details
    """
    logger.error(
        f"Error: {error_type} - {message}",
        extra={
            "event_type": "error",
            "error_type": error_type,
            "message": message,
            "request_id": request_id,
            "details": details or {}
        }
    )


def log_agent_call(
    agent_name: str,
    request_id: str,
    input_data: Dict[str, Any],
    duration_ms: Optional[float] = None,
    success: bool = True
) -> None:
    """Log an AI agent call.

    Args:
        agent_name: Name of the agent (maestro, safety, environment, music)
        request_id: Request identifier
        input_data: Input data sent to agent
        duration_ms: Call duration in milliseconds
        success: Whether the call succeeded
    """
    logger.info(
        f"Agent Call: {agent_name} - {'SUCCESS' if success else 'FAILED'}",
        extra={
            "event_type": "agent_call",
            "agent_name": agent_name,
            "request_id": request_id,
            "input_data": input_data,
            "duration_ms": duration_ms,
            "success": success
        }
    )


# ============================================================================
# Singleton Instance
# ============================================================================

_logging_service_instance: Optional[LoggingService] = None


def get_logging_service() -> LoggingService:
    """Get or create LoggingService singleton instance.

    Returns:
        LoggingService instance
    """
    global _logging_service_instance

    if _logging_service_instance is None:
        _logging_service_instance = LoggingService()
        logger.info("LoggingService singleton created")

    return _logging_service_instance


def reset_logging_service() -> None:
    """Reset the LoggingService singleton.

    Useful for testing.
    """
    global _logging_service_instance
    _logging_service_instance = None
    logger.info("LoggingService singleton reset")
