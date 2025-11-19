import { Button } from "../components/ui/button";
import { Badge } from "../components/ui/badge";

type HeroProps = {
	timestamp: string;
	heartRate?: number;
};

const Hero = ({ timestamp, heartRate }: HeroProps) => (
	<section className="relative px-6 py-24 md:px-16 lg:px-28">
		<div className="max-w-5xl">
			<Badge className="mb-6">Beat Suite Prototype</Badge>
			<h1 className="font-display text-4xl leading-tight text-white md:text-6xl">
				AI-guided light and music therapy for calmer hospital nights.
			</h1>
			<p className="mt-6 max-w-2xl text-lg text-white/70">
				Beat Suite fuses wearable signals, nurse expertise, and circadian
				science so every patient room can gently adapt in real time.
			</p>
		</div>
	</section>
);

export default Hero;
