import { useEffect, useState } from "react";
import { bootstrapPatient, fetchPatientState, pushSensorSnapshot } from "../lib/api";
import type { PatientState, SensorPayload } from "../types";

const FALLBACK_STATE: PatientState = {
  patient_mrn: "MRN-001",
  latest_sensor: {
    patient_mrn: "MRN-001",
    heart_rate: 78,
    hrv_rmssd: 36,
    movement_index: 0.12,
    spo2: 97,
    skin_temp: 35.5,
    recorded_at: new Date().toISOString()
  },
  latest_note: {
    patient_mrn: "MRN-001",
    pain_score: 3,
    comfort_score: 4,
    sleep_quality: "Slept lightly, brief awakenings",
    recorded_at: new Date().toISOString()
  },
  active_overrides: [],
  recent_recommendations: [
    {
      patient_mrn: "MRN-001",
      summary: "Soft amber lights dim to 20% while low-tempo acoustic rhythms play.",
      light_scene: "night",
      music_preset: "slow-ambient",
      confidence: 0.85,
      generated_at: new Date().toISOString()
    }
  ]
};

function buildSyntheticSnapshot(mrn: string): SensorPayload {
  return {
    patient_mrn: mrn,
    heart_rate: 65 + Math.random() * 15,
    hrv_rmssd: 30 + Math.random() * 10,
    movement_index: Math.random() * 0.6,
    spo2: 95 + Math.random() * 4,
    skin_temp: 35 + Math.random(),
    recorded_at: new Date().toISOString()
  };
}

export function useBeatSuiteState(mrn: string) {
  const [state, setState] = useState<PatientState>(FALLBACK_STATE);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    let poller: number | undefined;

    const boot = async () => {
      try {
        await bootstrapPatient(mrn);
        await pushSensorSnapshot(buildSyntheticSnapshot(mrn));
      } catch (err) {
        console.warn("bootstrap failed", err);
      }

      const poll = async () => {
        try {
          const payload = await fetchPatientState(mrn);
          if (!cancelled) {
            setState(payload);
            setError(null);
          }
        } catch (err) {
          if (!cancelled) {
            setError("API unavailable, showing simulated data.");
            setState({ ...FALLBACK_STATE, patient_mrn: mrn });
          }
        }
      };

      poll();
      poller = window.setInterval(() => {
        pushSensorSnapshot(buildSyntheticSnapshot(mrn)).catch(() => undefined);
        poll();
      }, 8000);
    };

    boot();

    return () => {
      cancelled = true;
      if (poller) {
        window.clearInterval(poller);
      }
    };
  }, [mrn]);

  return { state, error };
}
