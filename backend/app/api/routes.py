from fastapi import APIRouter, Depends, status

from ..schemas import (
    ControlLoopResponse,
    NurseNotePayload,
    OverridePayload,
    PatientProfile,
    PatientStateResponse,
    RecommendationResponse,
    SensorPayload,
)
from ..services.control import ControlEngine
from ..services.state import StateRepository
from .deps import get_control_engine, get_repository

router = APIRouter(prefix="/api")


@router.get("/health")
def healthcheck() -> dict:
    return {"status": "ok"}


@router.post("/patients", status_code=status.HTTP_201_CREATED)
async def register_patient(
    profile: PatientProfile, repository: StateRepository = Depends(get_repository)
) -> dict:
    await repository.upsert_patient(profile)
    return {"mrn": profile.mrn}


@router.post("/sensors", status_code=status.HTTP_202_ACCEPTED)
async def ingest_sensor(
    payload: SensorPayload,
    repository: StateRepository = Depends(get_repository),
    engine: ControlEngine = Depends(get_control_engine),
) -> dict:
    await repository.record_sensor(payload)
    response = await engine.evaluate_patient(payload.patient_mrn)
    if isinstance(response, ControlLoopResponse):
        return response.model_dump()
    return {"status": "queued"}


@router.post("/nurse-notes", status_code=status.HTTP_201_CREATED)
async def log_nurse_note(
    payload: NurseNotePayload,
    repository: StateRepository = Depends(get_repository),
    engine: ControlEngine = Depends(get_control_engine),
) -> dict:
    await repository.record_note(payload)
    response = await engine.evaluate_patient(payload.patient_mrn)
    if isinstance(response, ControlLoopResponse):
        return response.model_dump()
    return {"status": "queued"}


@router.post("/overrides", status_code=status.HTTP_201_CREATED)
async def create_override(
    payload: OverridePayload,
    repository: StateRepository = Depends(get_repository),
) -> dict:
    await repository.add_override(payload)
    return {"status": "accepted"}


@router.get("/patients/{mrn}/state", response_model=PatientStateResponse)
async def patient_state(
    mrn: str,
    repository: StateRepository = Depends(get_repository),
    engine: ControlEngine = Depends(get_control_engine),
) -> PatientStateResponse:
    sensor = await repository.latest_sensor(mrn)
    note = await repository.latest_note(mrn)
    overrides = await repository.resolve_overrides(mrn)
    recs = await engine.recent_recommendations(mrn)
    return PatientStateResponse(
        patient_mrn=mrn,
        latest_sensor=sensor,
        latest_note=note,
        active_overrides=overrides,
        recent_recommendations=recs.recommendations,
    )


@router.get("/patients/{mrn}/recommendations", response_model=RecommendationResponse)
async def get_recommendations(
    mrn: str, engine: ControlEngine = Depends(get_control_engine)
) -> RecommendationResponse:
    return await engine.recent_recommendations(mrn)
