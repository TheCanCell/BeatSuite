import argparse
import csv
import math
import random
import json
import os
from datetime import datetime, timedelta, date, time
from typing import Dict, List, Tuple, Optional, Any

CATEGORIES = ["sleep", "resting", "sedentary", "walking", "running", "play", "pain"]

# numeric activity-level per-sample (0..1). adjust these to taste.
ACTIVITY_VALUES = {
    "sleep": 0.00,
    "resting": 0.20,
    "sedentary": 0.20,
    "walking": 0.50,
    "running": 0.80,
    "play": 0.70,
    "pain": 0.10,   # low movement but elevated HR (handled below)
}

AGE_GROUPS = [
    ("0-3m", 0.0, 0.25),
    ("3-12m", 0.25, 1.0),
    ("1-2y", 1.0, 2.0),
    ("2-5y", 2.0, 5.0),
    ("5-12y", 5.0, 12.0),
    ("12-18y", 12.0, 18.0),
]

# HR ranges by (sleeping, resting, active, risky) as (min, max)
HR_PROFILE = {
    "0-3m": ((30, 109), (110, 160), (160, 180), (181, 220)),
    "3-12m": ((30, 99), (100, 150), (150, 170), (171, 210)),
    "1-2y": ((30, 89), (90, 135), (135, 160), (161, 200)),
    "2-5y": ((30, 79), (80, 120), (120, 140), (141, 180)),
    "5-12y": ((30, 69), (70, 110), (110, 130), (131, 170)),
    "12-18y": ((30, 59), (60, 100), (100, 120), (121, 160)),
}

CATEGORIES_MAP = ["sleeping", "resting", "active", "risky"]

def pick_age_group() -> tuple[str, float]:
    g = random.choice(AGE_GROUPS)
    age = random.uniform(g[1], g[2])
    return g[0], age

def weighted_choice(weights: dict) -> str:
    items = list(weights.items())
    total = sum(w for _, w in items)
    r = random.random() * total
    upto = 0.0
    for k, w in items:
        if upto + w >= r:
            return k
        upto += w
    return items[-1][0]

def choose_state_by_time(dt: datetime) -> dict:
    hour = dt.hour
    if 22 <= hour or hour <= 6:
        return {"sleep": 0.75, "resting": 0.2, "walking": 0.02, "running": 0.0, "play": 0.02, "sedentary": 0.0, "pain": 0.01}
    if 7 <= hour <= 10:
        return {"sleep": 0.02, "resting": 0.7, "walking": 0.18, "running": 0.03, "play": 0.05, "sedentary": 0.02, "pain": 0.01}
    if 11 <= hour <= 17:
        return {"sleep": 0.01, "resting": 0.45, "walking": 0.25, "running": 0.08, "play": 0.18, "sedentary": 0.03, "pain": 0.02}
    return {"sleep": 0.05, "resting": 0.7, "walking": 0.15, "running": 0.03, "play": 0.05, "sedentary": 0.02}
    # note: fallback above doesn't include pain; that's intentional for minimal midnight noise

def sample_hr_for_group(age_group: str, category: str) -> int:
    # map our fine-grained activity categories to the 4 centile categories
    if category == "sleep" or category == "sleeping":
        idx = 0
    elif category in ("resting", "sedentary"):
        idx = 1
    else:
        # walking/running/play -> active
        idx = 2
    lo, hi = HR_PROFILE.get(age_group, HR_PROFILE["5-12y"])[idx]
    mean = (lo + hi) / 2.0
    sd = max(1.0, (hi - lo) / 6.0)
    v = int(round(random.gauss(mean, sd)))
    # clamp for normal categories; risky can exceed upper a bit
    if idx < 3:
        return max(lo, min(v, hi))
    return max(lo, v)

def estimate_hrv(hr: int) -> float:
    base = 80.0
    rmssd = base * (60.0 / max(40.0, hr))
    return round(max(5.0, min(120.0, random.gauss(rmssd, rmssd * 0.15))), 2)

