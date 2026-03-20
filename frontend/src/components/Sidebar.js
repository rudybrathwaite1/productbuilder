import { LayoutDashboard, Eye, Users, AlertTriangle, GitMerge, Table2, Workflow, Sparkles, FlaskConical, ShieldCheck, MessageSquare, Milestone, FileDown, PanelLeftClose, PanelLeftOpen, BarChart3 } from "lucide-react";
import { ScrollArea } from "@/components/ui/scroll-area";

const navItems = [
  { id: "overview", label: "Overview", icon: Eye },
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "milestones", label: "Milestones", icon: Milestone },
  { id: "stakeholders", label: "Stakeholders", icon: Users },
  { id: "painpoints", label: "Pain Points", icon: AlertTriangle },
  { id: "asis-flow", label: "As-Is Experience Model", icon: GitMerge },
  { id: "tobe-flow", label: "To-Be Experience Model", icon: Workflow },
  { id: "tobe-mapping", label: "To-Be Field Mapping", icon: Table2 },
  { id: "tobe-enhancements", label: "Requirements", icon: Sparkles },
  { id: "uat", label: "UAT", icon: FlaskConical },
  { id: "gonogo", label: "Go / No-Go", icon: ShieldCheck },
  { id: "feedback", label: "Stakeholder Communications", icon: MessageSquare },
  { id: "quadchart", label: "Quad Chart", icon: BarChart3 },
];

export const Sidebar = ({ activePanel, onNavigate, onExport, collapsed, onToggle }) => {
  return (
    <aside className={`fixed left-0 top-0 h-full bg-[#0F172A] text-white flex flex-col border-r border-[#1E293B] z-50 transition-all duration-300 ${collapsed ? "w-16" : "w-64"}`} data-testid="sidebar">
      {/* Header */}
      <div className={`pt-5 pb-4 border-b border-[#1E293B] ${collapsed ? "px-3" : "px-5"}`}>
        <div className="flex items-center justify-between">
          <div className={`flex items-center ${collapsed ? "justify-center w-full" : "gap-3"}`}>
            <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-[#00D4C8] to-[#39D98A] flex items-center justify-center text-[#0F172A] font-bold text-sm font-['Outfit'] flex-shrink-0">PB</div>
            {!collapsed && (
              <div>
                <h1 className="text-base font-semibold tracking-tight font-['Outfit'] text-slate-100" data-testid="sidebar-title">Product Builder</h1>
                <p className="text-xs text-slate-500 mt-0.5 font-medium">Product Lifecycle Management</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Collapse toggle */}
      <div className={`px-3 pt-3 ${collapsed ? "flex justify-center" : ""}`}>
        <button onClick={onToggle} data-testid="sidebar-toggle"
          className="flex items-center justify-center w-8 h-8 rounded-lg text-slate-500 hover:text-slate-200 hover:bg-slate-800/60 transition-all">
          {collapsed ? <PanelLeftOpen className="w-4 h-4" /> : <PanelLeftClose className="w-4 h-4" />}
        </button>
      </div>

      {/* Nav items */}
      <ScrollArea className="flex-1 py-2">
        <nav className={`flex flex-col gap-0.5 ${collapsed ? "px-2" : "px-3"}`} data-testid="sidebar-nav">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activePanel === item.id;
            return (
              <button key={item.id} onClick={() => onNavigate(item.id)} data-testid={`nav-${item.id}`} title={collapsed ? item.label : undefined}
                className={`flex items-center ${collapsed ? "justify-center" : "gap-3"} ${collapsed ? "px-0 py-2.5" : "px-3 py-2.5"} text-sm font-medium rounded-lg transition-all duration-200 w-full text-left
                  ${isActive ? "bg-slate-800 text-white shadow-sm ring-1 ring-slate-700" : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/40"}`}>
                <Icon className="w-[18px] h-[18px] flex-shrink-0" />
                {!collapsed && <span className="truncate">{item.label}</span>}
              </button>
            );
          })}
        </nav>
      </ScrollArea>

      {/* Export PRD */}
      <div className={`pb-3 ${collapsed ? "px-2" : "px-3"}`}>
        <button onClick={onExport} data-testid="nav-export-prd" title={collapsed ? "Export PRD" : undefined}
          className={`flex items-center ${collapsed ? "justify-center" : "gap-3"} ${collapsed ? "px-0 py-2.5" : "px-3 py-2.5"} text-sm font-medium rounded-lg transition-all duration-200 w-full text-left text-slate-400 hover:text-slate-200 hover:bg-slate-800/40`}>
          <FileDown className="w-[18px] h-[18px] flex-shrink-0" />
          {!collapsed && <span>Export PRD</span>}
        </button>
      </div>

      {/* Footer */}
      {!collapsed && (
        <div className="px-5 py-4 border-t border-[#1E293B]">
          <p className="text-[11px] text-slate-600 font-medium">PRD v1.0 &middot; Consent Compliance</p>
        </div>
      )}
    </aside>
  );
};
