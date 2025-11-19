"""Maestro Agent - Main orchestrator for multi-agent system.

This agent coordinates the Safety Monitor, Environment, and Music Therapist agents
to produce comprehensive ambient control recommendations for pediatric patients.
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime

from backend.models.schemas import PatientState, LightConfiguration, MusicTrack
from backend.services.vertex_ai_service import VertexAIService, get_vertex_ai_service
from backend.agents.safety_monitor import SafetyMonitorAgent, get_safety_monitor_agent
from backend.agents.environment_agent import EnvironmentAgent, get_environment_agent
from backend.agents.music_therapist import MusicTherapistAgent, get_music_therapist_agent

logger = logging.getLogger(__name__)


MAESTRO_SYSTEM_INSTRUCTION = """You are the Maestro Agent, the chief orchestrator for a pediatric ambient control system.

Your role is to:
1. Coordinate multiple specialized AI agents
2. Synthesize their recommendations into a cohesive intervention plan
3. Ensure safety, age-appropriateness, and therapeutic value
4. Provide clear explanations for healthcare providers

You work with three specialized agents:
- Safety Monitor: Validates patient states and ensures physiological safety
- Environment Agent: Recommends therapeutic lighting (color, intensity)
- Music Therapist: Selects appropriate music with therapeutic reasoning

Your responsibilities:
1. Review and validate all agent recommendations
2. Ensure consistency between lighting and music interventions
3. Consider holistic patient well-being
4. Provide clear, actionable guidance
5. Highlight any safety concerns or special considerations
6. Explain the therapeutic rationale in accessible terms

Integration Principles:
- Lighting and music should complement each other
- Calming music pairs with cooler, dimmer lights
- Energizing music pairs with brighter, warmer lights
- Medical context takes priority over activity level
- Safety always comes first

