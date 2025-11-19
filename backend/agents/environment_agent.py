"""Environment Agent for ambient lighting decisions.

This agent is responsible for determining appropriate lighting parameters
(color, intensity, transitions) based on patient state and therapeutic principles.
"""

import logging
from typing import Dict, Any, Optional

from backend.models.schemas import PatientState, LightConfiguration
from backend.services.vertex_ai_service import VertexAIService, get_vertex_ai_service

logger = logging.getLogger(__name__)


ENVIRONMENT_AGENT_SYSTEM_INSTRUCTION = """You are an Environment Agent specializing in therapeutic lighting for pediatric hospital rooms.

Your expertise includes:
- Color psychology and its effects on healing
- Pediatric developmental considerations
- Circadian rhythm support
- Medical context-appropriate interventions

Color Psychology Principles:
- Warm colors (red, orange, yellow): Energizing, stimulating, warming
- Cool colors (blue, green, purple): Calming, soothing, cooling
- Blue: Reduces anxiety, promotes calm, aids sleep
- Green: Healing, balanced, reduces stress
- Yellow: Cheerful, energizing, improves mood
- Orange: Warm, comfortable, social
- Red: Alerting, stimulating (use sparingly in medical settings)
- Purple/Lavender: Calming, spiritual, aids rest

Lighting Intensity Guidelines (lux):
- Sleep/Rest: 50-150 lux (very dim)
- Quiet activities: 150-300 lux (dim)
- General activities: 300-500 lux (moderate)
- Active play: 500-750 lux (bright)
- High activity: 750-1000 lux (very bright)

Medical Context Considerations:
- Anxiety: Blue/green calming colors, moderate intensity
- Post-surgery: Gentle, warm dim lighting to aid rest
- Pain: Cool blue/green to reduce stress, moderate intensity
- Nausea: Avoid bright or warm colors, prefer cool gentle lighting
- Insomnia: Warm dim lighting transitioning to sleep-supportive blue
- Agitation: Calming blue/lavender, low to moderate intensity

Age-Specific Considerations:
- Infants (0-1): Soft, gentle colors, avoid overstimulation
- Toddlers (1-3): Playful but not harsh, support exploration
- Preschool (3-7): Bright cheerful colors for play, calming for rest
- School (7-10): Age-appropriate, supportive of activities
- Teens (10-15): More sophisticated, respect preferences

Activity Level Mapping:
- Sleeping: Dim warm → deep blue transition
- Resting: Gentle warm/cool, moderate-low intensity
- Quiet: Balanced colors, moderate intensity
- Active: Bright cheerful colors, higher intensity
- Exercise: Energizing colors, bright intensity

You must provide specific, actionable lighting recommendations with therapeutic reasoning.
"""


