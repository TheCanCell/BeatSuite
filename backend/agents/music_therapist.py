"""Music Therapist Agent for therapeutic music selection.

This agent is responsible for selecting appropriate music based on patient state,
age-appropriateness, and evidence-based music therapy principles.
"""

import logging
from typing import Dict, Any, Optional, List

from backend.models.schemas import PatientState, MusicTrack
from backend.services.vertex_ai_service import VertexAIService, get_vertex_ai_service
from backend.services.music_service import MusicService, get_music_service

logger = logging.getLogger(__name__)


MUSIC_THERAPIST_SYSTEM_INSTRUCTION = """You are a Music Therapist Agent specializing in pediatric music therapy for hospital settings.

Your expertise includes:
- Evidence-based music therapy principles
- Developmental music preferences by age
- Therapeutic music selection for medical contexts
- Tempo and energy matching to patient state

Music Therapy Principles:

Tempo Guidelines (BPM):
- Sleep/Deep rest: 50-70 BPM (very slow, lullaby-like)
- Resting: 60-80 BPM (slow, calming)
- Quiet activities: 80-100 BPM (moderate, gentle)
- Active play: 100-120 BPM (upbeat, energetic)
- High activity: 120-140 BPM (fast, exciting)

Energy Levels (0-1 scale):
- 0.0-0.2: Very calm, sleep-inducing
- 0.2-0.4: Gentle, soothing
- 0.4-0.6: Moderate, balanced
- 0.6-0.8: Upbeat, energetic
- 0.8-1.0: Very energetic, exciting

Age-Appropriate Music Preferences:
- Infants (0-1): Lullabies, white noise, classical music, gentle melodies
- Toddlers (1-3): Nursery rhymes, simple songs, animal sounds, soft melodies
- Preschool (3-7): Disney songs, Sesame Street, simple pop, animated film music
- School (7-10): Popular kids music, video game soundtracks, upbeat pop
- Teens (10-15): Contemporary pop, indie, lo-fi, age-appropriate trending music

Medical Context Guidelines:
- Anxiety: Slow tempo (60-80 BPM), calming genres, predictable patterns
- Post-surgery: Very gentle, soothing, classical or ambient
- Pain: Distraction through preferred music, moderate volume
- Nausea: Avoid jarring sounds, prefer gentle instrumental
- Insomnia: Progressive relaxation, decreasing tempo
- Agitation: Calming, familiar music, slow tempo

Therapeutic Tags to Prioritize:
- Calming: For anxiety, agitation, high stress
- Soothing: For pain, discomfort, restlessness
- Energizing: For low mood, morning routines
- Playful: For engagement, social interaction
- Focus: For concentration, quiet activities
- Sleep: For bedtime, deep rest

Genre Considerations:
- Classical: Universally therapeutic, evidence-based benefits
- Lullabies: Essential for infants/sleep
- Pop: Age-appropriate for older children
- Instrumental: Good for medical contexts
- Nature sounds: Calming, universally accepted

Volume Recommendations:
- Sleep: 20-30% (very soft)
- Rest: 30-40% (gentle background)
- Quiet activity: 40-60% (comfortable)
- Active: 60-70% (engaging)
- High activity: 70-80% (energizing, not excessive)

You must select music that is:
1. Age-developmentally appropriate
2. Matches activity energy level
3. Addresses medical context needs
4. Evidence-based for therapeutic outcomes
"""


