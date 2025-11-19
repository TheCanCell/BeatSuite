import { useEffect, useState } from "react";
import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
import Footer from "./sections/Footer";
import { useBeatSuiteState } from "./hooks/useBeatSuiteState";
import Landing from "./pages/Landing";
import CommandCenter from "./pages/CommandCenter";

const DEFAULT_PATIENT = "MRN-001";

function App() {
	const [timestamp, setTimestamp] = useState<string>("");
	const { state, error } = useBeatSuiteState(DEFAULT_PATIENT);

	useEffect(() => {
		setTimestamp(new Date().toISOString());
	}, []);

	return (
		<BrowserRouter>
			<div className="min-h-screen bg-gradient-to-b from-brand-dark via-brand-deep to-black text-white">
				<nav className="flex justify-center gap-8 border-b border-white/10 bg-black/20 py-4 text-sm text-white/70">
					<Link to="/" className="hover:text-white">
						Experience Beat Suite
					</Link>
					<Link to="/command" className="hover:text-white">
						Nurse Command Center
					</Link>
				</nav>
				<Routes>
					<Route
						path="/"
						element={<Landing timestamp={timestamp} state={state} error={error} defaultMrn={DEFAULT_PATIENT} />}
					/>
					<Route path="/command" element={<CommandCenter state={state} error={error} defaultMrn={DEFAULT_PATIENT} />} />
				</Routes>
				<Footer />
			</div>
		</BrowserRouter>
	);
}

export default App;
