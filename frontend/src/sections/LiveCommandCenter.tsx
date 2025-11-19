import { Badge } from "../components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/card";
import type { PatientState } from "../types";

const metricLabels: Record<string, string> = {
  heart_rate: "Heart rate",
  hrv_rmssd: "HRV (RMSSD)",
  movement_index: "Restlessness",
  spo2: "SpO2",
  skin_temp: "Skin temp"
};

type LiveCommandCenterProps = {
  state: PatientState;
  error: string | null;
};

const LiveCommandCenter = ({ state, error }: LiveCommandCenterProps) => {
  const sensor = state.latest_sensor;
  const note = state.latest_note;

  return (
    <section className="px-6 py-20 md:px-16 lg:px-28">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.3em] text-white/50">Nurse view</p>
          <h2 className="mt-3 font-display text-3xl">Adaptive command center</h2>
          <p className="mt-3 text-sm text-white/60">Every eight seconds, Beat Suite pulls the latest wearable packet and rewrites this view for bedside staff.</p>
        </div>
        {error ? <Badge variant="outline">{error}</Badge> : <Badge>Streaming from FastAPI</Badge>}
      </div>
      <div className="mt-10 grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Realtime physiology</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid gap-4 sm:grid-cols-2 md:grid-cols-3">
              {sensor ? (
                Object.entries(sensor)
                  .filter(([key]) => key in metricLabels)
                  .map(([key, value]) => (
                    <div key={key} className="rounded-2xl border border-white/5 bg-white/5 p-4">
                      <p className="text-sm uppercase tracking-[0.2em] text-white/50">{metricLabels[key]}</p>
                      <p className="mt-2 text-2xl font-semibold text-brand-teal">
                        {typeof value === "number" ? value.toFixed(key === "movement_index" ? 2 : 0) : "--"}
                        {key === "heart_rate" ? " bpm" : key === "spo2" ? " %" : ""}
                      </p>
                    </div>
                  ))
              ) : (
                <p className="text-white/60">Awaiting first smartwatch packet...</p>
              )}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Nurse context</CardTitle>
          </CardHeader>
          <CardContent>
            {note ? (
              <div className="space-y-2 text-sm text-white/70">
                <p>Pain score: <span className="font-semibold text-white">{note.pain_score ?? "--"}</span></p>
                <p>Comfort: <span className="font-semibold text-white">{note.comfort_score ?? "--"}</span></p>
                <p>Sleep: {note.sleep_quality ?? "No comment"}</p>
                {note.medication_note && <p>Medications: {note.medication_note}</p>}
              </div>
            ) : (
              <p className="text-white/60">No notes logged yet.</p>
            )}
          </CardContent>
        </Card>
      </div>
      <div className="mt-6 grid gap-6 lg:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle>Overrides</CardTitle>
          </CardHeader>
          <CardContent>
            {state.active_overrides.length === 0 ? (
              <p className="text-white/60">Beat Suite running autonomously.</p>
            ) : (
              <ul className="space-y-2 text-sm text-white/70">
                {state.active_overrides.map(override => (
                  <li key={`${override.requested_at}-${override.reason}`}>
                    <span className="font-semibold text-white">{override.action}</span> - {override.reason}
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Latest recommendations</CardTitle>
          </CardHeader>
          <CardContent>
            {state.recent_recommendations.length === 0 ? (
              <p className="text-white/60">Control loop warming up...</p>
            ) : (
              <ul className="space-y-4">
                {state.recent_recommendations.slice(0, 3).map(rec => (
                  <li key={rec.generated_at} className="rounded-2xl border border-white/5 bg-white/5 p-4">
                    <p className="text-sm text-white/50">{new Date(rec.generated_at).toLocaleTimeString()}</p>
                    <p className="mt-1 text-lg font-semibold text-brand-teal">{rec.light_scene}</p>
                    <p className="text-sm text-white/70">{rec.summary}</p>
                    <p className="text-xs text-white/50">Music: {rec.music_preset} - Confidence {(rec.confidence * 100).toFixed(0)}%</p>
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>
      </div>
    </section>
  );
};

export default LiveCommandCenter;