class MusicTherapistAgent:
    """Agent responsible for therapeutic music selection.

    This agent uses Gemini 2.5 and the MusicService to make intelligent
    music selections based on patient state and music therapy principles.

    Attributes:
        vertex_service: VertexAIService instance for AI calls
        music_service: MusicService instance for music data
    """

    def __init__(
        self,
        vertex_service: Optional[VertexAIService] = None,
        music_service: Optional[MusicService] = None
    ):
        """Initialize Music Therapist Agent.

        Args:
            vertex_service: Optional VertexAIService instance
            music_service: Optional MusicService instance
        """
        self.vertex_service = vertex_service or get_vertex_ai_service()
        self.music_service = music_service or get_music_service()
        logger.info("Music Therapist Agent initialized")

    def select_music(self, patient_state: PatientState, count: int = 3) -> Dict[str, Any]:
        """Select therapeutic music for patient state.

        Args:
            patient_state: Current patient state
            count: Number of songs to recommend (default 3)

        Returns:
            Dictionary with music selection:
                - tracks: List of MusicTrack objects
                - volume: Recommended volume (0-100)
                - reasoning: Therapeutic reasoning for selection
                - primary_track: The top recommended track
        """
        # Get music recommendations from music service
        recommended_tracks = self.music_service.recommend_music(patient_state, count=count)

        if not recommended_tracks:
            logger.warning("No music tracks found for patient state")
            return {
                "tracks": [],
                "volume": 50,
                "reasoning": "No suitable music found in database",
                "primary_track": None
            }

        # Prepare track information for AI analysis
        tracks_info = []
        for i, track in enumerate(recommended_tracks, 1):
            tracks_info.append(f"""
Track {i}:
- Title: {track.title}
- Artist: {track.artist}
- Genre: {track.genre}
- Energy: {track.energy_level}
- Tempo: {track.tempo_bpm} BPM
- Tags: {', '.join(track.therapeutic_tags)}
""")

        tracks_summary = "\n".join(tracks_info)

        # Get AI therapeutic analysis and volume recommendation
        prompt = f"""Analyze these music recommendations for a pediatric patient and provide therapeutic guidance:

Patient State:
- Age Group: {patient_state.age_group.value}
- Heart Rate: {patient_state.heart_rate.value}
- Movement: {patient_state.movement.value}
- Activity Level: {patient_state.activity_level.value}
- Medical Context: {patient_state.medical_context.value}

Recommended Tracks:
{tracks_summary}

Provide:
1. Which track is the PRIMARY recommendation (1, 2, or 3) and why
2. Appropriate volume level (0-100) considering activity and medical context
3. Detailed therapeutic reasoning explaining:
   - Why these tracks are appropriate
   - How they address the medical context
   - Expected therapeutic benefits
   - Any special considerations

Respond in this JSON format:
{{
    "primary_track_index": <1, 2, or 3>,
    "volume": <integer 0-100>,
    "reasoning": "Detailed therapeutic reasoning explaining the music selection approach and expected benefits"
}}"""

        try:
            response = self.vertex_service.generate_structured_content(
                prompt=prompt,
                system_instruction=MUSIC_THERAPIST_SYSTEM_INSTRUCTION,
                cache_key=f"music_{patient_state.age_group}_{patient_state.activity_level}_{patient_state.medical_context}"
            )

            # Extract primary track index (1-based to 0-based)
            primary_index = response.get("primary_track_index", 1) - 1
            primary_index = max(0, min(len(recommended_tracks) - 1, primary_index))

            # Validate volume
            volume = max(0, min(100, int(response.get("volume", 50))))

            return {
                "tracks": recommended_tracks,
                "volume": volume,
                "reasoning": response.get("reasoning", "Music selected based on patient state"),
                "primary_track": recommended_tracks[primary_index] if recommended_tracks else None
            }

        except Exception as e:
            logger.error(f"Error in music selection AI analysis: {e}")
            # Fall back to rule-based volume
            volume = self._fallback_volume(patient_state)

            return {
                "tracks": recommended_tracks,
                "volume": volume,
                "reasoning": f"Music selected by recommendation system. Volume: {volume}%",
                "primary_track": recommended_tracks[0] if recommended_tracks else None
            }

    def _fallback_volume(self, patient_state: PatientState) -> int:
        """Provide rule-based fallback volume when AI is unavailable.

        Args:
            patient_state: Current patient state

        Returns:
            Recommended volume (0-100)
        """
        activity = patient_state.activity_level.value
        medical_context = patient_state.medical_context.value

        # Rule-based volume decisions
        if activity == "sleeping":
            return 25  # Very soft
        elif activity == "resting":
            if medical_context in ["anxiety", "pain", "nausea"]:
                return 30  # Gentle
            return 40
        elif activity in ["quiet", "moderate"]:
            return 55
        elif activity == "active":
            return 70
        else:  # vigorous
            return 75  # Energizing but not excessive

    def get_therapeutic_tags(self, patient_state: PatientState) -> List[str]:
        """Get recommended therapeutic tags for patient state.

        Args:
            patient_state: Current patient state

        Returns:
            List of therapeutic tag recommendations
        """
        tags = []

        # Medical context-based tags
        medical_context = patient_state.medical_context.value
        if medical_context == "anxiety":
            tags.extend(["calming", "soothing"])
        elif medical_context == "post_surgery":
            tags.extend(["soothing", "gentle"])
        elif medical_context == "pain":
            tags.extend(["distracting", "calming"])
        elif medical_context == "nausea":
            tags.extend(["gentle", "calming"])
        elif medical_context == "insomnia":
            tags.extend(["sleep", "calming"])
        elif medical_context == "agitation":
            tags.extend(["calming", "peaceful"])

        # Activity-based tags
        activity = patient_state.activity_level.value
        if activity == "sleeping":
            tags.extend(["sleep", "lullaby"])
        elif activity in ["resting", "quiet"]:
            tags.extend(["calming", "gentle"])
        elif activity == "active":
            tags.extend(["energizing", "playful"])
        elif activity == "vigorous":
            tags.extend(["energizing", "upbeat"])

        return list(set(tags))  # Remove duplicates


# Singleton instance
_music_therapist_agent: Optional[MusicTherapistAgent] = None


def get_music_therapist_agent(
    vertex_service: Optional[VertexAIService] = None,
    music_service: Optional[MusicService] = None
) -> MusicTherapistAgent:
    """Get or create singleton MusicTherapistAgent instance.

    Args:
        vertex_service: Optional VertexAIService instance
        music_service: Optional MusicService instance

    Returns:
        MusicTherapistAgent singleton instance
    """
    global _music_therapist_agent
    if _music_therapist_agent is None:
        _music_therapist_agent = MusicTherapistAgent(vertex_service, music_service)
    return _music_therapist_agent


def reset_music_therapist_agent():
    """Reset the singleton instance (useful for testing)."""
    global _music_therapist_agent
    _music_therapist_agent = None
