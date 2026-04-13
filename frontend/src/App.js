import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Landing from "@/components/RWI/Landing";
import ScenarioDemo from "@/components/RWI/ScenarioDemo";
import EvidencePackView from "@/components/RWI/EvidencePackView";
import GuidedTour from "@/components/RWI/GuidedTour";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/scenario" element={<ScenarioDemo />} />
        <Route path="/evidence" element={<EvidencePackView />} />
        <Route path="/tour" element={<GuidedTour />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
