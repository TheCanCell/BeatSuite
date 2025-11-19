from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class PatientProfile(BaseModel):
    mrn: str = Field(..., description="Medical record number")
    name: str
    preferred_genres: List[str] = Field(default_factory=list)
    photo_sensitive: bool = False
    notes: Optional[str] = None


class SensorPayload(BaseModel):
    patient_mrn: str
    heart_rate: Optional[float] = Field(None, ge=0)
    hrv_rmssd: Optional[float] = Field(None, ge=0)
    movement_index: Optional[float] = Field(None, ge=0)
    spo2: Optional[float] = Field(None, ge=0, le=100)
    skin_temp: Optional[float]
    recorded_at: datetime = Field(default_factory=datetime.utcnow)


class NurseNotePayload(BaseModel):
    patient_mrn: str
    pain_score: Optional[int] = Field(None, ge=0, le=10)
    rass_score: Optional[int] = Field(None, ge=-5, le=4)
    comfort_score: Optional[int] = Field(None, ge=1, le=5)
    sleep_quality: Optional[str] = None
    medication_note: Optional[str] = None
    tag: Optional[str] = None
    recorded_at: datetime = Field(default_factory=datetime.utcnow)


class OverrideAction(str, Enum):
    pause = "pause"
    set_scene = "set_scene"
    resume = "resume"


class OverridePayload(BaseModel):
    patient_mrn: str
    reason: str
    action: OverrideAction
    duration_minutes: int = Field(30, ge=5, le=720)
    custom_scene: Optional[str] = None
    requested_at: datetime = Field(default_factory=datetime.utcnow)


class Recommendation(BaseModel):
    patient_mrn: str
    summary: str
    light_scene: str
    music_preset: str
    confidence: float
    generated_at: datetime


class RecommendationResponse(BaseModel):
    recommendations: List[Recommendation]


class EnvironmentScene(BaseModel):
    light_scene: str
    brightness: float = Field(ge=0, le=1)
    color_temp: int
    music_preset: str
    volume: float = Field(ge=0, le=1)
    narrative: str


class ControlLoopResponse(BaseModel):
    patient_mrn: str
    new_scene: EnvironmentScene
    overrides_active: bool
    reason: str


class PatientStateResponse(BaseModel):
    patient_mrn: str
    latest_sensor: Optional[SensorPayload] = None
    latest_note: Optional[NurseNotePayload] = None
    active_overrides: List[OverridePayload] = Field(default_factory=list)
    recent_recommendations: List[Recommendation] = Field(default_factory=list)
