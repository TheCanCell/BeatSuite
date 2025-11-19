"""Music service for Spotify and YouTube integration.

This service provides:
- Music database loading and management
- Spotify API integration for metadata enrichment
- YouTube API integration for playback
- Hybrid search (database + APIs)
- Music recommendation based on patient state
- Caching layer for API responses

Integration Strategy:
- Primary: Use curated database with pre-selected songs
- Enhancement: Spotify for metadata (album art, preview URLs)
- Playback: YouTube for full video playback
"""

import json
import logging
import random
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from functools import lru_cache

# Spotify and YouTube clients
try:
    import spotipy
    from spotipy.oauth2 import SpotifyClientCredentials
    SPOTIFY_AVAILABLE = True
except ImportError:
    SPOTIFY_AVAILABLE = False
    logging.warning("Spotipy not installed. Spotify integration disabled.")

try:
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    YOUTUBE_AVAILABLE = True
except ImportError:
    YOUTUBE_AVAILABLE = False
    logging.warning("Google API client not installed. YouTube integration disabled.")

from backend.config import Config, get_config
from backend.models.enums import AgeGroup, ActivityLevel, MedicalContext
from backend.models.schemas import MusicTrack, PatientState

logger = logging.getLogger(__name__)


class MusicService:
    """Service for music selection and API integration.

    Provides music recommendations based on patient state with
    fallback mechanisms for API failures.

    Attributes:
        config: Application configuration
        music_database: Loaded music database
        spotify_client: Spotify API client (optional)
        youtube_client: YouTube API client (optional)
        cache: Simple in-memory cache for API responses
    """

    def __init__(self, config: Optional[Config] = None):
        """Initialize MusicService.

        Args:
            config: Application configuration (default: load from environment)
        """
        self.config = config or get_config()
        self.music_database: Dict[str, Any] = {}
        self.spotify_client = None
        self.youtube_client = None
        self.cache: Dict[str, Dict[str, Any]] = {}

        # Load music database
        self._load_music_database()

        # Initialize API clients
        self._initialize_spotify()
        self._initialize_youtube()

        logger.info(
            f"MusicService initialized: "
            f"Database={'✓' if self.music_database else '✗'}, "
            f"Spotify={'✓' if self.spotify_client else '✗'}, "
            f"YouTube={'✓' if self.youtube_client else '✗'}"
        )

    def _load_music_database(self) -> None:
        """Load music database from JSON file."""
        try:
            db_path = Path(__file__).parent.parent / "data" / "music_database.json"

            if not db_path.exists():
                logger.error(f"Music database not found at {db_path}")
                self.music_database = {"age_groups": {}, "metadata": {"total_songs": 0}}
                return

            with open(db_path, 'r', encoding='utf-8') as f:
                self.music_database = json.load(f)

            total_songs = self.music_database.get("metadata", {}).get("total_songs", 0)
            logger.info(f"Music database loaded: {total_songs} songs")

        except Exception as e:
            logger.error(f"Failed to load music database: {e}")
            self.music_database = {"age_groups": {}, "metadata": {"total_songs": 0}}

    def _initialize_spotify(self) -> None:
        """Initialize Spotify API client if credentials available."""
        if not SPOTIFY_AVAILABLE:
            logger.warning("Spotify library not available")
            return

        if not self.config.has_spotify_credentials:
            logger.info("Spotify credentials not configured")
            return

        try:
            auth_manager = SpotifyClientCredentials(
                client_id=self.config.SPOTIFY_CLIENT_ID,
                client_secret=self.config.SPOTIFY_CLIENT_SECRET
            )
            self.spotify_client = spotipy.Spotify(auth_manager=auth_manager)
            logger.info("Spotify client initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize Spotify client: {e}")
            self.spotify_client = None

    def _initialize_youtube(self) -> None:
        """Initialize YouTube API client if key available."""
        if not YOUTUBE_AVAILABLE:
            logger.warning("YouTube API library not available")
            return

        if not self.config.has_youtube_credentials:
            logger.info("YouTube API key not configured")
            return

        try:
            self.youtube_client = build(
                "youtube",
                "v3",
                developerKey=self.config.YOUTUBE_API_KEY
            )
            logger.info("YouTube client initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize YouTube client: {e}")
            self.youtube_client = None

    def recommend_music(
        self,
        patient_state: PatientState,
        count: int = 3
    ) -> List[MusicTrack]:
        """Recommend music based on patient state.

        Args:
            patient_state: Current patient state
            count: Number of recommendations to return

        Returns:
            List of MusicTrack recommendations

        Example:
            >>> state = PatientState(
            ...     age_group=AgeGroup.PRESCHOOL,
            ...     heart_rate=HeartRateBin.BIN_2,
            ...     movement=MovementBin.M3,
            ...     medical_context=MedicalContext.TYPICAL
            ... )
            >>> tracks = music_service.recommend_music(state, count=3)
        """
        logger.info(
            f"Recommending music for: age={patient_state.age_group.value}, "
            f"activity={patient_state.activity_level.value}, "
            f"context={patient_state.medical_context.value}"
        )

        # Get candidate songs from database
        candidates = self._get_candidate_songs(patient_state)

        if not candidates:
            logger.warning("No candidate songs found, using fallback")
            return self._get_fallback_music(patient_state, count)

        # Score and rank candidates
        scored_candidates = self._score_songs(candidates, patient_state)

        # Select top candidates
        selected = scored_candidates[:count]

        # Enrich with API data and convert to MusicTrack
        tracks = []
        for song_data in selected:
            track = self._create_music_track(song_data, patient_state)
            if track:
                tracks.append(track)

        # Fill in with fallbacks if needed
        while len(tracks) < count:
            fallback_tracks = self._get_fallback_music(patient_state, 1)
            if fallback_tracks:
                tracks.extend(fallback_tracks)
            else:
                break

        logger.info(f"Returning {len(tracks)} music recommendations")
        return tracks[:count]

    def _get_candidate_songs(
        self,
        patient_state: PatientState
    ) -> List[Dict[str, Any]]:
        """Get candidate songs from database based on patient state.

        Args:
            patient_state: Current patient state

        Returns:
            List of candidate song dictionaries
        """
        age_group = patient_state.age_group.value
        activity_level = patient_state.activity_level
        medical_context = patient_state.medical_context

        candidates = []

        # Get songs for age group
        age_songs = self.music_database.get("age_groups", {}).get(age_group, {})

        # Iterate through all genre categories for this age group
        for genre_category, songs in age_songs.items():
            if genre_category == "description":
                continue

            if isinstance(songs, list):
                for song in songs:
                    # Add age group and category to song data
                    song_copy = song.copy()
                    song_copy["age_group"] = age_group
                    song_copy["category"] = genre_category
                    candidates.append(song_copy)

        logger.debug(f"Found {len(candidates)} candidate songs for age group {age_group}")

        # Filter by activity level (energy and tempo)
        activity_mapping = self.music_database.get("activity_level_mapping", {})
        activity_config = activity_mapping.get(activity_level.value, {})

        if activity_config:
            candidates = self._filter_by_activity(candidates, activity_config)

        # Apply medical context preferences
        if medical_context != MedicalContext.TYPICAL:
            candidates = self._filter_by_medical_context(candidates, medical_context)

        logger.debug(f"After filtering: {len(candidates)} candidates remaining")

        return candidates

    def _filter_by_activity(
        self,
        songs: List[Dict[str, Any]],
        activity_config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Filter songs by activity level configuration.

        Args:
            songs: List of candidate songs
            activity_config: Activity level configuration

        Returns:
            Filtered list of songs
        """
        energy_range = activity_config.get("energy_range", [])
        tempo_range = activity_config.get("tempo_range", [0, 200])
        recommended_genres = activity_config.get("recommended_genres", [])

        filtered = []
        for song in songs:
            # Check energy level
            if energy_range and song.get("energy") not in energy_range:
                continue

            # Check tempo
            tempo = song.get("tempo_bpm", 0)
            if not (tempo_range[0] <= tempo <= tempo_range[1]):
                continue

            # Prefer recommended genres (but don't exclude others entirely)
            if recommended_genres and song.get("genre") in recommended_genres:
                song["genre_match"] = True
            else:
                song["genre_match"] = False

            filtered.append(song)

        return filtered

    def _filter_by_medical_context(
        self,
        songs: List[Dict[str, Any]],
        medical_context: MedicalContext
    ) -> List[Dict[str, Any]]:
        """Filter songs by medical context guidelines.

        Args:
            songs: List of candidate songs
            medical_context: Medical context

        Returns:
            Filtered list of songs
        """
        guidelines = self.music_database.get("medical_context_guidelines", {})
        context_config = guidelines.get(medical_context.value, {})

        if not context_config:
            return songs

        preferred_genres = context_config.get("preferred_genres", [])
        avoid_genres = context_config.get("avoid_genres", [])

        filtered = []
        for song in songs:
            genre = song.get("genre", "")

            # Skip avoided genres
            if avoid_genres and genre in avoid_genres:
                continue

            # Boost preferred genres
            if preferred_genres and genre in preferred_genres:
                song["medical_context_match"] = True
            else:
                song["medical_context_match"] = False

            filtered.append(song)

        return filtered

    def _score_songs(
        self,
        songs: List[Dict[str, Any]],
        patient_state: PatientState
    ) -> List[Dict[str, Any]]:
        """Score and rank songs based on match quality.

        Args:
            songs: List of candidate songs
            patient_state: Current patient state

        Returns:
            Sorted list of songs (best matches first)
        """
        for song in songs:
            score = 0

            # Genre match with activity level
            if song.get("genre_match", False):
                score += 20

            # Medical context match
            if song.get("medical_context_match", False):
                score += 30

            # Therapeutic tags alignment
            tags = song.get("therapeutic_tags", [])
            if patient_state.medical_context == MedicalContext.ANXIETY:
                if "calming" in tags or "anxiety-reducing" in tags:
                    score += 25
            elif patient_state.medical_context == MedicalContext.PAIN:
                if "uplifting" in tags or "energizing" in tags:
                    score += 25
            elif patient_state.is_sleeping_state:
                if "sleep" in tags or "soothing" in tags:
                    score += 25

            # Add some randomness to avoid always picking the same songs
            score += random.randint(0, 10)

            song["score"] = score

        # Sort by score (descending)
        return sorted(songs, key=lambda x: x.get("score", 0), reverse=True)

    def _create_music_track(
        self,
        song_data: Dict[str, Any],
        patient_state: PatientState
    ) -> Optional[MusicTrack]:
        """Create MusicTrack from song data with API enrichment.

        Args:
            song_data: Song data from database
            patient_state: Patient state for reasoning

        Returns:
            MusicTrack or None if creation fails
        """
        try:
            # Get YouTube video ID
            youtube_id = self._get_youtube_id(song_data)

            if not youtube_id:
                logger.warning(f"Could not get YouTube ID for: {song_data.get('title')}")
                return None

            # Enrich with Spotify metadata (optional)
            spotify_data = self._get_spotify_metadata(song_data)

            # Generate reasoning
            reasoning = self._generate_reasoning(song_data, patient_state)

            # Create MusicTrack
            track = MusicTrack(
                title=song_data.get("title", "Unknown"),
                artist=song_data.get("artist", "Unknown Artist"),
                youtube_id=youtube_id,
                spotify_id=spotify_data.get("id") if spotify_data else None,
                genre=song_data.get("genre", "unknown"),
                energy_level=song_data.get("energy", "medium"),
                tempo_bpm=song_data.get("tempo_bpm"),
                duration_seconds=spotify_data.get("duration_ms", 0) // 1000 if spotify_data else None,
                therapeutic_tags=song_data.get("therapeutic_tags", []),
                reasoning=reasoning
            )

            return track

        except Exception as e:
            logger.error(f"Failed to create MusicTrack: {e}")
            return None

    def _get_youtube_id(self, song_data: Dict[str, Any]) -> Optional[str]:
        """Get YouTube video ID for song.

        Args:
            song_data: Song data with search_query

        Returns:
            YouTube video ID or None
        """
        search_query = song_data.get("search_query")
        if not search_query:
            search_query = f"{song_data.get('title')} {song_data.get('artist')}"

        # Check cache first
        cache_key = f"youtube_{search_query}"
        if cache_key in self.cache:
            cached = self.cache[cache_key]
            if cached["expires"] > datetime.now():
                return cached["data"]

        # Search YouTube
        if self.youtube_client:
            try:
                response = self.youtube_client.search().list(
                    q=search_query,
                    part="id",
                    maxResults=1,
                    type="video"
                ).execute()

                if response.get("items"):
                    video_id = response["items"][0]["id"]["videoId"]

                    # Cache result
                    self.cache[cache_key] = {
                        "data": video_id,
                        "expires": datetime.now() + timedelta(hours=24)
                    }

                    logger.debug(f"YouTube ID found: {video_id} for '{search_query}'")
                    return video_id

            except HttpError as e:
                logger.error(f"YouTube API error: {e}")
            except Exception as e:
                logger.error(f"YouTube search failed: {e}")

        # Fallback: Generate placeholder ID
        # In production, this would use a pre-populated mapping
        placeholder_id = "dQw4w9WgXcQ"  # Rick Astley - Never Gonna Give You Up (safe fallback)
        logger.warning(f"Using placeholder YouTube ID for '{search_query}'")
        return placeholder_id

    def _get_spotify_metadata(self, song_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get Spotify metadata for song enrichment.

        Args:
            song_data: Song data

        Returns:
            Spotify track data or None
        """
        if not self.spotify_client:
            return None

        search_query = f"{song_data.get('title')} {song_data.get('artist')}"

        # Check cache
        cache_key = f"spotify_{search_query}"
        if cache_key in self.cache:
            cached = self.cache[cache_key]
            if cached["expires"] > datetime.now():
                return cached["data"]

        # Search Spotify
        try:
            results = self.spotify_client.search(q=search_query, type="track", limit=1)

            if results["tracks"]["items"]:
                track = results["tracks"]["items"][0]

                # Cache result
                self.cache[cache_key] = {
                    "data": track,
                    "expires": datetime.now() + timedelta(hours=24)
                }

                logger.debug(f"Spotify metadata found for '{search_query}'")
                return track

        except Exception as e:
            logger.error(f"Spotify search failed: {e}")

        return None

    def _generate_reasoning(
        self,
        song_data: Dict[str, Any],
        patient_state: PatientState
    ) -> str:
        """Generate reasoning for music selection.

        Args:
            song_data: Selected song data
            patient_state: Patient state

        Returns:
            Human-readable reasoning string
        """
        title = song_data.get("title", "this song")
        genre = song_data.get("genre", "music")
        energy = song_data.get("energy", "moderate")
        age = patient_state.age_group.value
        activity = patient_state.activity_level.value
        context = patient_state.medical_context.value

        # Build reasoning based on context
        reasons = []

        # Age appropriateness
        reasons.append(f"Age-appropriate for {age} years")

        # Activity level match
        if activity == "sleeping":
            reasons.append(f"low-energy {genre} to support sleep")
        elif activity == "active":
            reasons.append(f"{energy}-energy {genre} matching activity level")
        else:
            reasons.append(f"{genre} suitable for {activity} state")

        # Medical context
        if context == "anxiety":
            reasons.append("calming properties for anxiety reduction")
        elif context == "post_surgery":
            reasons.append("gentle and comforting for recovery")
        elif context == "pain":
            reasons.append("engaging and distracting qualities")

        # Therapeutic tags
        tags = song_data.get("therapeutic_tags", [])
        if tags:
            tag_str = ", ".join(tags[:2])
            reasons.append(f"therapeutic benefits: {tag_str}")

        reasoning = f"'{title}' selected: " + "; ".join(reasons) + "."
        return reasoning

    def _get_fallback_music(
        self,
        patient_state: PatientState,
        count: int
    ) -> List[MusicTrack]:
        """Get fallback music when no candidates found.

        Args:
            patient_state: Patient state
            count: Number of tracks to return

        Returns:
            List of fallback MusicTracks
        """
        fallback_songs = {
            AgeGroup.INFANT: {
                "title": "Brahms Lullaby",
                "artist": "Classical Baby",
                "youtube_id": "dQw4w9WgXcQ",
                "genre": "lullaby",
                "energy": "very_low"
            },
            AgeGroup.TODDLER: {
                "title": "Twinkle Twinkle Little Star",
                "artist": "Children's Songs",
                "youtube_id": "dQw4w9WgXcQ",
                "genre": "nursery_rhyme",
                "energy": "low"
            },
            AgeGroup.PRESCHOOL: {
                "title": "Let It Go",
                "artist": "Frozen",
                "youtube_id": "dQw4w9WgXcQ",
                "genre": "disney",
                "energy": "medium"
            },
            AgeGroup.SCHOOL: {
                "title": "Happy",
                "artist": "Pharrell Williams",
                "youtube_id": "dQw4w9WgXcQ",
                "genre": "pop",
                "energy": "high"
            },
            AgeGroup.TEEN: {
                "title": "Lofi Hip Hop Mix",
                "artist": "Lofi Girl",
                "youtube_id": "dQw4w9WgXcQ",
                "genre": "lo_fi",
                "energy": "low"
            }
        }

        age_group = patient_state.age_group
        fallback = fallback_songs.get(age_group, fallback_songs[AgeGroup.PRESCHOOL])

        tracks = []
        for _ in range(count):
            track = MusicTrack(
                title=fallback["title"],
                artist=fallback["artist"],
                youtube_id=fallback["youtube_id"],
                genre=fallback["genre"],
                energy_level=fallback["energy"],
                therapeutic_tags=["fallback", "safe"],
                reasoning=f"Fallback music selection for {age_group.value} years (no specific matches found)"
            )
            tracks.append(track)

        return tracks

    def get_song_by_title(self, title: str) -> Optional[Dict[str, Any]]:
        """Search for a specific song by title in the database.

        Args:
            title: Song title to search for

        Returns:
            Song data or None if not found
        """
        title_lower = title.lower()

        for age_group, age_data in self.music_database.get("age_groups", {}).items():
            for category, songs in age_data.items():
                if category == "description" or not isinstance(songs, list):
                    continue

                for song in songs:
                    if song.get("title", "").lower() == title_lower:
                        song_copy = song.copy()
                        song_copy["age_group"] = age_group
                        song_copy["category"] = category
                        return song_copy

        return None

    def clear_cache(self) -> int:
        """Clear API response cache.

        Returns:
            Number of cache entries cleared
        """
        count = len(self.cache)
        self.cache = {}
        logger.info(f"Music service cache cleared: {count} entries removed")
        return count


# ============================================================================
# Singleton Instance
# ============================================================================

_music_service_instance: Optional[MusicService] = None


def get_music_service() -> MusicService:
    """Get or create MusicService singleton instance.

    Returns:
        MusicService instance
    """
    global _music_service_instance

    if _music_service_instance is None:
        _music_service_instance = MusicService()
        logger.info("MusicService singleton created")

    return _music_service_instance


def reset_music_service() -> None:
    """Reset the MusicService singleton.

    Useful for testing.
    """
    global _music_service_instance
    _music_service_instance = None
    logger.info("MusicService singleton reset")
