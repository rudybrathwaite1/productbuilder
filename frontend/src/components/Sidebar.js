import { LayoutDashboard, Eye, Users, AlertTriangle, GitMerge, Table2, Workflow, Sparkles, FlaskConical, ShieldCheck, MessageSquare, Milestone, FileDown } from "lucide-react";
import { ScrollArea } from "@/components/ui/scroll-area";

const navItems = [
  { id: "overview", label: "Overview", icon: Eye },
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "milestones", label: "Milestones", icon: Milestone },
  { id: "stakeholders", label: "Stakeholders", icon: Users },
  { id: "painpoints", label: "Pain Points", icon: AlertTriangle },
  { id: "asis-flow", label: "As-Is Process Flow", icon: GitMerge },
  { id: "asis-mapping", label: "As-Is Field Mapping", icon: Table2 },
  { id: "tobe-flow", label: "To-Be Process Flow", icon: Workflow },
  { id: "tobe-mapping", label: "To-Be Field Mapping", icon: Table2 },
  { id: "tobe-enhancements", label: "Requirements", icon: Sparkles },
  { id: "uat", label: "UAT", icon: FlaskConical },
  { id: "gonogo", label: "Go / No-Go", icon: ShieldCheck },
  { id: "feedback", label: "Stakeholder Communications", icon: MessageSquare },
];

export const Sidebar = ({ activePanel, onNavigate, onExport }) => {
  return (
    <aside className="fixed left-0 top-0 h-full w-64 bg-[#0F172A] text-white flex flex-col border-r border-[#1E293B] z-50" data-testid="sidebar">
      <div className="px-5 pt-7 pb-6 border-b border-[#1E293B]">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-[#00D4C8] to-[#39D98A] flex items-center justify-center text-[#0F172A] font-bold text-sm font-['Outfit']">CAS</div>
          <div>
            <h1 className="text-base font-semibold tracking-tight font-['Outfit'] text-slate-100" data-testid="sidebar-title">CAS Enhancements</h1>
            <p className="text-xs text-slate-500 mt-0.5 font-medium">WebAdmit &rarr; Salesforce</p>
          </div>
        </div>
      </div>
      <ScrollArea className="flex-1 py-4">
        <nav className="flex flex-col gap-0.5 px-3" data-testid="sidebar-nav">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activePanel === item.id;
            return (
              <button key={item.id} onClick={() => onNavigate(item.id)} data-testid={`nav-${item.id}`}
                className={`flex items-center gap-3 px-3 py-2.5 text-sm font-medium rounded-lg transition-all duration-200 w-full text-left
                  ${isActive ? "bg-slate-800 text-white shadow-sm ring-1 ring-slate-700" : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/40"}`}>
                <Icon className="w-[18px] h-[18px] flex-shrink-0" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
      </ScrollArea>
      <div className="px-3 pb-3">
        <button onClick={onExport} data-testid="nav-export-prd"
          className="flex items-center gap-3 px-3 py-2.5 text-sm font-medium rounded-lg transition-all duration-200 w-full text-left text-slate-400 hover:text-slate-200 hover:bg-slate-800/40">
          <FileDown className="w-[18px] h-[18px] flex-shrink-0" />
          <span>Export PRD</span>
        </button>
      </div>
      <div className="px-5 py-4 border-t border-[#1E293B]">
        <p className="text-[11px] text-slate-600 font-medium">PRD v1.0 &middot; Integration Proposal</p>
      </div>
    </aside>
  );
};
