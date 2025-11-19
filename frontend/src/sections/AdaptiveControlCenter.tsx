import { useState } from "react";
import { submitNurseNote, submitOverride } from "../lib/api";
import type { OverrideInput } from "../types";
import { Button } from "../components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/card";

const overrideOptions: OverrideInput["action"][] = ["pause", "resume", "set_scene"];

const AdaptiveControlCenter = ({ mrn }: { mrn: string }) => {
  const [noteState, setNoteState] = useState({ pain: "", comfort: "", sleep: "", meds: "" });
  const [overrideAction, setOverrideAction] = useState<OverrideInput["action"]>("pause");
  const [duration, setDuration] = useState(60);
  const [overrideReason, setOverrideReason] = useState("Procedure in room");
  const [customScene, setCustomScene] = useState("day-calming");
  const [noteStatus, setNoteStatus] = useState<string | null>(null);
  const [overrideStatus, setOverrideStatus] = useState<string | null>(null);
  const [loading, setLoading] = useState({ note: false, override: false });

  const handleNoteSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    setLoading(prev => ({ ...prev, note: true }));
    try {
      await submitNurseNote({
        patient_mrn: mrn,
        pain_score: noteState.pain ? Number(noteState.pain) : undefined,
        comfort_score: noteState.comfort ? Number(noteState.comfort) : undefined,
        sleep_quality: noteState.sleep || undefined,
        medication_note: noteState.meds || undefined
      });
      setNoteStatus("Note saved and sent to Beat Suite");
      setNoteState({ pain: "", comfort: "", sleep: "", meds: "" });
    } catch (err) {
      setNoteStatus("API error while saving note");
    } finally {
      setLoading(prev => ({ ...prev, note: false }));
    }
  };

  const handleOverrideSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    setLoading(prev => ({ ...prev, override: true }));
    try {
      await submitOverride({
        patient_mrn: mrn,
        action: overrideAction,
        duration_minutes: duration,
        reason: overrideReason,
        custom_scene: overrideAction === "set_scene" ? customScene : undefined
      });
      setOverrideStatus("Override pushed to room");
    } catch (err) {
      setOverrideStatus("Failed to send override");
    } finally {
      setLoading(prev => ({ ...prev, override: false }));
    }
  };

  return (
    <section className="px-6 py-20 md:px-16 lg:px-28">
      <div className="mx-auto max-w-5xl text-center">
        <p className="text-sm uppercase tracking-[0.35em] text-white/50">Clinician controls</p>
        <h2 className="mt-3 font-display text-3xl text-white">Adaptive Control Center</h2>
        <p className="mt-4 text-white/70">Send bedside notes or override the room for procedures. Each action hits the FastAPI endpoints in real time.</p>
      </div>
      <div className="mt-10 grid gap-8 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Log a nurse note</CardTitle>
          </CardHeader>
          <CardContent>
            <form className="space-y-4" onSubmit={handleNoteSubmit}>
              <div>
                <label className="text-sm text-white/70">Pain score (0-10)</label>
                <input
                  type="number"
                  min={0}
                  max={10}
                  className="mt-1 w-full rounded-2xl border border-white/20 bg-white/5 p-3 text-white focus:outline-none"
                  value={noteState.pain}
                  onChange={e => setNoteState(prev => ({ ...prev, pain: e.target.value }))}
                />
              </div>
              <div>
                <label className="text-sm text-white/70">Comfort score (1-5)</label>
                <input
                  type="number"
                  min={1}
                  max={5}
                  className="mt-1 w-full rounded-2xl border border-white/20 bg-white/5 p-3 text-white focus:outline-none"
                  value={noteState.comfort}
                  onChange={e => setNoteState(prev => ({ ...prev, comfort: e.target.value }))}
                />
              </div>
              <div>
                <label className="text-sm text-white/70">Sleep quality</label>
                <textarea
                  className="mt-1 w-full rounded-2xl border border-white/20 bg-white/5 p-3 text-white focus:outline-none"
                  rows={3}
                  value={noteState.sleep}
                  onChange={e => setNoteState(prev => ({ ...prev, sleep: e.target.value }))}
                />
              </div>
              <div>
                <label className="text-sm text-white/70">Medication note</label>
                <input
                  type="text"
                  className="mt-1 w-full rounded-2xl border border-white/20 bg-white/5 p-3 text-white focus:outline-none"
                  value={noteState.meds}
                  onChange={e => setNoteState(prev => ({ ...prev, meds: e.target.value }))}
                />
              </div>
              <Button type="submit" disabled={loading.note} className="w-full">
                {loading.note ? "Saving..." : "Send to Beat Suite"}
              </Button>
              {noteStatus && <p className="text-sm text-white/60">{noteStatus}</p>}
            </form>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Manual override</CardTitle>
          </CardHeader>
          <CardContent>
            <form className="space-y-4" onSubmit={handleOverrideSubmit}>
              <div>
                <label className="text-sm text-white/70">Action</label>
                <select
                  className="mt-1 w-full rounded-2xl border border-white/20 bg-white/5 p-3 text-white focus:outline-none"
                  value={overrideAction}
                  onChange={e => setOverrideAction(e.target.value as OverrideInput["action"])}
                >
                  {overrideOptions.map(option => (
                    <option key={option} value={option} className="text-black">
                      {option}
                    </option>
                  ))}
                </select>
              </div>
              {overrideAction === "set_scene" && (
                <div>
                  <label className="text-sm text-white/70">Scene label</label>
                  <input
                    type="text"
                    className="mt-1 w-full rounded-2xl border border-white/20 bg-white/5 p-3 text-white focus:outline-none"
                    value={customScene}
                    onChange={e => setCustomScene(e.target.value)}
                  />
                </div>
              )}
              <div>
                <label className="text-sm text-white/70">Duration (minutes)</label>
                <input
                  type="number"
                  min={5}
                  max={720}
                  className="mt-1 w-full rounded-2xl border border-white/20 bg-white/5 p-3 text-white focus:outline-none"
                  value={duration}
                  onChange={e => setDuration(Number(e.target.value))}
                />
              </div>
              <div>
                <label className="text-sm text-white/70">Reason</label>
                <input
                  type="text"
                  className="mt-1 w-full rounded-2xl border border-white/20 bg-white/5 p-3 text-white focus:outline-none"
                  value={overrideReason}
                  onChange={e => setOverrideReason(e.target.value)}
                />
              </div>
              <Button type="submit" disabled={loading.override} className="w-full" variant="secondary">
                {loading.override ? "Sending..." : "Apply override"}
              </Button>
              {overrideStatus && <p className="text-sm text-white/60">{overrideStatus}</p>}
            </form>
          </CardContent>
        </Card>
      </div>
    </section>
  );
};

export default AdaptiveControlCenter;
