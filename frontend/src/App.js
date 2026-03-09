import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import CARProof from "@/components/CARProof";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<CARProof />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
