import Hero from "../sections/Hero";
import PatientRoomScene from "../sections/PatientRoomScene";
import HowItWorks from "../sections/HowItWorks";
import ClinicalPanel from "../sections/ClinicalPanel";
import DataStories from "../sections/DataStories";
import type { PatientState } from "../types";

type LandingProps = {
	timestamp: string;
	state: PatientState;
	error: string | null;
	defaultMrn: string;
};

const Landing = ({ timestamp, state, error, defaultMrn }: LandingProps) => (
	<>
		<Hero timestamp={timestamp} heartRate={state.latest_sensor?.heart_rate} />
		<PatientRoomScene state={state} />
	</>
);

export default Landing;
