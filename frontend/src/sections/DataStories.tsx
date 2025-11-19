import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/card";
import type { Recommendation } from "../types";

const stats = [
  { label: "Night awakenings", value: "-32%", detail: "rooms with Beat Suite" },
  { label: "Nurse satisfaction", value: "+2.1", detail: "comfort score delta" },
  { label: "Sleep minutes", value: "+48", detail: "avg increase per stay" }
];

type DataStoriesProps = {
  recommendations: Recommendation[];
};

const DataStories = ({ recommendations }: DataStoriesProps) => (
  <section className="px-6 py-20 md:px-16 lg:px-28">
    <div className="grid gap-8 md:grid-cols-2">
      <Card>
        <CardHeader>
          <CardTitle>Story-driven analytics</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-white/70">
            Every decision is tied back to physiology + nurse inputs. Beat Suite stores full provenance so quality teams can audit light and audio interventions, correlate with medications, and export anonymized trends.
          </p>
          <div className="mt-6 space-y-3 text-sm text-white/60">
            {recommendations.slice(0, 3).map(rec => (
              <div key={rec.generated_at} className="rounded-2xl border border-white/10 bg-white/5 p-4">
                <p className="text-xs uppercase tracking-[0.2em] text-white/40">{new Date(rec.generated_at).toLocaleTimeString()}</p>
                <p className="text-brand-teal">{rec.light_scene} - {rec.music_preset}</p>
                <p>{rec.summary}</p>
              </div>
            ))}
            {recommendations.length === 0 && <p>No control decisions have been recorded yet.</p>}
          </div>
        </CardContent>
      </Card>
      <div className="grid gap-4 sm:grid-cols-3">
        {stats.map(stat => (
          <div key={stat.label} className="rounded-3xl border border-white/10 bg-gradient-to-b from-white/10 to-white/5 p-6 text-center">
            <p className="text-3xl font-semibold text-brand-teal">{stat.value}</p>
            <p className="mt-1 text-xs uppercase tracking-[0.2em] text-white/60">{stat.label}</p>
            <p className="mt-2 text-sm text-white/50">{stat.detail}</p>
          </div>
        ))}
      </div>
    </div>
  </section>
);

export default DataStories;
