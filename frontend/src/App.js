import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import CARProof from "@/components/CARProof";
import RedTeamAdmin from "@/components/RedTeamAdmin";
import FederationAdmin from "@/components/FederationAdmin";
import KatlasGovernance from "@/components/KatlasGovernance";
import { PassengerDecisionDemo, AssistedTravelDemo } from "@/components/PassengerDecision";
import { DemoLanding, TravelDemo, PatientDemo, CPSDemo } from "@/components/Governance";
import ChangeManagementDemo from "@/components/Governance/ChangeManagementDemo";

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
        <Route path="/demos" element={<DemoLanding />} />
        <Route path="/demos/travel" element={<TravelDemo />} />
        <Route path="/demos/patient" element={<PatientDemo />} />
        <Route path="/demos/cps" element={<CPSDemo />} />
        <Route path="/demos/change" element={<ChangeManagementDemo />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
