import { useState } from "react";
import "@/App.css";
import { Sidebar } from "@/components/Sidebar";
import { OverviewPanel } from "@/components/OverviewPanel";
import { PainPointsPanel } from "@/components/PainPointsPanel";
import { AsIsFieldMapping } from "@/components/AsIsFieldMapping";
import { ToBeEnhancements } from "@/components/ToBeEnhancements";
import { StakeholderFeedbackPanel } from "@/components/StakeholderFeedbackPanel";
import { RequirementsPanel } from "@/components/RequirementsPanel";

const panels = {
  overview: OverviewPanel,
  painpoints: PainPointsPanel,
  asis: AsIsFieldMapping,
  tobe: ToBeEnhancements,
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
