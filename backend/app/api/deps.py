from fastapi import Request

from ..services.control import ControlEngine
from ..services.state import StateRepository


def get_repository(request: Request) -> StateRepository:
    return request.app.state.repository  # type: ignore[attr-defined]


def get_control_engine(request: Request) -> ControlEngine:
    return request.app.state.control_engine  # type: ignore[attr-defined]
