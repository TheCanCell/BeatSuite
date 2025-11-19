from __future__ import annotations

import asyncio
import json
import logging
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Deque, Dict, List, Optional

try:  # pragma: no cover - prisma optional during docs review
    from prisma import Prisma
    from prisma.errors import PrismaError
except ModuleNotFoundError:  # pragma: no cover
    Prisma = None  # type: ignore

    class PrismaError(Exception):
        ...

from ..schemas import (
    EnvironmentScene,
    NurseNotePayload,
    OverrideAction,
    OverridePayload,
    PatientProfile,
    Recommendation,
    SensorPayload,
)

logger = logging.getLogger(__name__)


@dataclass
class MemoryPatientState:
    profile: PatientProfile
    sensors: Deque[SensorPayload] = field(default_factory=lambda: deque(maxlen=256))
    notes: Deque[NurseNotePayload] = field(default_factory=lambda: deque(maxlen=128))
    overrides: List[OverridePayload] = field(default_factory=list)
    recommendations: Deque[Recommendation] = field(default_factory=lambda: deque(maxlen=32))
    environment_scene: Optional[EnvironmentScene] = None


class StateRepository:
    """Persist Beat Suite state via Prisma with graceful fallback to memory."""

    def __init__(self) -> None:
        self.db: Optional[Prisma] = Prisma() if Prisma else None
        self.connected = False
        self._patients: Dict[str, MemoryPatientState] = {}
        self._lock = asyncio.Lock()

    async def connect(self) -> None:
        if not self.db:
            logger.warning("Prisma client not available, using in-memory store.")
            return
        try:
            await self.db.connect()
            self.connected = True
            logger.info("Connected to Prisma-backed database.")
        except PrismaError as exc:
            logger.error("Failed to connect to Prisma: %s", exc)
            self.connected = False

    async def disconnect(self) -> None:
        if self.db and self.connected:
            await self.db.disconnect()
            self.connected = False

    def _encode_genres(self, genres: List[str]) -> str:
        return json.dumps(genres)

    async def upsert_patient(self, profile: PatientProfile) -> None:
        if self.connected and self.db:
            await self.db.patient.upsert(
                where={"mrn": profile.mrn},
                data={
                    "create": {
                        "mrn": profile.mrn,
                        "name": profile.name,
                        "preferredGenres": self._encode_genres(profile.preferred_genres),
                        "photoSensitive": profile.photo_sensitive,
                        "notes": profile.notes,
                    },
                    "update": {
                        "name": profile.name,
                        "preferredGenres": self._encode_genres(profile.preferred_genres),
                        "photoSensitive": profile.photo_sensitive,
                        "notes": profile.notes,
                    },
                },
            )
            return
        async with self._lock:
            self._patients.setdefault(profile.mrn, MemoryPatientState(profile=profile)).profile = profile

    async def _ensure_memory_patient(self, mrn: str) -> MemoryPatientState:
        async with self._lock:
            if mrn not in self._patients:
                self._patients[mrn] = MemoryPatientState(
                    profile=PatientProfile(mrn=mrn, name="Unknown", preferred_genres=[])
                )
            return self._patients[mrn]

    async def record_sensor(self, payload: SensorPayload) -> None:
        if self.connected and self.db:
            patient = await self.db.patient.upsert(
                where={"mrn": payload.patient_mrn},
                data={
                    "create": {"mrn": payload.patient_mrn, "name": payload.patient_mrn},
                    "update": {},
                },
            )
            await self.db.sensorsnapshot.create(
                data={
                    "patientId": patient.id,
                    "heartRate": payload.heart_rate,
                    "hrvRmssd": payload.hrv_rmssd,
                    "movementIndex": payload.movement_index,
                    "spo2": payload.spo2,
                    "skinTemp": payload.skin_temp,
                    "createdAt": payload.recorded_at,
                }
            )
            return
        patient = await self._ensure_memory_patient(payload.patient_mrn)
        patient.sensors.append(payload)

    async def record_note(self, payload: NurseNotePayload) -> None:
        if self.connected and self.db:
            patient = await self.db.patient.upsert(
                where={"mrn": payload.patient_mrn},
                data={
                    "create": {"mrn": payload.patient_mrn, "name": payload.patient_mrn},
                    "update": {},
                },
            )
            await self.db.nursenote.create(
                data={
                    "patientId": patient.id,
                    "painScore": payload.pain_score,
                    "rassScore": payload.rass_score,
                    "comfortScore": payload.comfort_score,
                    "sleepQuality": payload.sleep_quality,
                    "medicationNote": payload.medication_note,
                    "tag": payload.tag,
                    "createdAt": payload.recorded_at,
                }
            )
            return
        patient = await self._ensure_memory_patient(payload.patient_mrn)
        patient.notes.append(payload)

    async def add_override(self, payload: OverridePayload) -> None:
        if self.connected and self.db:
            patient = await self.db.patient.upsert(
                where={"mrn": payload.patient_mrn},
                data={
                    "create": {"mrn": payload.patient_mrn, "name": payload.patient_mrn},
                    "update": {},
                },
            )
            await self.db.overridecommand.create(
                data={
                    "patientId": patient.id,
                    "reason": payload.reason,
                    "action": payload.action.value,
                    "durationMins": payload.duration_minutes,
                    "expiresAt": payload.requested_at + timedelta(minutes=payload.duration_minutes),
                }
            )
            return
        patient = await self._ensure_memory_patient(payload.patient_mrn)
        patient.overrides.append(payload)

    async def resolve_overrides(self, mrn: str) -> List[OverridePayload]:
        if self.connected and self.db:
            patient = await self.db.patient.find_unique(where={"mrn": mrn})
            if not patient:
                return []
            overrides = await self.db.overridecommand.find_many(
                where={"patientId": patient.id, "expiresAt": {"gt": datetime.utcnow()}, "active": True},
                order={"createdAt": "desc"},
            )
            return [
                OverridePayload(
                    patient_mrn=mrn,
                    reason=o.reason,
                    action=OverrideAction(o.action),
                    duration_minutes=o.durationMins,
                    requested_at=o.createdAt,
                )
                for o in overrides
            ]
        patient = await self._ensure_memory_patient(mrn)
        now = datetime.utcnow()
        patient.overrides = [
            ov
            for ov in patient.overrides
            if ov.requested_at + timedelta(minutes=ov.duration_minutes) > now
        ]
        return patient.overrides

    async def log_scene(self, mrn: str, scene: EnvironmentScene, summary: str, confidence: float) -> Recommendation:
        recommendation = Recommendation(
            patient_mrn=mrn,
            summary=summary,
            light_scene=scene.light_scene,
            music_preset=scene.music_preset,
            confidence=confidence,
            generated_at=datetime.utcnow(),
        )
        if self.connected and self.db:
            patient = await self.db.patient.upsert(
                where={"mrn": mrn},
                data={
                    "create": {"mrn": mrn, "name": mrn},
                    "update": {},
                },
            )
            await self.db.environmentlog.create(
                data={
                    "patientId": patient.id,
                    "lightScene": scene.light_scene,
                    "musicPreset": scene.music_preset,
                    "volume": scene.volume,
                    "brightness": scene.brightness,
                    "colorTemp": scene.color_temp,
                }
            )
            await self.db.recommendation.create(
                data={
                    "patientId": patient.id,
                    "summary": summary,
                    "lightScene": scene.light_scene,
                    "musicPreset": scene.music_preset,
                    "confidence": confidence,
                }
            )
        patient_state = await self._ensure_memory_patient(mrn)
        patient_state.environment_scene = scene
        patient_state.recommendations.append(recommendation)
        return recommendation

    async def latest_sensor(self, mrn: str) -> Optional[SensorPayload]:
        if self.connected and self.db:
            patient = await self.db.patient.find_unique(where={"mrn": mrn})
            if not patient:
                return None
            snapshot = await self.db.sensorsnapshot.find_first(
                where={"patientId": patient.id},
                order={"createdAt": "desc"},
            )
            if not snapshot:
                return None
            return SensorPayload(
                patient_mrn=mrn,
                heart_rate=snapshot.heartRate,
                hrv_rmssd=snapshot.hrvRmssd,
                movement_index=snapshot.movementIndex,
                spo2=snapshot.spo2,
                skin_temp=snapshot.skinTemp,
                recorded_at=snapshot.createdAt,
            )
        patient = await self._ensure_memory_patient(mrn)
        return patient.sensors[-1] if patient.sensors else None

    async def latest_note(self, mrn: str) -> Optional[NurseNotePayload]:
        if self.connected and self.db:
            patient = await self.db.patient.find_unique(where={"mrn": mrn})
            if not patient:
                return None
            note = await self.db.nursenote.find_first(
                where={"patientId": patient.id},
                order={"createdAt": "desc"},
            )
            if not note:
                return None
            return NurseNotePayload(
                patient_mrn=mrn,
                pain_score=note.painScore,
                rass_score=note.rassScore,
                comfort_score=note.comfortScore,
                sleep_quality=note.sleepQuality,
                medication_note=note.medicationNote,
                tag=note.tag,
                recorded_at=note.createdAt,
            )
        patient = await self._ensure_memory_patient(mrn)
        return patient.notes[-1] if patient.notes else None

    async def recent_recommendations(self, mrn: str) -> List[Recommendation]:
        if self.connected and self.db:
            patient = await self.db.patient.find_unique(where={"mrn": mrn})
            if not patient:
                return []
            recs = await self.db.recommendation.find_many(
                where={"patientId": patient.id},
                order={"createdAt": "desc"},
                take=10,
            )
            return [
                Recommendation(
                    patient_mrn=mrn,
                    summary=rec.summary,
                    light_scene=rec.lightScene,
                    music_preset=rec.musicPreset,
                    confidence=rec.confidence,
                    generated_at=rec.createdAt,
                )
                for rec in recs
            ]
        patient = await self._ensure_memory_patient(mrn)
        return list(patient.recommendations)

    async def list_patients(self) -> List[str]:
        if self.connected and self.db:
            patients = await self.db.patient.find_many()
            return [p.mrn for p in patients]
        async with self._lock:
            return list(self._patients.keys())
