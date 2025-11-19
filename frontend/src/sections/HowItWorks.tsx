const steps = [
  {
    title: "Sense",
    description: "Wearables stream HR, HRV, movement plus nurse context every 45s.",
    icon: "HR"
  },
  {
    title: "Interpret",
    description: "FastAPI brain fuses LangChain reasoning with clinical guard rails.",
    icon: "AI"
  },
  {
    title: "Transform",
    description: "Smart lights + music respond with circadian-safe scenes.",
    icon: "LX"
  }
];

const HowItWorks = () => (
  <section className="px-6 py-20 md:px-16 lg:px-28">
    <h2 className="text-center font-display text-3xl text-white md:text-4xl">How Beat Suite works</h2>
    <div className="mt-12 grid gap-8 md:grid-cols-3">
      {steps.map(step => (
        <div key={step.title} className="rounded-3xl border border-white/10 bg-white/5 p-8 text-center shadow-xl">
          <div className="text-4xl font-semibold text-brand-teal">{step.icon}</div>
          <h3 className="mt-4 text-xl font-semibold">{step.title}</h3>
          <p className="mt-2 text-base text-white/70">{step.description}</p>
        </div>
      ))}
    </div>
  </section>
);

export default HowItWorks;
