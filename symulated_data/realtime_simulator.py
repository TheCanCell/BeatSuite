"""
Run a realtime simulator + HTTP API.

Features:
- Background async generator producing samples for N patients at configured interval.
- In-memory queue of recent samples (latest N).
- Optional forwarding to external ingest endpoint.
- HTTP endpoints:
  - GET  /latest                 -> returns most recent samples (JSON)
  - POST /override               -> set override(s) (target_hr or offset) for mrn/date/start_sec/end_sec
  - POST /control                -> start/stop generator, set interval, patients, remote_target
  - POST /inject                 -> inject a single sample (immediately overwrite sample for mrn/time)
  - POST /clear_overrides        -> clear overrides
  - GET  /status                 -> simulator status
Run: uvicorn realtime_simulator:app --reload --port 9000
"""
from __future__ import annotations
import asyncio
import importlib.util
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime, date, timedelta

from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel
import aiohttp

# load your simulator module (works with or without .py extension)
BASE = Path(__file__).parent
SIM_CANDIDATES = [BASE / "symulated_pediatrics_data.py", BASE / "symulated_pediatrics_data"]
SIM_PATH = next((p for p in SIM_CANDIDATES if p.exists()), None)
if SIM_PATH is None:
    raise SystemExit("Simulator module not found. Ensure symulated_pediatrics_data.py exists in this folder.")

spec = importlib.util.spec_from_file_location("sim", str(SIM_PATH))
if spec is None or spec.loader is None:
    raise SystemExit("Failed to load simulator module.")
sim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)

app = FastAPI(title="Realtime Pediatric HR Simulator")

# ensure output folders exist for API usage
DATA_DIR = BASE / "getData"
DOCS_DIR = BASE / "docs"

@app.on_event("startup")
async def _ensure_dirs():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

# Runtime config/state
class SimulatorState:
    running: bool = False
    interval_seconds: int = 1
    patients: int = 1
    days: int = 1
    remote_target: Optional[str] = None  # optional POST target
    recent_max: int = 2000
    queue: List[Dict[str, Any]] = []
    overrides: List[Dict[str, Any]] = []  # same format as manip.overrides entries
    injects: List[Dict[str, Any]] = []    # immediate injected samples
    task: Optional[asyncio.Task] = None

state = SimulatorState()

# helper models
class OverrideItem(BaseModel):
    mrn: Optional[str] = None
    date: Optional[str] = None
    start_sec: Optional[int] = None
    end_sec: Optional[int] = None
    target_hr: Optional[int] = None
    offset: Optional[int] = None

class ControlReq(BaseModel):
    action: str  # start|stop|set
    interval_seconds: Optional[int] = None
    patients: Optional[int] = None
    remote_target: Optional[str] = None

class InjectReq(BaseModel):
    mrn: str
    date: Optional[str] = None  # YYYY-MM-DD (defaults today)
    sec_of_day: int
    heart_rate: int
    activity: Optional[str] = None
    age_group: Optional[str] = None
    age_years: Optional[float] = None

# small circular buffer append
def push_sample(sample: Dict[str, Any]) -> None:
    state.queue.append(sample)
    if len(state.queue) > state.recent_max:
        state.queue.pop(0)

# build patients config (simple sequential MRNs)
def build_patient_list(n: int):
    out = []
    for i in range(n):
        mrn = f"SIM{1000+i}"
        age_group, age = sim.pick_age_group()
        out.append({"mrn": mrn, "age_group": age_group, "age_years": age})
    return out

# async sender for remote forwarding
async def forward_sample(session: aiohttp.ClientSession, url: str, sample: Dict[str, Any]):
    try:
        async with session.post(url, json=sample, timeout=5) as resp:
            await resp.text()
    except Exception:
        # ignore network errors (could log)
        pass

