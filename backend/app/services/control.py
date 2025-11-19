from __future__ import annotations

import asyncio
import contextlib
import logging
from datetime import datetime, timedelta
from typing import List, Optional

from ..config import get_settings
from ..schemas import (
    ControlLoopResponse,
    EnvironmentScene,
    NurseNotePayload,
    OverrideAction,
    OverridePayload,
    RecommendationResponse,
    SensorPayload,
)
from .google_agent import GoogleAgentClient
from .lang import LangChainPlanner
from .state import StateRepository

logger = logging.getLogger(__name__)


class ControlEngine:
    def __init__(self, repository: StateRepository) -> None:
        self.repository = repository
        self.settings = get_settings()
        self.planner = LangChainPlanner.default()
        self.google_agent = GoogleAgentClient(
            project=self.settings.google_agent_project,
            location=self.settings.google_agent_location,
            agent_id=self.settings.google_agent_id,
        )
        self._task: Optional[asyncio.Task] = None
        self._running = False

    async def start(self) -> None:
        if self._task:
            return
        self._running = True
        self._task = asyncio.create_task(self._loop())

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._task
            self._task = None

    async def _loop(self) -> None:
        while self._running:
            try:
                await self.tick()
            except Exception as exc:  # pragma: no cover - background guard
                logger.exception("Control loop failure: %s", exc)
            await asyncio.sleep(self.settings.control_interval_seconds)

    async def tick(self) -> List[ControlLoopResponse]:
        responses: List[ControlLoopResponse] = []
        for mrn in await self.repository.list_patients():
            response = await self.evaluate_patient(mrn)
            if response:
                responses.append(response)
        return responses

    async def evaluate_patient(self, mrn: str) -> Optional[ControlLoopResponse]:
        sensor = await self.repository.latest_sensor(mrn)
        note = await self.repository.latest_note(mrn)
        overrides = await self.repository.resolve_overrides(mrn)
        if not sensor and not note:
            return None

        override_note = self._summarize_overrides(overrides)
        if overrides and overrides[0].action == OverrideAction.pause:
            logger.info("Patient %s paused via override", mrn)
            return ControlLoopResponse(
                patient_mrn=mrn,
                new_scene=self._default_scene(),
                overrides_active=True,
                reason="Manual pause",
            )

        scene = self._derive_scene(sensor, note, overrides)
        metrics = self._build_metrics(sensor, note)
        summary = await self.planner.describe_scene(metrics=metrics, overrides=override_note)
        confidence = await self.google_agent.score_environment(metrics)
        recommendation = await self.repository.log_scene(mrn, scene, summary, confidence)
        return ControlLoopResponse(
            patient_mrn=mrn,
            new_scene=scene,
            overrides_active=bool(overrides),
            reason=recommendation.summary,
        )

    def _derive_scene(
        self,
        sensor: Optional[SensorPayload],
        note: Optional[NurseNotePayload],
        overrides: List[OverridePayload],
    ) -> EnvironmentScene:
        now = datetime.utcnow()
        hour = now.hour
        pain = note.pain_score if note else None
        hr = sensor.heart_rate if sensor and sensor.heart_rate else 72
        movement = sensor.movement_index if sensor and sensor.movement_index else 0

        if overrides:
            custom = overrides[0].custom_scene
            if custom:
                return EnvironmentScene(
                    light_scene=custom,
                    brightness=0.3,
                    color_temp=2800,
                    music_preset="custom",
                    volume=0.25,
                    narrative="Manual override scene applied",
                )

        if hour >= 22 or hour <= 6:
            base = EnvironmentScene(
                light_scene="night",
                brightness=0.05,
                color_temp=2400,
                music_preset="slow-ambient",
                volume=0.18,
                narrative="Circadian night routine",
            )
        elif hour <= 11:
            base = EnvironmentScene(
                light_scene="morning",
                brightness=0.6,
                color_temp=4200,
                music_preset="gentle-piano",
                volume=0.22,
                narrative="Morning activation",
            )
        else:
            base = EnvironmentScene(
                light_scene="day-calming",
                brightness=0.4,
                color_temp=3600,
                music_preset="lofi-acoustic",
                volume=0.2,
                narrative="Daytime calm",
            )

        if pain and pain >= 7:
            base.brightness = min(base.brightness, 0.25)
            base.music_preset = "analgesic-drones"
            base.volume = 0.15
            base.narrative = "High pain relief sequence"
        elif hr > 100 or movement > 0.7:
            base.light_scene = "soothe"
            base.brightness = 0.2
            base.music_preset = "breathing-guidance"
            base.narrative = "Detected agitation"
        elif note and note.sleep_quality and "poor" in note.sleep_quality.lower():
            base.light_scene = "deep-restorative"
            base.brightness = 0.1
            base.music_preset = "delta-waves"

        return base

    def _build_metrics(
        self,
        sensor: Optional[SensorPayload],
        note: Optional[NurseNotePayload],
    ) -> dict:
        return {
            "heart_rate": sensor.heart_rate if sensor else None,
            "hrv_rmssd": sensor.hrv_rmssd if sensor else None,
            "movement_index": sensor.movement_index if sensor else None,
            "pain_score": note.pain_score if note else None,
            "comfort_score": note.comfort_score if note else None,
            "sleep_quality": note.sleep_quality if note else None,
        }

    def _summarize_overrides(self, overrides: List[OverridePayload]) -> List[str]:
        summaries = []
        for override in overrides:
            expires = override.requested_at + timedelta(minutes=override.duration_minutes)
            summaries.append(f"{override.action.value} until {expires:%H:%M}")
        return summaries

    def _default_scene(self) -> EnvironmentScene:
        return EnvironmentScene(
            light_scene="idle",
            brightness=0.3,
            color_temp=3200,
            music_preset="silence",
            volume=0.0,
            narrative="System paused",
        )

    async def recent_recommendations(self, mrn: str) -> RecommendationResponse:
        recs = await self.repository.recent_recommendations(mrn)
        return RecommendationResponse(recommendations=recs)