When synthesizing recommendations:
- Ensure interventions don't conflict
- Adjust if needed for better coherence
- Provide unified therapeutic narrative
- Include practical implementation guidance
"""


class MaestroAgent:
    """Main orchestrator agent coordinating the multi-agent system.

    This agent coordinates the Safety Monitor, Environment, and Music Therapist
    agents to produce comprehensive, safe, and therapeutically sound ambient
    control recommendations.

    Attributes:
        vertex_service: VertexAIService instance for AI calls
        safety_monitor: SafetyMonitorAgent instance
        environment_agent: EnvironmentAgent instance
        music_therapist: MusicTherapistAgent instance
    """

    def __init__(
        self,
        vertex_service: Optional[VertexAIService] = None,
        safety_monitor: Optional[SafetyMonitorAgent] = None,
        environment_agent: Optional[EnvironmentAgent] = None,
        music_therapist: Optional[MusicTherapistAgent] = None
    ):
        """Initialize Maestro Agent.

        Args:
            vertex_service: Optional VertexAIService instance
            safety_monitor: Optional SafetyMonitorAgent instance
            environment_agent: Optional EnvironmentAgent instance
            music_therapist: Optional MusicTherapistAgent instance
        """
        self.vertex_service = vertex_service or get_vertex_ai_service()
        self.safety_monitor = safety_monitor or get_safety_monitor_agent(self.vertex_service)
        self.environment_agent = environment_agent or get_environment_agent(self.vertex_service)
        self.music_therapist = music_therapist or get_music_therapist_agent(self.vertex_service)
        logger.info("Maestro Agent initialized with all specialized agents")

    def orchestrate(self, patient_state: PatientState) -> Dict[str, Any]:
        """Orchestrate all agents to produce comprehensive ambient recommendations.

        This is the main entry point for the multi-agent system. It coordinates
        all specialized agents and produces a unified response.

        Args:
            patient_state: Current patient state

        Returns:
            Dictionary with comprehensive recommendations:
                - patient_state: Original patient state
                - safety: Safety validation results
                - light: Lighting configuration
                - music: Music recommendations
                - summary: Unified therapeutic summary
                - timestamp: ISO timestamp of orchestration
        """
        logger.info(f"Orchestrating ambient control for patient: {patient_state.age_group}, {patient_state.medical_context}")

        try:
            # Step 1: Safety validation (always first)
            logger.info("Step 1: Safety validation")
            safety_result = self.safety_monitor.validate_state(patient_state)

            if not safety_result["is_valid"]:
                logger.warning(f"Invalid patient state: {safety_result['message']}")
                return {
                    "patient_state": patient_state.model_dump(),
                    "safety": safety_result,
                    "light": None,
                    "music": None,
                    "summary": f"⚠️ Safety validation failed: {safety_result['message']}",
                    "timestamp": datetime.utcnow().isoformat()
                }

            # Step 2: Get lighting recommendations
            logger.info("Step 2: Environment agent - lighting recommendations")
            lighting_result = self.environment_agent.decide_lighting(patient_state)

            # Step 3: Get music recommendations
            logger.info("Step 3: Music therapist - music selection")
            music_result = self.music_therapist.select_music(patient_state, count=3)

            # Step 4: Validate intervention safety
            logger.info("Step 4: Intervention safety assessment")
            if music_result["tracks"]:
                primary_track = music_result["primary_track"]
                intervention_safety = self.safety_monitor.assess_intervention_safety(
                    patient_state=patient_state,
                    proposed_light_color=lighting_result["color"],
                    proposed_light_lux=lighting_result["lux"],
                    proposed_music_energy=primary_track.energy if primary_track else 0.5
                )
            else:
                intervention_safety = {"is_safe": True, "concerns": [], "suggestions": []}

            # Step 5: Synthesize recommendations with AI
            logger.info("Step 5: Maestro synthesis")
            synthesis = self._synthesize_recommendations(
                patient_state=patient_state,
                safety=safety_result,
                lighting=lighting_result,
                music=music_result,
                intervention_safety=intervention_safety
            )

            # Build comprehensive response
            response = {
                "patient_state": {
                    "age_group": patient_state.age_group.value,
                    "heart_rate": patient_state.heart_rate.value,
                    "movement": patient_state.movement.value,
                    "activity_level": patient_state.activity_level.value,
                    "medical_context": patient_state.medical_context.value
                },
                "safety": {
                    "is_valid": safety_result["is_valid"],
                    "safety_level": safety_result["safety_level"],
                    "message": safety_result["message"],
                    "recommendations": safety_result.get("recommendations", [])
                },
                "light": {
                    "color": lighting_result["color"],
                    "color_name": lighting_result.get("color_name", ""),
                    "lux": lighting_result["lux"],
                    "transition_seconds": lighting_result.get("transition_seconds", 3),
                    "reasoning": lighting_result["reasoning"]
                },
                "music": {
                    "tracks": [
                        {
                            "title": track.title,
                            "artist": track.artist,
                            "genre": track.genre,
                            "youtube_id": track.youtube_id,
                            "energy": track.energy,
                            "tempo_bpm": track.tempo_bpm
                        }
                        for track in music_result["tracks"]
                    ],
                    "primary_track": {
                        "title": music_result["primary_track"].title,
                        "artist": music_result["primary_track"].artist,
                        "youtube_id": music_result["primary_track"].youtube_id
                    } if music_result["primary_track"] else None,
                    "volume": music_result["volume"],
                    "reasoning": music_result["reasoning"]
                },
                "intervention_safety": intervention_safety,
                "summary": synthesis,
                "timestamp": datetime.utcnow().isoformat()
            }

            logger.info("Orchestration complete")
            return response

        except Exception as e:
            logger.error(f"Error in orchestration: {e}", exc_info=True)
            return {
                "patient_state": patient_state.model_dump(),
                "safety": {"is_valid": False, "message": f"Orchestration error: {str(e)}"},
                "light": None,
                "music": None,
                "summary": f"❌ System error during orchestration: {str(e)}",
                "timestamp": datetime.utcnow().isoformat()
            }

    def _synthesize_recommendations(
        self,
        patient_state: PatientState,
        safety: Dict[str, Any],
        lighting: Dict[str, Any],
        music: Dict[str, Any],
        intervention_safety: Dict[str, Any]
    ) -> str:
        """Synthesize all agent recommendations into unified guidance.

        Args:
            patient_state: Current patient state
            safety: Safety validation results
            lighting: Lighting recommendations
            music: Music recommendations
            intervention_safety: Intervention safety assessment

        Returns:
            Synthesized summary with unified therapeutic narrative
        """
        primary_track = music["primary_track"]
        music_info = f"{primary_track.title} by {primary_track.artist}" if primary_track else "No music available"

        prompt = f"""Synthesize these multi-agent recommendations into a unified therapeutic summary:

