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

const panels = {
  dashboard: DashboardPanel,
  milestones: MilestonesPanel,
  overview: OverviewPanel,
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
  const [activePanel, setActivePanel] = useState("dashboard");
  const ActiveComponent = panels[activePanel];

  return (
    <div className="flex min-h-screen" data-testid="app-container">
      <Sidebar activePanel={activePanel} onNavigate={setActivePanel} />
      <main className="ml-64 flex-1 bg-[#F8FAFC] min-h-screen">
        <div key={activePanel} className="panel-enter p-8 md:p-12 max-w-7xl">
          <ActiveComponent />
        </div>
      </main>
    </div>
  );
}

export default App;
