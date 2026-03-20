import { useState } from "react";
import "@/App.css";
import { Sidebar } from "@/components/Sidebar";
import { DashboardPanel } from "@/components/DashboardPanel";
import { MilestonesPanel } from "@/components/MilestonesPanel";
import { OverviewPanel } from "@/components/OverviewPanel";
import { StakeholdersPanel } from "@/components/StakeholdersPanel";
import { PainPointsPanel } from "@/components/PainPointsPanel";
import { AsIsProcessFlow } from "@/components/AsIsProcessFlow";
import { AsIsFieldMapping } from "@/components/AsIsFieldMapping";
import { ToBeProcessFlow } from "@/components/ToBeProcessFlow";
import { ToBeFieldMapping } from "@/components/ToBeFieldMapping";
import { RequirementsPanel } from "@/components/RequirementsPanel";
import { UATPanel } from "@/components/UATPanel";
import { GoNoGoPanel } from "@/components/GoNoGoPanel";
import { StakeholderFeedbackPanel } from "@/components/StakeholderFeedbackPanel";
import { QuadChartPanel } from "@/components/QuadChartPanel";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { FileDown, FileText, X, Lock } from "lucide-react";

const panels = {
  overview: OverviewPanel,
  dashboard: DashboardPanel,
  milestones: MilestonesPanel,
  stakeholders: StakeholdersPanel,
  painpoints: PainPointsPanel,
  "asis-flow": AsIsProcessFlow,
  "asis-mapping": AsIsFieldMapping,
  "tobe-flow": ToBeProcessFlow,
  "tobe-mapping": ToBeFieldMapping,
  "tobe-enhancements": RequirementsPanel,
  uat: UATPanel,
  gonogo: GoNoGoPanel,
  feedback: StakeholderFeedbackPanel,
  quadchart: QuadChartPanel,
};

const LoginPage = ({ onLogin }) => {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (username === "2026Consent" && password === "Consent2026USA") {
      sessionStorage.setItem("cas_auth", "true");
      onLogin();
    } else {
      setError("Invalid username or password");
    }
  };

  return (
    <div className="min-h-screen bg-[#0F172A] flex items-center justify-center" data-testid="login-page">
      <div className="w-full max-w-sm mx-4">
        <div className="text-center mb-8">
          <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-[#00D4C8] to-[#39D98A] flex items-center justify-center mx-auto mb-4">
            <span className="text-[#0F172A] font-bold text-xl font-['Outfit']">PC</span>
          </div>
          <h1 className="text-2xl font-bold text-white font-['Outfit']">Prospect Consent</h1>
          <p className="text-sm text-slate-400 mt-1">Student Consent Compliance Initiative</p>
        </div>
        <div className="bg-white rounded-xl shadow-2xl p-6">
          <div className="flex items-center gap-2 mb-5">
            <Lock className="w-4 h-4 text-slate-400" />
            <h2 className="text-sm font-semibold text-slate-700">Sign in to continue</h2>
          </div>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="text-xs font-medium text-slate-500 mb-1.5 block">Username</label>
              <Input value={username} onChange={(e) => { setUsername(e.target.value); setError(""); }} placeholder="Enter username" autoFocus data-testid="login-username" />
            </div>
            <div>
              <label className="text-xs font-medium text-slate-500 mb-1.5 block">Password</label>
              <Input type="password" value={password} onChange={(e) => { setPassword(e.target.value); setError(""); }} placeholder="Enter password" data-testid="login-password" />
            </div>
            {error && <p className="text-xs text-red-500 font-medium" data-testid="login-error">{error}</p>}
            <Button type="submit" className="w-full bg-[#0F172A] hover:bg-slate-800 text-white" data-testid="login-submit">Sign In</Button>
          </form>
        </div>
      </div>
    </div>
  );
};

function App() {
  const [authed, setAuthed] = useState(() => sessionStorage.getItem("cas_auth") === "true");
  const [activePanel, setActivePanel] = useState("overview");
  const [showExportModal, setShowExportModal] = useState(false);
  const [collapsed, setCollapsed] = useState(false);

  if (!authed) return <LoginPage onLogin={() => setAuthed(true)} />;

  const ActiveComponent = panels[activePanel];

  return (
    <div className="flex min-h-screen" data-testid="app-container">
      <Sidebar activePanel={activePanel} onNavigate={setActivePanel} onExport={() => setShowExportModal(true)} collapsed={collapsed} onToggle={() => setCollapsed((c) => !c)} />
      <main className={`flex-1 bg-[#F8FAFC] min-h-screen transition-all duration-300 ${collapsed ? "ml-16" : "ml-64"}`}>
        <div key={activePanel} className="panel-enter p-8 md:p-12 max-w-7xl">
          <ActiveComponent />
        </div>
      </main>

      {showExportModal && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center bg-black/50" data-testid="export-modal-overlay">
          <div className="bg-white rounded-xl shadow-xl max-w-md w-full mx-4 p-6" data-testid="export-modal">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-teal-50 flex items-center justify-center">
                  <FileDown className="w-5 h-5 text-[#00D4C8]" />
                </div>
                <h3 className="text-lg font-semibold text-slate-800 font-['Outfit']">Export PRD</h3>
              </div>
              <button onClick={() => setShowExportModal(false)} className="text-slate-400 hover:text-slate-600 transition-colors" data-testid="export-modal-close">
                <X className="w-5 h-5" />
              </button>
            </div>
            <p className="text-sm text-slate-600 leading-relaxed mb-6">
              Would you like to export this project application as a PRD? Click the options below to select either PDF or Word Document.
            </p>
            <div className="flex gap-3">
              <Button className="flex-1 bg-[#0F172A] hover:bg-slate-800 text-white" data-testid="export-pdf-btn"
                onClick={() => { window.open(`${process.env.REACT_APP_BACKEND_URL}/api/export/pdf`, "_blank"); setShowExportModal(false); }}>
                <FileDown className="w-4 h-4 mr-2" />PDF
              </Button>
              <Button className="flex-1 bg-[#0F172A] hover:bg-slate-800 text-white" data-testid="export-word-btn"
                onClick={() => { window.open(`${process.env.REACT_APP_BACKEND_URL}/api/export/word`, "_blank"); setShowExportModal(false); }}>
                <FileText className="w-4 h-4 mr-2" />Word Document
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
