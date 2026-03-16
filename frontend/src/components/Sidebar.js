import { useState } from "react";
import { LayoutDashboard, AlertCircle, GitMerge, Workflow, MessageSquare, ChevronDown, Table2, Sparkles, ClipboardList } from "lucide-react";
import { ScrollArea } from "@/components/ui/scroll-area";

const navItems = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "painpoints", label: "Pain Points", icon: AlertCircle },
  {
    id: "asis",
    label: "As-Is Model",
    icon: GitMerge,
    children: [
      { id: "asis", label: "Process Flow" },
      { id: "asis-mapping", label: "Current Field Mapping", icon: Table2 },
    ],
  },
  {
    id: "tobe",
    label: "To-Be Model",
    icon: Workflow,
    children: [
      { id: "tobe", label: "Process Flow" },
      { id: "tobe-enhancements", label: "Enhancements", icon: Sparkles },
    ],
  },
  { id: "feedback", label: "Stakeholder Feedback", icon: MessageSquare },
  { id: "requirements", label: "Requirements", icon: ClipboardList },
];

export const Sidebar = ({ activePanel, onNavigate }) => {
  const [expanded, setExpanded] = useState({});

  const toggleExpand = (id) => {
    setExpanded((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const isChildActive = (item) => {
    if (!item.children) return false;
    return item.children.some((c) => c.id === activePanel);
  };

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
            const hasChildren = !!item.children;
            const isExpanded = expanded[item.id] || isChildActive(item);
            const isActive = activePanel === item.id && !hasChildren;
            const isParentActive = hasChildren && isChildActive(item);

            return (
              <div key={item.id}>
                <button
                  onClick={() => {
                    if (hasChildren) {
                      toggleExpand(item.id);
                      // Navigate to the first child if not already on a child
                      if (!isChildActive(item)) {
                        onNavigate(item.children[0].id);
                      }
                    } else {
                      onNavigate(item.id);
                    }
                  }}
                  data-testid={`nav-${item.id}`}
                  className={`
                    flex items-center gap-3 px-3 py-2.5 text-sm font-medium rounded-lg transition-all duration-200 w-full text-left
                    ${isActive || isParentActive
                      ? "bg-slate-800 text-white shadow-sm ring-1 ring-slate-700"
                      : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/40"
                    }
                  `}
                >
                  <Icon className="w-[18px] h-[18px] flex-shrink-0" />
                  <span className="flex-1">{item.label}</span>
                  {hasChildren && (
                    <ChevronDown
                      className={`w-4 h-4 transition-transform duration-200 ${isExpanded ? "rotate-180" : ""}`}
                    />
                  )}
                </button>

                {/* Sub-items */}
                {hasChildren && isExpanded && (
                  <div className="ml-4 mt-0.5 flex flex-col gap-0.5 border-l border-slate-700/50 pl-3">
                    {item.children.map((child) => {
                      const ChildIcon = child.icon;
                      const isChildItemActive = activePanel === child.id;
                      return (
                        <button
                          key={child.id}
                          onClick={() => onNavigate(child.id)}
                          data-testid={`nav-${child.id}`}
                          className={`
                            flex items-center gap-2.5 px-3 py-2 text-xs font-medium rounded-md transition-all duration-200 w-full text-left
                            ${isChildItemActive
                              ? "bg-slate-800/80 text-white"
                              : "text-slate-500 hover:text-slate-300 hover:bg-slate-800/30"
                            }
                          `}
                        >
                          {ChildIcon && <ChildIcon className="w-3.5 h-3.5 flex-shrink-0" />}
                          <span>{child.label}</span>
                        </button>
                      );
                    })}
                  </div>
                )}
              </div>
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
