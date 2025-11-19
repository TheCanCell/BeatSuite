import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/card";

const cards = [
  {
    title: "Pain & comfort",
    items: ["NRS + FLACC trends", "Nurse override log", "Analgesia windows"]
  },
  {
    title: "Sleep hygiene",
    items: ["Sleep continuity", "Fragmentation risk", "Circadian alignment"]
  },
  {
    title: "Environment",
    items: ["Light intensity guard rails", "Photo-sensitivity safety", "Music personalization"]
  }
];

const ClinicalPanel = () => (
  <section className="px-6 py-20 md:px-16 lg:px-28">
    <div className="mx-auto max-w-5xl text-center">
      <p className="text-white/60">For clinicians & operations</p>
      <h2 className="mt-3 font-display text-3xl text-white">Clinical-grade control and audit trail.</h2>
    </div>
    <div className="mt-12 grid gap-6 md:grid-cols-3">
      {cards.map(card => (
        <Card key={card.title}>
          <CardHeader>
            <CardTitle>{card.title}</CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2 text-sm text-white/70">
              {card.items.map(item => (
                <li key={item} className="flex items-center gap-2">
                  <span className="h-1.5 w-1.5 rounded-full bg-brand-teal" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      ))}
    </div>
  </section>
);

export default ClinicalPanel;
