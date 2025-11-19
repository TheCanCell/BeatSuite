import type {
  NurseNoteInput,
  OverrideInput,
  PatientState,
  SensorPayload
} from "../types";

const API_BASE = "/api";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json"
    },
    ...options
  });

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json();
}

export async function bootstrapPatient(mrn: string) {
  await request<{ mrn: string }>(`/patients`, {
    method: "POST",
    body: JSON.stringify({
      mrn,
      name: "Prototype Patient",
      preferred_genres: ["ambient", "acoustic"],
      photo_sensitive: false
    })
  }).catch(() => undefined);
}

export async function pushSensorSnapshot(snapshot: SensorPayload) {
  await request(`/sensors`, {
    method: "POST",
    body: JSON.stringify(snapshot)
  }).catch(() => undefined);
}

export async function fetchPatientState(mrn: string): Promise<PatientState> {
  return request<PatientState>(`/patients/${mrn}/state`);
}

export async function submitNurseNote(note: NurseNoteInput) {
  return request(`/nurse-notes`, {
    method: "POST",
    body: JSON.stringify(note)
  });
}

export async function submitOverride(override: OverrideInput) {
  return request(`/overrides`, {
    method: "POST",
    body: JSON.stringify(override)
  });
}