# generator loop: produces continuous samples across patients
async def generator_loop():
    patients = build_patient_list(state.patients)
    # per-patient current time pointer (start today at 00:00)
    now_date = datetime.utcnow().date()
    pointers = {p["mrn"]: 0 for p in patients}  # sec_of_day pointer
    interval = state.interval_seconds
    session = None
    if state.remote_target:
        session = aiohttp.ClientSession()
    try:
        while state.running:
            start = asyncio.get_event_loop().time()
            # for each patient produce one sample at their pointer
            for p in patients:
                mrn = p["mrn"]
                sec = pointers[mrn]
                # choose activity using simulator helper choose_state_by_time
                dt = datetime.combine(now_date, datetime.min.time()) + timedelta(seconds=sec)
                weights = sim.choose_state_by_time(dt)
                act = sim.weighted_choice(weights)
                mapped_cat = "sleeping" if act == "sleep" else ("active" if act in ("running","play","walking") else "resting")
                hr_base = sim.sample_hr_for_group(p["age_group"], mapped_cat)

                # apply pain bump if act == 'pain' (sim module has pain behavior)
                if act == "pain":
                    hr_base += sim.random.randint(18, 40) if hasattr(sim, "random") else __import__("random").randint(18,40)

                # build manip dict from overrides
                manip = {
                    "offset": 0,
                    "scale": 1.0,
                    "spike_prob": 0.0,
                    "spike_magnitude": 0,
                    "spike_duration": 60,
                    "overrides": list(state.overrides),
                }

                hr = sim.apply_hr_manipulation(hr_base, sec, now_date.isoformat(), mrn, manip, None)
                hrv = sim.estimate_hrv(hr)
                movement = sim.sample_movement(act if act in sim.CATEGORIES else "resting")
                sample = {
                    "timestamp": datetime.utcnow().isoformat(),
                    "mrn": mrn,
                    "date": now_date.isoformat(),
                    "sec_of_day": sec,
                    "hhmmss": f"{sec//3600:02d}:{(sec%3600)//60:02d}:{sec%60:02d}",
                    "age_group": p["age_group"],
                    "age_years": p["age_years"],
                    "activity": act,
                    "activity_level": sim.ACTIVITY_VALUES.get(act, 0.0),
                    "heart_rate": int(hr),
                    "hrv_rmssd": float(hrv),
                    "movement_index": float(movement),
                }

                # apply immediate injects (matching mrn & sec) => overwrite
                for inj in list(state.injects):
                    if inj.get("mrn") == mrn and inj.get("sec_of_day") == sec and (inj.get("date") in (None, now_date.isoformat())):
                        sample["heart_rate"] = inj["heart_rate"]
                        if "activity" in inj and inj["activity"]:
                            sample["activity"] = inj["activity"]
                            sample["activity_level"] = sim.ACTIVITY_VALUES.get(inj["activity"], sample["activity_level"])

                push_sample(sample)
                # forward if configured
                if state.remote_target:
                    if session is None:
                        session = aiohttp.ClientSession()
                    asyncio.create_task(forward_sample(session, state.remote_target, sample))

                # advance pointer
                pointers[mrn] = (sec + interval) % (24*3600)

            # sleep until next iteration
            elapsed = asyncio.get_event_loop().time() - start
            wait = max(0, interval - elapsed)
            await asyncio.sleep(wait)
    finally:
        if session:
            await session.close()

# API endpoints
@app.post("/control")
async def control(req: ControlReq):
    if req.action == "start":
        if state.running:
            return {"status":"already_running"}
        state.interval_seconds = req.interval_seconds or state.interval_seconds
        state.patients = req.patients or state.patients
        state.remote_target = req.remote_target or state.remote_target
        state.running = True
        loop = asyncio.get_event_loop()
        state.task = loop.create_task(generator_loop())
        return {"status":"started"}
    if req.action == "stop":
        state.running = False
        if state.task:
            await asyncio.sleep(0)  # let loop notice flag
            state.task = None
        return {"status":"stopped"}
    if req.action == "set":
        if req.interval_seconds:
            state.interval_seconds = req.interval_seconds
        if req.patients:
            state.patients = req.patients
        if req.remote_target is not None:
            state.remote_target = req.remote_target
        return {"status":"updated"}
    raise HTTPException(status_code=400, detail="invalid action")

@app.post("/override")
async def add_override(items: List[OverrideItem]):
    for it in items:
        state.overrides.append(it.dict())
    return {"status":"overrides_added","count":len(items)}

@app.post("/clear_overrides")
async def clear_overrides():
    state.overrides.clear()
    return {"status":"cleared"}

@app.post("/inject")
async def inject_sample(req: InjectReq):
    inj = {
        "mrn": req.mrn,
        "date": req.date,
        "sec_of_day": int(req.sec_of_day),
        "heart_rate": int(req.heart_rate),
        "activity": req.activity,
    }
    # add to injects (short-lived) remove after 10s
    state.injects.append(inj)
    async def remove_later():
        await asyncio.sleep(10)
        try:
            state.injects.remove(inj)
        except ValueError:
            pass
    asyncio.create_task(remove_later())
    return {"status":"injected", "injection": inj}

@app.get("/latest")
async def latest(limit: int = 200):
    return {"samples": state.queue[-min(limit,len(state.queue)):], "count": len(state.queue)}

@app.get("/status")
async def status():
    return {
        "running": state.running,
        "interval_seconds": state.interval_seconds,
        "patients": state.patients,
        "remote_target": state.remote_target,
        "queue_size": len(state.queue),
        "overrides": len(state.overrides),
    }

@app.post("/clear_queue")
async def clear_queue():
    state.queue.clear()
    return {"status":"cleared"}

# convenience startup/shutdown
@app.on_event("shutdown")
async def _shutdown():
    state.running = False
    if state.task:
        state.task.cancel()
        state.task = None