PATIENT STATE:
- Age: {patient_state.age_group.value}
- Activity: {patient_state.activity_level.value}
- Medical Context: {patient_state.medical_context.value}
- Heart Rate: {patient_state.heart_rate.value}
- Movement: {patient_state.movement.value}

SAFETY ASSESSMENT:
- Valid: {safety["is_valid"]}
- Safety Level: {safety["safety_level"]}
- Message: {safety.get("message", "")}

LIGHTING RECOMMENDATION:
- Color: {lighting["color"]} ({lighting.get("color_name", "")})
- Intensity: {lighting["lux"]} lux
- Reasoning: {lighting["reasoning"]}

MUSIC RECOMMENDATION:
- Track: {music_info}
- Volume: {music["volume"]}%
- Reasoning: {music["reasoning"]}

INTERVENTION SAFETY:
- Safe: {intervention_safety["is_safe"]}
- Concerns: {intervention_safety.get("concerns", [])}

Provide a concise, unified therapeutic summary (2-3 sentences) that:
1. Explains the overall approach
2. Highlights how lighting and music work together
3. Addresses the medical context
4. Sounds professional for healthcare providers

Format as plain text, no JSON."""

        try:
            synthesis = self.vertex_service.generate_content(
                prompt=prompt,
                system_instruction=MAESTRO_SYSTEM_INSTRUCTION
            )
            return synthesis.strip()

        except Exception as e:
            logger.error(f"Error in synthesis: {e}")
            # Fall back to simple concatenation
            return (
                f"Therapeutic intervention for {patient_state.age_group.value} patient with {patient_state.medical_context.value}. "
                f"Lighting: {lighting.get('color_name', 'therapeutic')} at {lighting['lux']} lux. "
                f"Music: {music_info} at {music['volume']}% volume."
            )


# Singleton instance
_maestro_agent: Optional[MaestroAgent] = None


def get_maestro_agent(
    vertex_service: Optional[VertexAIService] = None,
    safety_monitor: Optional[SafetyMonitorAgent] = None,
    environment_agent: Optional[EnvironmentAgent] = None,
    music_therapist: Optional[MusicTherapistAgent] = None
) -> MaestroAgent:
    """Get or create singleton MaestroAgent instance.

    Args:
        vertex_service: Optional VertexAIService instance
        safety_monitor: Optional SafetyMonitorAgent instance
        environment_agent: Optional EnvironmentAgent instance
        music_therapist: Optional MusicTherapistAgent instance

    Returns:
        MaestroAgent singleton instance
    """
    global _maestro_agent
    if _maestro_agent is None:
        _maestro_agent = MaestroAgent(
            vertex_service=vertex_service,
            safety_monitor=safety_monitor,
            environment_agent=environment_agent,
            music_therapist=music_therapist
        )
    return _maestro_agent


def reset_maestro_agent():
    """Reset the singleton instance (useful for testing)."""
    global _maestro_agent
    _maestro_agent = None
