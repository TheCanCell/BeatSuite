"""
Create one-day simulated Fitbit-like record from a user-specified schedule.

Example:
  python3 simulate_one_day.py --out one_day.json --mrn SIM2000 --age-group 2-5y --age-years 3.5 --interval 60
"""
from pathlib import Path
import importlib.util
import json
import argparse
import random
from datetime import date, datetime, timedelta, time as dtime
from typing import List, Dict, Optional

# locate existing simulator module (works with or without .py extension)
BASE = Path(__file__).parent
SIM_CANDIDATES = [BASE / "symulated_pediatrics_data.py", BASE / "symulated_pediatrics_data"]
SIM_PATH = next((p for p in SIM_CANDIDATES if p.exists()), None)
if SIM_PATH is None:
    raise SystemExit(f"Simulator not found at {SIM_CANDIDATES}")

spec = importlib.util.spec_from_file_location("sim", str(SIM_PATH))
if spec is None or spec.loader is None:
    raise SystemExit(f"Failed to load simulator module from {SIM_PATH}")
sim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)


def build_day_from_schedule(
    mrn: str,
    age_group: str,
    age_years: float,
    day_date: date,
    schedule: List[Dict],
    interval_seconds: int = 60,
    manip: Optional[Dict] = None,
) -> Dict:
    """
    schedule: list of dicts with keys: type (activity), start_sec, duration_sec
    Activities are applied per-second, first matching segment wins.
    """
    seconds_in_day = 24 * 3600
    # default activity
    activity_map = ["resting"] * seconds_in_day
    for seg in schedule:
        t = seg["type"]
        st = int(seg["start_sec"])
        en = int(min(seconds_in_day, st + int(seg["duration_sec"])))
        if st < 0:
            st = 0
        for s in range(st, en):
            activity_map[s] = t

    samples = []
    spike_windows = None
    if manip:
        spike_windows = sim._build_spike_windows(seconds_in_day, manip.get("spike_prob", 0.0), int(manip.get("spike_duration", 60)), interval_seconds)

    sec = 0
    while sec < seconds_in_day:
        hh = (sec // 3600) % 24
        mm = (sec % 3600) // 60
        ss = sec % 60
        hhmmss = f"{hh:02d}:{mm:02d}:{ss:02d}"
        label = activity_map[sec]

        # map to simulator's centile categories
        if label in ("sleep", "sleeping"):
            mapped = "sleeping"
        elif label in ("resting", "sedentary"):
            mapped = "resting"
        else:
            mapped = "active"

        hr_base = sim.sample_hr_for_group(age_group, mapped)

        # pain handling: big HR bump and reduced HRV
        if label == "pain":
            hr_base += random.randint(18, 40)
            if random.random() < 0.15:
                hr_base += random.randint(5, 15)

        hr = sim.apply_hr_manipulation(hr_base, sec, day_date.isoformat(), mrn, manip or {}, spike_windows)
        hrv = sim.estimate_hrv(hr)
        if label == "pain":
            hrv = round(max(2.0, hrv * random.uniform(0.35, 0.6)), 2)

        movement = sim.sample_movement(label if label in sim.CATEGORIES else "resting")
        activity_level = sim.ACTIVITY_VALUES.get(label, 0.0)

        samples.append({
            "sec_of_day": sec,
            "hhmmss": hhmmss,
            "heart_rate": hr,
            "hrv_rmssd": hrv,
            "movement_index": movement,
            "activity": label,
            "activity_level": activity_level,
        })

        sec += int(interval_seconds)

    activities = [{"type": s["type"], "start_sec": s["start_sec"], "duration_sec": s["duration_sec"]} for s in schedule]

    return {
        "date": day_date.isoformat(),
        "mrn": mrn,
        "age_years": round(age_years, 3),
        "age_group": age_group,
        "interval_seconds": interval_seconds,
        "samples": samples,
        "activities": activities,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="one_day.json")
    p.add_argument("--mrn", default="SIM1000")
    p.add_argument("--age-group", default="5-12y")
    p.add_argument("--age-years", type=float, default=6.0)
    p.add_argument("--interval", type=int, default=60)
    args = p.parse_args()

    # default schedule: sleep 00:00-03:00, pain 03:00-03:10, rest afterward
    schedule = [
        {"type": "sleep", "start_sec": 0, "duration_sec": 3 * 3600},
        {"type": "pain", "start_sec": 3 * 3600, "duration_sec": 10 * 60},
        {"type": "resting", "start_sec": 3 * 3600 + 10 * 60, "duration_sec": 24 * 3600 - (3 * 3600 + 10 * 60)},
    ]

    manip = {
        "offset": 0,
        "scale": 1.0,
        "spike_prob": 0.0,
        "spike_magnitude": 0,
        "spike_duration": 60,
        "overrides": [],
    }

    day_obj = build_day_from_schedule(
        mrn=args.mrn,
        age_group=args.age_group,
        age_years=args.age_years,
        day_date=datetime.utcnow().date(),
        schedule=schedule,
        interval_seconds=args.interval,
        manip=manip,
    )

    outp = Path(args.out)
    outp.write_text(json.dumps([day_obj], ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote 1 day for {args.mrn} to {outp} (interval {args.interval}s). Samples: {len(day_obj['samples'])}")


if __name__ == "__main__":
    main()