def sample_movement(category: str) -> float:
    if category == "sleep":
        return round(random.uniform(0.0, 0.05), 3)
    if category in ("resting", "sedentary"):
        return round(random.uniform(0.01, 0.25), 3)
    if category == "walking":
        return round(random.uniform(0.2, 0.6), 3)
    if category == "play":
        return round(random.uniform(0.4, 0.8), 3)
    if category == "pain":
        # pain usually results in low movement but may show brief flinches
        return round(random.uniform(0.0, 0.2), 3)
    return round(random.uniform(0.6, 1.0), 3)

def generate_patient_series(mrn: str, age_group: str, age_years: float,
                            start: datetime, samples: int, interval_seconds: int):
    out = []
    t = start
    for i in range(samples):
        weights = choose_state_by_time(t)
        activity = weighted_choice(weights)
        hr = sample_hr_for_group(age_group, activity)
        hrv = estimate_hrv(hr)
        movement = sample_movement(activity)
        out.append({
            "timestamp": t.isoformat(),
            "mrn": mrn,
            "age_years": round(age_years, 3),
            "age_group": age_group,
            "hr_category": activity,
            "heart_rate": hr,
            "hrv_rmssd": hrv,
            "movement_index": movement,
        })
        t += timedelta(seconds=interval_seconds)
    return out

