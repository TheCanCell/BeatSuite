import LiveCommandCenter from "../sections/LiveCommandCenter";
import AdaptiveControlCenter from "../sections/AdaptiveControlCenter";
import SafetyPrivacy from "../sections/SafetyPrivacy";
import type { PatientState } from "../types";

type CommandCenterProps = {
	state: PatientState;
	error: string | null;
	defaultMrn: string;
};

const CommandCenter = ({ state, error, defaultMrn }: CommandCenterProps) => (
	<>
		<section className="px-6 pb-10 pt-24 md:px-16 lg:px-28">
			<p className="text-sm uppercase tracking-[0.35em] text-white/50">
				Clinician console
			</p>
			<h1 className="mt-4 font-display text-4xl text-white">
				Beat Suite Command Center
			</h1>
			<p className="mt-4 max-w-2xl text-white/70">
				Monitor streaming telemetry and push overrides or notes straight into
				the FastAPI brain. Use this view when working bedside or coordinating
				procedures.
			</p>
		</section>
		<LiveCommandCenter state={state} error={error} />
		<AdaptiveControlCenter mrn={defaultMrn} />
	</>
);

export default CommandCenter;
