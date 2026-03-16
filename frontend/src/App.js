import { useState } from "react";
import "@/App.css";
import { Sidebar } from "@/components/Sidebar";
import { OverviewPanel } from "@/components/OverviewPanel";
import { PainPointsPanel } from "@/components/PainPointsPanel";
import { AsIsModelPanel } from "@/components/AsIsModelPanel";
import { ToBeModelPanel } from "@/components/ToBeModelPanel";
import { StakeholderFeedbackPanel } from "@/components/StakeholderFeedbackPanel";
import { CurrentFieldMapping } from "@/components/CurrentFieldMapping";
import { EnhancementsMapping } from "@/components/EnhancementsMapping";
import { RequirementsPanel } from "@/components/RequirementsPanel";

const panels = {
  overview: OverviewPanel,
  painpoints: PainPointsPanel,
  asis: AsIsModelPanel,
  "asis-mapping": CurrentFieldMapping,
  tobe: ToBeModelPanel,
  "tobe-enhancements": EnhancementsMapping,
  feedback: StakeholderFeedbackPanel,
  requirements: RequirementsPanel,
};

function App() {
  const [activePanel, setActivePanel] = useState("overview");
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
