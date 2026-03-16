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
import { Button } from "@/components/ui/button";
import { FileDown, FileText, X } from "lucide-react";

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
};

function App() {
  const [activePanel, setActivePanel] = useState("overview");
  const [showExportModal, setShowExportModal] = useState(false);
  const ActiveComponent = panels[activePanel];

  return (
    <div className="flex min-h-screen" data-testid="app-container">
      <Sidebar activePanel={activePanel} onNavigate={setActivePanel} onExport={() => setShowExportModal(true)} />
      <main className="ml-64 flex-1 bg-[#F8FAFC] min-h-screen">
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
              <Button className="flex-1 bg-[#0F172A] hover:bg-slate-800 text-white" data-testid="export-pdf-btn">
                <FileDown className="w-4 h-4 mr-2" />PDF
              </Button>
              <Button className="flex-1 bg-[#0F172A] hover:bg-slate-800 text-white" data-testid="export-word-btn">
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
