import { Badge } from "../components/ui/badge";
import type { PatientState, Recommendation } from "../types";

const FALLBACK_SCENE: Recommendation = {
	patient_mrn: "MRN-001",
	summary:
		"Warm amber wash settles over the room while slow acoustic loops sync with the patient's breathing.",
	light_scene: "two-tone dusk",
	music_preset: "lofi-acoustic",
	confidence: 0.82,
	generated_at: new Date().toISOString(),
};

const SCENE_STYLES: Record<
	string,
	{ colors: [string, string]; brightness: number; mood: string }
> = {
	night: {
		colors: ["#1f1b2c", "#3b2d55"],
		brightness: 0.1,
		mood: "Melatonin safe",
	},
	morning: {
		colors: ["#23395d", "#f4a259"],
		brightness: 0.6,
		mood: "Sunrise boost",
	},
	"day-calming": {
		colors: ["#132b45", "#2a6f73"],
		brightness: 0.4,
		mood: "Gentle daylight",
	},
	"two-tone dusk": {
		colors: ["#211b3a", "#5c2c39"],
		brightness: 0.25,
		mood: "Dusk unwind",
	},
	soothe: {
		colors: ["#132d2f", "#1dd0c0"],
		brightness: 0.2,
		mood: "Breathing guide",
	},
	"deep-restorative": {
		colors: ["#0b111b", "#1e2450"],
		brightness: 0.08,
		mood: "Deep sleep",
	},
};

type PatientRoomSceneProps = {
	state: PatientState;
};

const MusicVisualizer = () => (
	<div className="mt-6 flex h-20 items-end gap-2">
		{[8, 12, 6, 14, 10].map((height, index) => (
			<span
				key={index}
				className="w-2 rounded-full bg-brand-teal/70 animate-pulse"
				style={{ height: `${height * 3}px`, animationDelay: `${index * 0.2}s` }}
			/>
		))}
	</div>
);

const AmbientLightCard = ({ scene }: { scene: Recommendation }) => {
	const styles = SCENE_STYLES[scene.light_scene] ?? {
		colors: ["#0f172a", "#1f2937"],
		brightness: 0.3,
		mood: "Custom scene",
	};
	const gradientStyle = {
		background: `linear-gradient(135deg, ${styles.colors[0]}, ${styles.colors[1]})`,
	};

	return (
		<div className="rounded-3xl p-6" style={gradientStyle}>
			<p className="text-xs uppercase tracking-[0.3em] text-white/60">
				LIGHT WASH
			</p>
			<p className="mt-2 text-3xl font-semibold text-white">
				{Math.round(styles.brightness * 100)}% brightness
			</p>
			<p className="text-white/70">{styles.mood}</p>
			<div className="mt-6 h-2 w-full rounded-full bg-white/20">
				<div
					className="h-2 rounded-full bg-brand-amber"
					style={{ width: `${styles.brightness * 100}%` }}
				/>
			</div>
		</div>
	);
};

const PatientRoomScene = ({ state }: PatientRoomSceneProps) => {
	const sensor = state.latest_sensor;
	const scene = state.recent_recommendations[0] ?? FALLBACK_SCENE;
	const streamingLabel = sensor
		? `Last packet ${new Date(sensor.recorded_at).toLocaleTimeString()}`
		: "Awaiting wearable";

	return (
		<section className="px-6 py-20 md:px-16 lg:px-28">
			<div className="grid items-center gap-10 lg:grid-cols-1">
				<div className="space-y-4">
					<Badge className="bg-brand-teal/20 text-brand-teal">
						Patient Room
					</Badge>
					<h2 className="font-display text-3xl text-white">
						Live calming scene
					</h2>
					<p className="text-white/70">
						This is the view a patient perceives: lights fade with circadian
						intent while music adapts to heart rate and restlessness. The
						streaming indicator updates roughly every 8 seconds as the wearable
						sends telemetry.
					</p>
					<div className="mt-6 flex items-center gap-3 text-sm text-white/70">
						<span className="relative flex h-3 w-3">
							<span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-brand-teal opacity-75" />
							<span className="relative inline-flex h-3 w-3 rounded-full bg-brand-teal" />
						</span>
						<span>{streamingLabel}</span>
					</div>
				</div>
				<div className="rounded-[40px]">
					<AmbientLightCard scene={scene} />
					<div className="mt-8 grid gap-4 md:grid-cols-2">
						<div className="rounded-2xl border border-white/10 bg-white/5 p-4">
							<p className="text-xs uppercase tracking-[0.3em] text-white/50">
								HEART RATE
							</p>
							<p className="mt-2 text-3xl font-semibold text-white">
								{sensor?.heart_rate
									? `${sensor.heart_rate.toFixed(0)} bpm`
									: "--"}
							</p>
							<p className="text-sm text-white/50">
								HRV RMSSD{" "}
								{sensor?.hrv_rmssd ? sensor.hrv_rmssd.toFixed(0) : "--"}
							</p>
						</div>
						<div className="rounded-2xl border border-white/10 bg-white/5 p-4">
							<p className="text-xs uppercase tracking-[0.3em] text-white/50">
								MUSIC FLOW
							</p>
							<p className="mt-2 text-3xl font-semibold text-white">
								{scene.music_preset}
							</p>
							<p className="text-sm text-white/50">
								Tempo guided by breathing rate
							</p>
							<MusicVisualizer />
						</div>
					</div>
				</div>
			</div>
		</section>
	);
};

export default PatientRoomScene;
