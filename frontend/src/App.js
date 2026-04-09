import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import CARProof from "@/components/CARProof";
import RedTeamAdmin from "@/components/RedTeamAdmin";
import FederationAdmin from "@/components/FederationAdmin";
import KatlasGovernance from "@/components/KatlasGovernance";
import { PassengerDecisionDemo, AssistedTravelDemo } from "@/components/PassengerDecision";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<CARProof />} />
        <Route path="/admin/redteam" element={<RedTeamAdmin />} />
        <Route path="/admin/federation" element={<FederationAdmin />} />
        <Route path="/passenger" element={<PassengerDecisionDemo />} />
        <Route path="/passenger/assisted" element={<AssistedTravelDemo />} />
        <Route path="/governance" element={<KatlasGovernance />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
