import { Shield, Lock, AlertOctagon, Activity } from "lucide-react";

const pillars = [
  {
    title: "Clinical guard rails",
    description: "Brightness, color temperature, and decibel caps baked into every scene for epilepsy-safe lighting.",
    icon: Shield
  },
  {
    title: "Privacy-first",
    description: "No identity leaves the hospital. All telemetry stays within the FastAPI + Prisma boundary.",
    icon: Lock
  },
  {
    title: "Manual override",
    description: "Nurses pause or pin a scene for procedures with a single tap.",
    icon: AlertOctagon
  },
  {
    title: "Transparent AI",
    description: "LangChain narratives explain why Beat Suite picked each playlist + lighting change.",
    icon: Activity
  }
];

const SafetyPrivacy = () => (
  <section className="px-6 py-20 md:px-16 lg:px-28">
    <div className="max-w-4xl text-center">
      <p className="text-sm uppercase tracking-[0.3em] text-white/50">Safety & trust</p>
      <h2 className="mt-3 font-display text-3xl">Designed for clinicians, built for hospital compliance.</h2>
    </div>
    <div className="mt-12 grid gap-6 md:grid-cols-2">
      {pillars.map(pillar => (
        <div key={pillar.title} className="rounded-3xl border border-white/10 bg-white/5 p-6">
          <pillar.icon className="h-8 w-8 text-brand-teal" />
          <h3 className="mt-4 text-xl font-semibold">{pillar.title}</h3>
          <p className="mt-2 text-white/70">{pillar.description}</p>
        </div>
      ))}
    </div>
  </section>
);

export default SafetyPrivacy;
