import { LayoutDashboard, AlertCircle, GitMerge, Workflow, MessageSquare, ClipboardList } from "lucide-react";
import { ScrollArea } from "@/components/ui/scroll-area";

const navItems = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "painpoints", label: "Pain Points", icon: AlertCircle },
  { id: "asis", label: "As-Is Field Mapping", icon: GitMerge },
  { id: "tobe", label: "To-Be Enhancements", icon: Workflow },
  { id: "feedback", label: "Stakeholder Feedback", icon: MessageSquare },
  { id: "requirements", label: "Requirements", icon: ClipboardList },
];

export const Sidebar = ({ activePanel, onNavigate }) => {
  return (
    <aside
      className="fixed left-0 top-0 h-full w-64 bg-[#0F172A] text-white flex flex-col border-r border-[#1E293B] z-50"
      data-testid="sidebar"
    >
      {/* Logo area */}
      <div className="px-5 pt-7 pb-6 border-b border-[#1E293B]">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-[#00D4C8] to-[#39D98A] flex items-center justify-center text-[#0F172A] font-bold text-sm font-['Outfit']">
            CAS
          </div>
          <div>
            <h1 className="text-base font-semibold tracking-tight font-['Outfit'] text-slate-100" data-testid="sidebar-title">
              CAS Enhancements
            </h1>
            <p className="text-xs text-slate-500 mt-0.5 font-medium">
              WebAdmit &rarr; Salesforce
            </p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <ScrollArea className="flex-1 py-4">
        <nav className="flex flex-col gap-0.5 px-3" data-testid="sidebar-nav">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activePanel === item.id;
            return (
              <button
                key={item.id}
                onClick={() => onNavigate(item.id)}
                data-testid={`nav-${item.id}`}
                className={`
                  flex items-center gap-3 px-3 py-2.5 text-sm font-medium rounded-lg transition-all duration-200 w-full text-left
                  ${isActive
                    ? "bg-slate-800 text-white shadow-sm ring-1 ring-slate-700"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/40"
                  }
                `}
              >
                <Icon className="w-[18px] h-[18px] flex-shrink-0" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
      </ScrollArea>

      {/* Footer */}
      <div className="px-5 py-4 border-t border-[#1E293B]">
        <p className="text-[11px] text-slate-600 font-medium">
          PRD v1.0 &middot; Integration Proposal
        </p>
      </div>
    </aside>
  );
};
