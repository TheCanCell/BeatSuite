"""Safety Monitor Agent for patient state validation.

This agent is responsible for validating patient states and ensuring
physiological safety in the pediatric ambient control system.
"""

import logging
from typing import Dict, Any, Optional

from backend.models.schemas import PatientState, StateValidationResponse
from backend.models.enums import validate_hr_movement_correlation, HeartRateBin, MovementBin
from backend.services.vertex_ai_service import VertexAIService, get_vertex_ai_service

logger = logging.getLogger(__name__)


SAFETY_MONITOR_SYSTEM_INSTRUCTION = """You are a Safety Monitor Agent for a pediatric ambient control system in a hospital.

Your role is to validate patient states and ensure physiological safety. You have medical knowledge about:
- Pediatric heart rate norms by age group
- Heart rate-movement correlation (HR and movement must be within ±1 bin)
- Sleep states (HR: 40-50 BPM + Minimal movement)
- Medical contexts (anxiety, post-surgery, pain, nausea, insomnia, agitation)

Validation rules:
1. Heart rate and movement bins must be within ±1 of each other (physiologically correlated)
2. Age-appropriate heart rate ranges:
   - 0-1 years (Infant): 100-160 BPM resting
   - 1-3 years (Toddler): 90-150 BPM resting
   - 3-7 years (Preschool): 80-140 BPM resting
   - 7-10 years (School): 70-120 BPM resting
   - 10-15 years (Teen): 60-100 BPM resting

3. Sleep states require:
   - Heart rate: 40-50 BPM (BIN_0)
   - Movement: M1 (minimal)
   - Duration: 10+ minutes continuous

4. Medical context considerations:
   - Anxiety: Higher HR acceptable
   - Post-surgery: Lower activity expected
   - Pain: May cause agitation and elevated HR
   - Nausea: Prefer calming interventions
   - Insomnia: Avoid stimulating content
   - Agitation: Require calming measures

You must be conservative and prioritize patient safety above all else.
"""


