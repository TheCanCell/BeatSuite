import importlib.util
import json
from pathlib import Path
from datetime import datetime, date, time as dtime, timedelta

import streamlit as st

# attempt to locate simulator (works with or without .py extension)
BASE = Path(__file__).parent
SIM_CANDIDATES = [
    BASE / "symulated_pediatrics_data",
    BASE / "symulated_pediatrics_data.py",
]
SIM_PATH = next((p for p in SIM_CANDIDATES if p.exists()), None)

def load_sim(path: Path):
    spec = importlib.util.spec_from_file_location("sim", str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

if SIM_PATH is None:
    st.error("Simulator file not found in symulated_data folder.")
    st.stop()

sim = load_sim(SIM_PATH)

st.title("Pediatric Fitbit Simulator — Control UI")

# Population controls
patients = st.number_input("Patients", min_value=1, max_value=200, value=1, step=1)
days = st.number_input("Days per patient", min_value=1, max_value=30, value=1, step=1)
interval = st.number_input("Interval (seconds)", min_value=1, max_value=3600, value=60, step=1)

# Age controls: choose group or specific
st.sidebar.header("Age")
age_mode = st.sidebar.radio("Age mode", ["random by group", "fixed group", "fixed exact age"])
age_group_choice = st.sidebar.selectbox("Age group", [g[0] for g in sim.AGE_GROUPS])
exact_age = st.sidebar.number_input("Exact age (years, decimal)", min_value=0.0, max_value=17.99, value=4.0, step=0.01)

# HR controls
st.sidebar.header("Heart Rate")
hr_offset = st.sidebar.slider("Global HR offset (bpm)", -60, 60, 0)
hr_scale = st.sidebar.slider("Global HR scale (%)", 50, 200, 100) / 100.0
spike_prob = st.sidebar.slider("Spike density (prob/day)", 0.0, 0.2, 0.0, step=0.001)
spike_mag = st.sidebar.slider("Spike magnitude (bpm)", 0, 150, 0)
spike_dur = st.sidebar.number_input("Spike duration (s)", min_value=1, max_value=3600, value=60, step=1)

# Pain controls
st.sidebar.header("Pain")
pain_prob = st.sidebar.slider("Daily probability of pain episode", 0.0, 1.0, 0.05, step=0.01)
pain_severity = st.sidebar.slider("Pain severity extra HR (bpm)", 0, 60, 25)

# Time-of-day override (single event)
st.sidebar.header("Manual time override (optional)")
use_override = st.sidebar.checkbox("Add time-of-day override")
override_time = st.sidebar.time_input("Override start time", value=dtime(12, 0))
override_duration = st.sidebar.number_input("Override duration (s)", min_value=1, max_value=24*3600, value=600)
override_target_hr = st.sidebar.number_input("Override target HR (bpm, leave 0 to use offset)", min_value=0, max_value=400, value=0)
override_offset = st.sidebar.number_input("Override offset (bpm, used if target is 0)", min_value=-200, max_value=200, value=0)
override_apply_to = st.sidebar.text_input("MRN (leave blank = all patients)", value="")

st.markdown(
    "Notes: interval=1 will generate large files. Use interval >= 10 for interactive runs."
)

if st.button("Generate and Download JSON"):
    manip = {
        "offset": int(hr_offset),
        "scale": float(hr_scale),
        "spike_prob": float(spike_prob),
        "spike_magnitude": int(spike_mag),
        "spike_duration": int(spike_dur),
        "overrides": [],
    }

    start_date = datetime.utcnow().date()
    all_days = []

    for pi in range(int(patients)):
        mrn = f"SIM{1000+pi}"
        # decide age/group
        if age_mode == "random by group":
            age_group, age = sim.pick_age_group()
        elif age_mode == "fixed group":
            age_group = age_group_choice
            # choose a random age within selected group bounds
            ag = next(g for g in sim.AGE_GROUPS if g[0] == age_group)
            age = round((ag[1] + ag[2]) / 2.0, 3)
        else:  # fixed exact age
            age = float(exact_age)
            # find best matching group
            ag = next((g for g in sim.AGE_GROUPS if g[1] <= age < g[2]), sim.AGE_GROUPS[-1])
            age_group = ag[0]

        # optionally add a pain override window per-day (this uses manip.overrides)
        if pain_prob > 0:
            import random
            if random.random() < pain_prob:
                # schedule a pain window mid-day
                start_sec = random.randint(7 * 3600, 20 * 3600)
                end_sec = start_sec + random.randint(60, 20 * 60)
                manip["overrides"].append({
                    "mrn": mrn,
                    "date": start_date.isoformat(),
                    "start_sec": start_sec,
                    "end_sec": end_sec,
                    "offset": int(pain_severity),
                })

        # optional manual override
        if use_override:
            st_sec = override_time.hour * 3600 + override_time.minute * 60 + override_time.second
            ov = {
                "mrn": override_apply_to.strip() or mrn,
                "date": start_date.isoformat(),
                "start_sec": st_sec,
                "end_sec": st_sec + int(override_duration),
            }
            if int(override_target_hr) > 0:
                ov["target_hr"] = int(override_target_hr)
            else:
                ov["offset"] = int(override_offset)
            manip["overrides"].append(ov)

        days_list = sim.generate_patient_days(
            mrn=mrn,
            age_group=age_group,
            age_years=age,
            start_date=start_date,
            days=int(days),
            interval_seconds=int(interval),
            manip=manip,
        )

        # If manual pain activities were added to activities list (post-generation), optionally inject them into samples:
        # (simple approach: regenerate that day's record with added activity episodes)
        # For now rely on manip overrides and simulator's built-in pain generation.

        all_days.extend(days_list)

    json_str = json.dumps(all_days, ensure_ascii=False, indent=2)
    st.success(f"Generated {len(all_days)} day records ({patients} patients × {days} days).")
    st.download_button("Download JSON", data=json_str, file_name="simulated_fitbit.json", mime="application/json")
    if all_days:
        st.subheader("Preview: first day")
        st.json(all_days[0])