def generate_day_record(
    mrn: str,
    age_group: str,
    age_years: float,
    day_date: date,
    interval_seconds: int = 1,
    manip: Optional[dict] = None,
) -> dict:
    """
    Produce a single-day Fitbit-like record where one "row" is the day and
    inside it there are multiple heart-rate/activity samples.

    Output structure:
    {
      "date": "2025-11-21",
      "mrn": "SIM1001",
      "age_years": 4.2,
      "age_group": "2-5y",
      "interval_seconds": 1,
      "samples": [
          {"sec_of_day": 0, "hhmmss": "00:00:00", "heart_rate": 72, "hrv_rmssd": 35.2, "movement_index": 0.01, "activity": "sleep"},
          ...
      ],
      "activities": [
          {"type": "walking", "start_sec": 28800, "duration_sec": 600},
          ...
      ]
    }
    """
    samples = []
    activities = []

    # Build a few activity episodes (ensures some higher-intensity windows)
    # Guarantee a long sleep episode at night
    sleep_start = 22 * 3600  # 22:00
    sleep_end = 6 * 3600  # to next day 06:00
    # Represent sleep as episode spanning midnight: split into two if needed
    activities.append({"type": "sleep", "start_sec": sleep_start, "duration_sec": (24*3600 - sleep_start)})
    if sleep_end > 0:
        activities.append({"type": "sleep", "start_sec": 0, "duration_sec": sleep_end})

    # Add random daytime activities
    day_active_episodes = random.randint(2, 6)
    for _ in range(day_active_episodes):
        # include occasional 'pain' episodes with small probability
        typ = random.choices(
            ["walking", "running", "play", "sedentary", "pain"],
            weights=[0.45, 0.12, 0.2, 0.18, 0.05],
        )[0]
        start = random.randint(6 * 3600, 21 * 3600)  # between 06:00 and 21:00
        duration = random.randint(30, 3600)  # 30s to 1h
        activities.append({"type": typ, "start_sec": start, "duration_sec": duration})

    # Sort activities by start time
    activities.sort(key=lambda x: x["start_sec"])

    # Create a quick lookup for activity label by second (sparse mapping)
    # For performance we won't build full array for very small interval but this is simple
    activity_map = {}
    for act in activities:
        st = act["start_sec"]
        en = min(24 * 3600, st + act["duration_sec"])
        # mark activity type at start and a few seconds to allow per-sample labeling
        activity_map.setdefault(act["type"], []).append((st, en))

    # produce per-sample data
    seconds_in_day = 24 * 3600

    # prepare spike windows for this day if requested
    spike_windows = _build_spike_windows(
        seconds_in_day,
        manip.get("spike_prob", 0.0) if manip else 0.0,
        int(manip.get("spike_duration", 60)) if manip else 60,
        interval_seconds,
    )

    sec = 0
    while sec < seconds_in_day:
        # sample timestamp for this day at 'sec' seconds after 00:00
        hh = (sec // 3600) % 24
        mm = (sec % 3600) // 60
        ss = sec % 60
        dt_label = f"{hh:02d}:{mm:02d}:{ss:02d}"

        # choose state by wall-clock time (reuse choose_state_by_time)
        fake_dt = datetime.combine(day_date, time(hour=hh, minute=mm, second=ss))
        weights = choose_state_by_time(fake_dt)
        category = weighted_choice(weights)

        # override category if falls into an activity episode map
        label = category
        for act_type, ranges in activity_map.items():
            for (st, en) in ranges:
                if st <= sec < en:
                    # map sleep/states to activity label
                    label = act_type if act_type != "sedentary" else "resting"
                    break
            if label != category:
                break

        # compute baseline hr as before
        mapped_cat = "sleeping" if label == "sleep" else ("active" if label in ("running","play","walking") else "resting")
        hr_base = sample_hr_for_group(age_group, mapped_cat)
        # if this sample is a 'pain' event, raise baseline HR substantially to reflect severe pain
        if label == "pain":
            # large primary bump
            hr_base += random.randint(18, 40)
            # occasional sustained extra elevation
            if random.random() < 0.15:
                hr_base += random.randint(5, 15)
        # apply manipulations (overrides, spikes, offset/scale)
        hr = apply_hr_manipulation(hr_base, sec, day_date.isoformat(), mrn, manip, spike_windows)
        # HRV is typically reduced during pain — scale it down
        hrv = estimate_hrv(hr)
        if label == "pain":
            hrv = round(max(2.0, hrv * random.uniform(0.35, 0.6)), 2)

        movement = sample_movement(label if label in CATEGORIES else ("active" if label in ("running","walking","play") else "resting"))

        samples.append({
            "sec_of_day": sec,
            "hhmmss": dt_label,
            "heart_rate": hr,
            "hrv_rmssd": hrv,
            "activity_level": ACTIVITY_VALUES.get(label, 0.0),
            "movement_index": movement,
            "activity": label,
        })

        sec += interval_seconds

    return {
        "date": day_date.isoformat(),
        "mrn": mrn,
        "age_years": round(age_years, 3),
        "age_group": age_group,
        "interval_seconds": interval_seconds,
        "samples": samples,
        "activities": activities,
    }

def generate_patient_days(
    mrn: str,
    age_group: str,
    age_years: float,
    start_date: date,
    days: int,
    interval_seconds: int = 1,
    manip: Optional[dict] = None,
):
    out = []
    for d in range(days):
        day = start_date + timedelta(days=d)
        out.append(generate_day_record(mrn, age_group, age_years, day, interval_seconds, manip))
    return out

def _load_overrides(path: str) -> List[dict]:
    """Load JSON overrides file (returns list)."""
    try:
        if not path or not os.path.exists(path):
            return []
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
            return data if isinstance(data, list) else []
    except Exception:
        return []

def _build_spike_windows(seconds_in_day: int, spike_prob: float, spike_dur: int, interval_seconds: int) -> List[Tuple[int, int]]:
    """
    Create random spike windows for the day.
    spike_prob is probability density (e.g. 0.02 means ~2% of day covered by spikes overall)
    """
    if spike_prob <= 0 or spike_dur <= 0:
        return []
    # approximate number of spikes = spike_prob * seconds_in_day / spike_dur
    expected = max(0, int(round(spike_prob * seconds_in_day / max(1, spike_dur))))
    windows: List[Tuple[int, int]] = []
    for _ in range(expected):
        start = random.randint(0, max(0, seconds_in_day - spike_dur))
        windows.append((start, start + spike_dur))
    return windows

def apply_hr_manipulation(
    base_hr: int,
    sec_of_day: int,
    day_iso: str,
    mrn: str,
    manip: Optional[dict],
    spike_windows: Optional[List[Tuple[int, int]]] = None,
) -> int:
    """
    Apply manipulation config to base_hr:
     - per-MRN/date overrides (target_hr or offset)
     - spike windows (adds spike_magnitude)
     - global offset and scale
    """
    if not manip:
        return base_hr
    hr = int(base_hr)

    # per-entry overrides
    for ov in manip.get("overrides", []) or []:
        # skip if MRN specified and doesn't match
        if ov.get("mrn") and ov["mrn"] != mrn:
            continue
        if ov.get("date") and ov["date"] != day_iso:
            continue
        st = int(ov.get("start_sec", -1))
        en = int(ov.get("end_sec", -1))
        if st <= sec_of_day < en:
            if "target_hr" in ov:
                return int(ov["target_hr"])
            if "offset" in ov:
                hr += int(ov["offset"])

    # spikes
    if spike_windows:
        for (st, en) in spike_windows:
            if st <= sec_of_day < en:
                hr += int(manip.get("spike_magnitude", 0))
                break

    # global offset and scale
    if "offset" in manip and manip["offset"]:
        hr += int(manip["offset"])
    if "scale" in manip and manip["scale"] and manip["scale"] != 1.0:
        hr = int(round(hr * float(manip["scale"])))

    return max(20, hr)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="simulated_hr.json")
    p.add_argument("--patients", type=int, default=20)
    p.add_argument("--samples-per-patient", type=int, default=300)
    p.add_argument("--interval-seconds", type=int, default=30)
    p.add_argument("--start", default=None, help="ISO start time (default now - duration)")
    p.add_argument("--fitbit", action="store_true", help="Emit Fitbit-like daily JSON (one JSON object per day)")
    p.add_argument("--days", type=int, default=1, help="Days per patient for --fitbit output")

    # HR manipulation options
    p.add_argument("--hr-offset", type=int, default=0, help="Global heart-rate offset (bpm)")
    p.add_argument("--hr-scale", type=float, default=1.0, help="Global heart-rate scale multiplier")
    p.add_argument("--hr-spike-prob", type=float, default=0.0, help="Probability density of spikes per day")
    p.add_argument("--hr-spike-magnitude", type=int, default=0, help="BPM added during spike windows")
    p.add_argument("--hr-spike-duration", type=int, default=60, help="Duration in seconds of each spike window")
    p.add_argument("--hr-overrides", type=str, default="", help="Path to JSON overrides file")

    args = p.parse_args()

    # build manipulation config
    manip = {
        "offset": args.hr_offset,
        "scale": args.hr_scale,
        "spike_prob": args.hr_spike_prob,
        "spike_magnitude": args.hr_spike_magnitude,
        "spike_duration": args.hr_spike_duration,
        "overrides": [],
    }
    if args.hr_overrides:
        manip["overrides"] = _load_overrides(args.hr_overrides)

    start_dt = datetime.utcnow()
    if args.start:
        start_dt = datetime.fromisoformat(args.start)

    if args.fitbit:
        out_path = args.out
        start_date = start_dt.date()
        all_days = []
        for pi in range(args.patients):
            mrn = f"SIM{1000+pi}"
            age_group, age = pick_age_group()
            days = generate_patient_days(mrn, age_group, age, start_date, args.days, args.interval_seconds, manip)
            all_days.extend(days)
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(all_days, fh, ensure_ascii=False, indent=2)
        print(f"Wrote {len(all_days)} day-records for {args.patients} patients to {out_path}")
        return

    # legacy CSV row-per-sample behavior
    rows = []
    header = None
    for pi in range(args.patients):
        mrn = f"SIM{1000+pi}"
        age_group, age = pick_age_group()
        rows.extend(generate_patient_series(mrn, age_group, age, start_dt, args.samples_per_patient, args.interval_seconds))

    with open(args.out, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=header)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

    print(f"Wrote {len(rows)} samples for {args.patients} patients to {args.out}")
if __name__ == "__main__":
    main()