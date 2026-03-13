import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import CARProof from "@/components/CARProof";
import RedTeamAdmin from "@/components/RedTeamAdmin";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<CARProof />} />
        <Route path="/admin/redteam" element={<RedTeamAdmin />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
