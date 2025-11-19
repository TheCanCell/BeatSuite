export type SensorPayload = {
  patient_mrn: string;
  heart_rate?: number;
  hrv_rmssd?: number;
  movement_index?: number;
  spo2?: number;
  skin_temp?: number;
  recorded_at: string;
};

export type NurseNotePayload = {
  patient_mrn: string;
  pain_score?: number;
  rass_score?: number;
  comfort_score?: number;
  sleep_quality?: string;
  medication_note?: string;
  tag?: string;
  recorded_at: string;
};

export type OverridePayload = {
  patient_mrn: string;
  reason: string;
  action: "pause" | "set_scene" | "resume";
  duration_minutes: number;
  custom_scene?: string | null;
  requested_at: string;
};

export type NurseNoteInput = Omit<NurseNotePayload, "recorded_at">;
export type OverrideInput = Omit<OverridePayload, "requested_at">;

export type Recommendation = {
  patient_mrn: string;
  summary: string;
  light_scene: string;
  music_preset: string;
  confidence: number;
  generated_at: string;
};

export type PatientState = {
  patient_mrn: string;
  latest_sensor?: SensorPayload | null;
  latest_note?: NurseNotePayload | null;
  active_overrides: OverridePayload[];
  recent_recommendations: Recommendation[];
};
