import { LayoutDashboard, Eye, Users, AlertTriangle, GitMerge, Table2, Workflow, Sparkles, FlaskConical, ShieldCheck, MessageSquare, Milestone, FileDown, PanelLeftClose, PanelLeftOpen, BarChart3, Package, Settings, LogOut, ChevronLeft } from "lucide-react";
import { ScrollArea } from "@/components/ui/scroll-area";
import { useAuth } from "@/contexts/AuthContext";

const productNavItems = [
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

export const Sidebar = ({ activePanel, onNavigate, onExport, collapsed, onToggle, selectedProduct, isAdmin, user }) => {
  const { logout, selectProduct } = useAuth();

  const handleBackToProducts = () => {
    selectProduct(null);
    onNavigate('myproducts');
  };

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

      {/* Selected Product Indicator */}
      {selectedProduct && !collapsed && (
        <div className="px-3 py-3">
          <button 
            onClick={handleBackToProducts}
            className="w-full flex items-center gap-2 px-3 py-2 bg-[#00D4C8]/10 border border-[#00D4C8]/30 rounded-lg text-left hover:bg-[#00D4C8]/20 transition-colors"
            data-testid="current-product-badge"
          >
            <ChevronLeft className="w-4 h-4 text-[#00D4C8]" />
            <div className="flex-1 min-w-0">
              <p className="text-xs text-[#00D4C8] font-medium">Current Product</p>
              <p className="text-sm text-white font-semibold truncate">{selectedProduct.name}</p>
            </div>
          </button>
        </div>
      )}

      {/* Nav items */}
      <ScrollArea className="flex-1 py-2">
        <nav className={`flex flex-col gap-0.5 ${collapsed ? "px-2" : "px-3"}`} data-testid="sidebar-nav">
          {/* My Products - Always visible */}
          <button onClick={() => onNavigate('myproducts')} data-testid="nav-myproducts" title={collapsed ? "My Products" : undefined}
            className={`flex items-center ${collapsed ? "justify-center" : "gap-3"} ${collapsed ? "px-0 py-2.5" : "px-3 py-2.5"} text-sm font-medium rounded-lg transition-all duration-200 w-full text-left
              ${activePanel === 'myproducts' ? "bg-slate-800 text-white shadow-sm ring-1 ring-slate-700" : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/40"}`}>
            <Package className="w-[18px] h-[18px] flex-shrink-0" />
            {!collapsed && <span className="truncate">My Products</span>}
          </button>

          {/* Admin Panel - Only for admins */}
          {isAdmin && (
            <button onClick={() => onNavigate('admin')} data-testid="nav-admin" title={collapsed ? "Admin Panel" : undefined}
              className={`flex items-center ${collapsed ? "justify-center" : "gap-3"} ${collapsed ? "px-0 py-2.5" : "px-3 py-2.5"} text-sm font-medium rounded-lg transition-all duration-200 w-full text-left
                ${activePanel === 'admin' ? "bg-slate-800 text-white shadow-sm ring-1 ring-slate-700" : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/40"}`}>
              <Settings className="w-[18px] h-[18px] flex-shrink-0" />
              {!collapsed && <span className="truncate">Admin Panel</span>}
            </button>
          )}

          {/* Separator */}
          {selectedProduct && (
            <div className={`my-2 ${collapsed ? "mx-1" : "mx-0"}`}>
              <div className="h-px bg-slate-800" />
              {!collapsed && <p className="text-[10px] text-slate-600 font-semibold uppercase tracking-wider mt-3 mb-1 px-3">Product Management</p>}
            </div>
          )}

          {/* Product-specific nav items - Only when a product is selected */}
          {selectedProduct && productNavItems.map((item) => {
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

      {/* Export PRD - Only when product selected */}
      {selectedProduct && (
        <div className={`pb-3 ${collapsed ? "px-2" : "px-3"}`}>
          <button onClick={onExport} data-testid="nav-export-prd" title={collapsed ? "Export PRD" : undefined}
            className={`flex items-center ${collapsed ? "justify-center" : "gap-3"} ${collapsed ? "px-0 py-2.5" : "px-3 py-2.5"} text-sm font-medium rounded-lg transition-all duration-200 w-full text-left text-slate-400 hover:text-slate-200 hover:bg-slate-800/40`}>
            <FileDown className="w-[18px] h-[18px] flex-shrink-0" />
            {!collapsed && <span>Export PRD</span>}
          </button>
        </div>
      )}

      {/* User Info & Logout */}
      <div className={`border-t border-[#1E293B] ${collapsed ? "px-2 py-3" : "px-3 py-3"}`}>
        {!collapsed && user && (
          <div className="flex items-center gap-3 px-3 py-2 mb-2">
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-[#00D4C8] to-[#39D98A] flex items-center justify-center text-[#0F172A] text-xs font-bold">
              {user.name?.charAt(0) || 'U'}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-slate-200 truncate">{user.name}</p>
              <p className="text-xs text-slate-500 truncate">{user.role === 'admin' ? 'Administrator' : user.role === 'product_manager' ? 'Product Manager' : 'Team Member'}</p>
            </div>
          </div>
        )}
        <button onClick={logout} data-testid="logout-btn" title={collapsed ? "Logout" : undefined}
          className={`flex items-center ${collapsed ? "justify-center" : "gap-3"} ${collapsed ? "px-0 py-2.5" : "px-3 py-2.5"} text-sm font-medium rounded-lg transition-all duration-200 w-full text-left text-red-400 hover:text-red-300 hover:bg-red-900/20`}>
          <LogOut className="w-[18px] h-[18px] flex-shrink-0" />
          {!collapsed && <span>Sign Out</span>}
        </button>
      </div>
    </aside>
  );
};