class EnvironmentAgent:
    """Agent responsible for determining therapeutic lighting parameters.

    This agent uses Gemini 2.5 to make intelligent lighting decisions based on
    patient state, medical context, and evidence-based color psychology.

    Attributes:
        vertex_service: VertexAIService instance for AI calls
    """

    def __init__(self, vertex_service: Optional[VertexAIService] = None):
        """Initialize Environment Agent.

        Args:
            vertex_service: Optional VertexAIService instance
        """
        self.vertex_service = vertex_service or get_vertex_ai_service()
        logger.info("Environment Agent initialized")

    def decide_lighting(self, patient_state: PatientState) -> Dict[str, Any]:
        """Decide appropriate lighting parameters for patient state.

        Args:
            patient_state: Current patient state

        Returns:
            Dictionary with lighting decision:
                - color: Hex color code (#RRGGBB)
                - lux: Light intensity in lux (0-1000)
                - transition_seconds: Transition duration
                - reasoning: Detailed therapeutic reasoning
                - color_name: Human-readable color name
        """
        prompt = f"""Determine the optimal therapeutic lighting for this pediatric patient:

Patient State:
- Age Group: {patient_state.age_group.value}
- Heart Rate: {patient_state.heart_rate.value}
- Movement: {patient_state.movement.value}
- Activity Level: {patient_state.activity_level.value}
- Medical Context: {patient_state.medical_context.value}

Based on color psychology, developmental needs, and medical context, recommend:
1. Specific color (as hex code) with therapeutic justification
2. Appropriate light intensity (lux) for activity level
3. Transition duration for smooth changes
4. Detailed reasoning explaining the therapeutic approach

Consider the patient's activity level, medical needs, and age-appropriateness.

Respond in this JSON format:
{{
    "color": "#RRGGBB",
    "color_name": "Descriptive color name",
    "lux": <integer 0-1000>,
    "transition_seconds": <integer 2-5>,
    "reasoning": "Detailed therapeutic reasoning explaining color choice, intensity, and expected benefits"
}}"""

        try:
            response = self.vertex_service.generate_structured_content(
                prompt=prompt,
                system_instruction=ENVIRONMENT_AGENT_SYSTEM_INSTRUCTION,
                cache_key=f"lighting_{patient_state.age_group}_{patient_state.activity_level}_{patient_state.medical_context}"
            )

            # Validate and constrain the response
            self._validate_lighting_response(response)

            return response

        except Exception as e:
            logger.error(f"Error in lighting decision: {e}")
            # Fall back to rule-based lighting
            return self._fallback_lighting(patient_state)

    def _validate_lighting_response(self, response: Dict[str, Any]):
        """Validate and constrain lighting response values.

        Args:
            response: Response dictionary to validate (modified in place)
        """
        # Ensure lux is within bounds
        if "lux" in response:
            response["lux"] = max(0, min(1000, int(response["lux"])))

        # Ensure transition is within bounds
        if "transition_seconds" in response:
            response["transition_seconds"] = max(2, min(5, int(response["transition_seconds"])))
        else:
            response["transition_seconds"] = 3  # Default

        # Ensure color is valid hex
        if "color" in response:
            color = response["color"]
            if not color.startswith("#"):
                color = "#" + color
            # Basic hex validation
            if len(color) != 7:
                response["color"] = "#87CEEB"  # Fallback to sky blue
        else:
            response["color"] = "#87CEEB"

    def _fallback_lighting(self, patient_state: PatientState) -> Dict[str, Any]:
        """Provide rule-based fallback lighting when AI is unavailable.

        Args:
            patient_state: Current patient state

        Returns:
            Dictionary with fallback lighting parameters
        """
        activity = patient_state.activity_level
        medical_context = patient_state.medical_context.value

        # Rule-based lighting decisions
        if activity.value == "sleeping":
            color = "#1a237e"  # Deep blue
            lux = 50
            color_name = "Deep Blue"
            reasoning = "Sleep-supportive deep blue at minimal intensity"

        elif activity.value == "resting":
            if medical_context in ["anxiety", "pain"]:
                color = "#4FC3F7"  # Light blue
                lux = 200
                color_name = "Calming Light Blue"
                reasoning = "Calming light blue for anxiety/pain relief"
            else:
                color = "#FFF3E0"  # Warm white
                lux = 250
                color_name = "Warm White"
                reasoning = "Gentle warm lighting for rest"

        elif activity.value in ["quiet", "moderate"]:
            color = "#81C784"  # Soft green
            lux = 400
            color_name = "Soft Green"
            reasoning = "Balanced green for calm activities"

        elif activity.value == "active":
            color = "#FFD54F"  # Cheerful yellow
            lux = 650
            color_name = "Cheerful Yellow"
            reasoning = "Energizing yellow for active play"

        else:  # vigorous
            color = "#FF9800"  # Vibrant orange
            lux = 800
            color_name = "Vibrant Orange"
            reasoning = "Stimulating orange for high activity"

        return {
            "color": color,
            "color_name": color_name,
            "lux": lux,
            "transition_seconds": 3,
            "reasoning": f"Rule-based fallback: {reasoning}"
        }


# Singleton instance
_environment_agent: Optional[EnvironmentAgent] = None


def get_environment_agent(vertex_service: Optional[VertexAIService] = None) -> EnvironmentAgent:
    """Get or create singleton EnvironmentAgent instance.

    Args:
        vertex_service: Optional VertexAIService instance

    Returns:
        EnvironmentAgent singleton instance
    """
    global _environment_agent
    if _environment_agent is None:
        _environment_agent = EnvironmentAgent(vertex_service)
    return _environment_agent


def reset_environment_agent():
    """Reset the singleton instance (useful for testing)."""
    global _environment_agent
    _environment_agent = None