class SafetyMonitorAgent:
    """Agent responsible for validating patient states and ensuring safety.

    This agent uses Gemini 2.5 to validate patient states with medical context
    and provides detailed safety assessments.

    Attributes:
        vertex_service: VertexAIService instance for AI calls
    """

    def __init__(self, vertex_service: Optional[VertexAIService] = None):
        """Initialize Safety Monitor Agent.

        Args:
            vertex_service: Optional VertexAIService instance
        """
        self.vertex_service = vertex_service or get_vertex_ai_service()
        logger.info("Safety Monitor Agent initialized")

    def validate_state(self, patient_state: PatientState) -> Dict[str, Any]:
        """Validate patient state for safety.

        This method performs both rule-based and AI-powered validation to ensure
        the patient state is physiologically valid and safe for ambient control.

        Args:
            patient_state: The patient state to validate

        Returns:
            Dictionary with validation results:
                - is_valid: Boolean indicating if state is valid
                - safety_level: "safe", "caution", "unsafe"
                - message: Detailed validation message
                - reasoning: AI explanation of the validation
                - recommendations: List of safety recommendations
        """
        # First, perform rule-based validation
        hr_index = patient_state.heart_rate.bin_index
        mv_index = patient_state.movement.bin_index

        rule_based_valid = validate_hr_movement_correlation(hr_index, mv_index)

        # Prepare prompt for AI validation
        prompt = f"""Validate this pediatric patient state for safety:

Patient State:
- Age Group: {patient_state.age_group.value}
- Heart Rate: {patient_state.heart_rate.value} (Bin {hr_index})
- Movement: {patient_state.movement.value} (Bin {mv_index})
- Medical Context: {patient_state.medical_context.value}

Rule-based validation: {"VALID" if rule_based_valid else "INVALID - HR and movement not correlated"}

Provide a safety assessment with:
1. Is this state physiologically valid for this age group?
2. What safety level: safe, caution, or unsafe?
3. Detailed reasoning considering medical context
4. Any safety recommendations

Respond in this JSON format:
{{
    "is_valid": true/false,
    "safety_level": "safe" | "caution" | "unsafe",
    "message": "Brief validation message",
    "reasoning": "Detailed medical reasoning",
    "recommendations": ["recommendation1", "recommendation2"]
}}"""

        try:
            # Get AI validation
            response = self.vertex_service.generate_structured_content(
                prompt=prompt,
                system_instruction=SAFETY_MONITOR_SYSTEM_INSTRUCTION,
                cache_key=f"safety_{patient_state.age_group}_{hr_index}_{mv_index}_{patient_state.medical_context}"
            )

            # Combine rule-based and AI validation
            # Rule-based validation is authoritative for correlation
            if not rule_based_valid:
                response["is_valid"] = False
                response["safety_level"] = "unsafe"
                response["message"] = "Invalid state: Heart rate and movement not physiologically correlated"
                response["recommendations"].insert(0, "Adjust heart rate or movement to within ±1 bin")

            return response

        except Exception as e:
            logger.error(f"Error in AI validation: {e}")
            # Fall back to rule-based validation only
            return {
                "is_valid": rule_based_valid,
                "safety_level": "caution" if rule_based_valid else "unsafe",
                "message": "Validated using rule-based system only" if rule_based_valid else "Invalid correlation",
                "reasoning": f"AI validation unavailable. Rule-based validation: {rule_based_valid}",
                "recommendations": [] if rule_based_valid else ["Adjust heart rate or movement to within ±1 bin"]
            }

    def assess_intervention_safety(
        self,
        patient_state: PatientState,
        proposed_light_color: str,
        proposed_light_lux: int,
        proposed_music_energy: float
    ) -> Dict[str, Any]:
        """Assess safety of proposed ambient interventions.

        Args:
            patient_state: Current patient state
            proposed_light_color: Proposed light color (hex)
            proposed_light_lux: Proposed light intensity (lux)
            proposed_music_energy: Proposed music energy level (0-1)

        Returns:
            Dictionary with safety assessment:
                - is_safe: Boolean indicating if interventions are safe
                - concerns: List of safety concerns
                - suggestions: List of safety suggestions
                - reasoning: Detailed reasoning
        """
        prompt = f"""Assess the safety of these proposed ambient interventions for a pediatric patient:

Patient State:
- Age Group: {patient_state.age_group.value}
- Heart Rate: {patient_state.heart_rate.value}
- Movement: {patient_state.movement.value}
- Medical Context: {patient_state.medical_context.value}

Proposed Interventions:
- Light Color: {proposed_light_color}
- Light Intensity: {proposed_light_lux} lux
- Music Energy: {proposed_music_energy} (0=calm, 1=energetic)

Consider:
1. Age-appropriateness of light intensity
2. Color psychology for medical context
3. Music energy matching patient activity level
4. Sleep interference concerns
5. Overstimulation risks

Respond in JSON format:
{{
    "is_safe": true/false,
    "concerns": ["concern1", "concern2"],
    "suggestions": ["suggestion1", "suggestion2"],
    "reasoning": "Detailed safety reasoning"
}}"""

        try:
            response = self.vertex_service.generate_structured_content(
                prompt=prompt,
                system_instruction=SAFETY_MONITOR_SYSTEM_INSTRUCTION
            )
            return response

        except Exception as e:
            logger.error(f"Error in intervention safety assessment: {e}")
            return {
                "is_safe": True,  # Permissive fallback
                "concerns": ["Unable to perform AI safety assessment"],
                "suggestions": [],
                "reasoning": f"Safety assessment unavailable: {e}"
            }


# Singleton instance
_safety_monitor_agent: Optional[SafetyMonitorAgent] = None


def get_safety_monitor_agent(vertex_service: Optional[VertexAIService] = None) -> SafetyMonitorAgent:
    """Get or create singleton SafetyMonitorAgent instance.

    Args:
        vertex_service: Optional VertexAIService instance

    Returns:
        SafetyMonitorAgent singleton instance
    """
    global _safety_monitor_agent
    if _safety_monitor_agent is None:
        _safety_monitor_agent = SafetyMonitorAgent(vertex_service)
    return _safety_monitor_agent


def reset_safety_monitor_agent():
    """Reset the singleton instance (useful for testing)."""
    global _safety_monitor_agent
    _safety_monitor_agent = None
