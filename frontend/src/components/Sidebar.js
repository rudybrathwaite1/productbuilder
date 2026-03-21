import { useState, useRef, useEffect } from "react";
import { LayoutDashboard, Eye, Users, AlertTriangle, GitMerge, Table2, Workflow, Sparkles, FlaskConical, ShieldCheck, MessageSquare, Milestone, FileDown, PanelLeftClose, PanelLeftOpen, BarChart3, Package, Settings, LogOut, ChevronLeft, ChevronUp, XCircle, CalendarDays, UserCog } from "lucide-react";
import { useAuth } from "@/contexts/AuthContext";

const productNavItems = [
  { id: "overview", label: "Overview", icon: Eye },
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "calendar", label: "My Calendar", icon: CalendarDays },
  { id: "feedback", label: "Communications", icon: MessageSquare },
  { id: "milestones", label: "Milestones", icon: Milestone },
  { id: "stakeholders", label: "Stakeholders", icon: Users },
  { id: "painpoints", label: "Pain Points", icon: AlertTriangle },
  { id: "asis-flow", label: "As-Is Experience Model", icon: GitMerge },
  { id: "tobe-flow", label: "To-Be Experience Model", icon: Workflow },
  { id: "tobe-mapping", label: "To-Be Field Mapping", icon: Table2 },
  { id: "tobe-enhancements", label: "Requirements", icon: Sparkles },
  { id: "uat", label: "UAT", icon: FlaskConical },
  { id: "gonogo", label: "Go / No-Go", icon: ShieldCheck },
];

export const Sidebar = ({ activePanel, onNavigate, onExport, collapsed, onToggle, selectedProduct, isAdmin, user, mobileOpen, onMobileClose }) => {
  const { logout, selectProduct, isEmulating, emulatedBy, stopEmulating } = useAuth();
  const [showUserMenu, setShowUserMenu] = useState(false);
  const menuRef = useRef(null);

  // Close menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (menuRef.current && !menuRef.current.contains(event.target)) {
        setShowUserMenu(false);
      }
    };
    if (showUserMenu) {
      document.addEventListener('mousedown', handleClickOutside);
    }
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [showUserMenu]);

  const handleBackToProducts = () => {
    selectProduct(null);
    onNavigate('myproducts');
    setShowUserMenu(false);
  };

  const handleMenuItemClick = (panel) => {
    onNavigate(panel);
    setShowUserMenu(false);
  };

  const handleExport = () => {
    setShowUserMenu(false);
    onExport();
  };

  const handleLogout = () => {
    setShowUserMenu(false);
    logout();
  };

  return (
    <aside className={`fixed left-0 top-0 h-full bg-[#0F172A] text-white flex flex-col border-r border-[#1E293B] transition-all duration-300 overflow-hidden
      ${collapsed ? "w-16" : "w-64"}
      ${mobileOpen ? "z-50 translate-x-0" : "-translate-x-full md:translate-x-0 z-50"}
    `} data-testid="sidebar">
      {/* Emulation Banner */}
      {isEmulating && !collapsed && (
        <div className="bg-amber-500 px-3 py-2" data-testid="emulation-banner">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Eye className="w-4 h-4 text-amber-900" />
              <span className="text-xs font-semibold text-amber-900">Viewing as {user?.name}</span>
            </div>
            <button 
              onClick={stopEmulating}
              className="text-amber-900 hover:text-amber-950 transition-colors"
              title="Stop emulating"
              data-testid="stop-emulating-btn"
            >
              <XCircle className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}
      {isEmulating && collapsed && (
        <div className="bg-amber-500 px-2 py-2 flex justify-center" data-testid="emulation-banner">
          <button 
            onClick={stopEmulating}
            className="text-amber-900 hover:text-amber-950 transition-colors"
            title="Stop emulating"
            data-testid="stop-emulating-btn"
          >
            <XCircle className="w-5 h-5" />
          </button>
        </div>
      )}

      {/* Current Product at Top - Only when product is selected */}
      {selectedProduct ? (
        <div className={`pt-4 pb-3 border-b border-[#1E293B] ${collapsed ? "px-2" : "px-3"}`}>
          {!collapsed ? (
            <button 
              onClick={handleBackToProducts}
              className="w-full flex items-center gap-2 px-3 py-2.5 bg-[#00D4C8]/10 border border-[#00D4C8]/30 rounded-lg text-left hover:bg-[#00D4C8]/20 transition-colors"
              data-testid="current-product-badge"
            >
              <ChevronLeft className="w-4 h-4 text-[#00D4C8]" />
              <div className="flex-1 min-w-0">
                <p className="text-xs text-[#00D4C8] font-medium">Current Product</p>
                <p className="text-sm text-white font-semibold truncate">{selectedProduct.name}</p>
              </div>
            </button>
          ) : (
            <button 
              onClick={handleBackToProducts}
              className="w-full flex items-center justify-center p-2 bg-[#00D4C8]/10 border border-[#00D4C8]/30 rounded-lg hover:bg-[#00D4C8]/20 transition-colors"
              data-testid="current-product-badge"
              title={selectedProduct.name}
            >
              <ChevronLeft className="w-4 h-4 text-[#00D4C8]" />
            </button>
          )}
        </div>
      ) : (
        /* Minimal header when no product selected */
        <div className={`pt-5 pb-4 border-b border-[#1E293B] ${collapsed ? "px-3" : "px-5"}`}>
          {!collapsed && (
            <p className="text-xs text-slate-500 font-medium">Product Lifecycle Management</p>
          )}
        </div>
      )}

      {/* Collapse toggle */}
      <div className={`px-3 pt-3 ${collapsed ? "flex justify-center" : ""}`}>
        <button onClick={onToggle} data-testid="sidebar-toggle"
          className="flex items-center justify-center w-8 h-8 rounded-lg text-slate-500 hover:text-slate-200 hover:bg-slate-800/60 transition-all">
          {collapsed ? <PanelLeftOpen className="w-4 h-4" /> : <PanelLeftClose className="w-4 h-4" />}
        </button>
      </div>

      {/* Nav items */}
      <div className="flex-1 py-2 overflow-y-auto" style={{ scrollbarWidth: 'none', msOverflowStyle: 'none' }}>
        <style>{`.sidebar-nav::-webkit-scrollbar { display: none; }`}</style>
        <nav className={`flex flex-col gap-0.5 ${collapsed ? "px-2" : "px-3"} sidebar-nav`} data-testid="sidebar-nav">
          {/* Calendar - always visible */}
          {!selectedProduct && (
            <button onClick={() => onNavigate('calendar')} data-testid="nav-calendar" title={collapsed ? "My Calendar" : undefined}
              className={`flex items-center ${collapsed ? "justify-center" : "gap-3"} ${collapsed ? "px-0 py-2.5" : "px-3 py-2.5"} text-sm font-medium rounded-lg transition-all duration-200 w-full text-left
                ${activePanel === 'calendar' ? "bg-slate-800 text-white shadow-sm ring-1 ring-slate-700" : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/40"}`}>
              <CalendarDays className="w-[18px] h-[18px] flex-shrink-0" />
              {!collapsed && <span className="truncate">My Calendar</span>}
            </button>
          )}

          {/* Product-specific nav items - Only when a product is selected */}
          {selectedProduct && productNavItems.map((item, idx) => {
            const Icon = item.icon;
            const isActive = activePanel === item.id;
            return (
              <button key={item.id} onClick={() => onNavigate(item.id)} data-testid={`nav-${item.id}`} title={collapsed ? item.label : undefined}
                style={{ animationDelay: `${idx * 30}ms` }}
                className={`flex items-center ${collapsed ? "justify-center" : "gap-3"} ${collapsed ? "px-0 py-2.5" : "px-3 py-2.5"} text-sm font-medium rounded-lg transition-all duration-200 w-full text-left group
                  ${isActive ? "bg-gradient-to-r from-slate-800 to-slate-800/80 text-white shadow-sm ring-1 ring-slate-700" : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/40"}`}>
                <Icon className={`w-[18px] h-[18px] flex-shrink-0 transition-transform group-hover:scale-110 ${isActive ? "text-[#00D4C8]" : ""}`} />
                {!collapsed && <span className="truncate">{item.label}</span>}
                {isActive && !collapsed && <div className="w-1 h-1 rounded-full bg-[#00D4C8] ml-auto animate-pulse" />}
              </button>
            );
          })}

          {/* Show message when no product selected */}
          {!selectedProduct && !collapsed && (
            <div className="px-3 py-8 text-center">
              <Package className="w-10 h-10 text-slate-700 mx-auto mb-3" />
              <p className="text-sm text-slate-500">Select a product from your profile menu to get started</p>
            </div>
          )}
        </nav>
      </div>

      {/* User Profile with Drop-up Menu */}
      <div ref={menuRef} className={`relative border-t border-[#1E293B] ${collapsed ? "px-2 py-3" : "px-3 py-3"}`}>
        {/* Drop-up Menu */}
        {showUserMenu && !collapsed && (
          <div 
            className="absolute bottom-full left-0 right-0 mx-3 mb-2 bg-[#1E293B] rounded-lg shadow-2xl border border-slate-600 overflow-hidden z-[100]" 
            data-testid="user-dropdown-menu"
            style={{ boxShadow: '0 -10px 40px rgba(0,0,0,0.5)' }}
          >
            <div className="py-1">
              {/* My Products */}
              <button 
                onClick={() => handleMenuItemClick('myproducts')} 
                data-testid="nav-myproducts"
                className={`flex items-center gap-3 w-full px-4 py-3 text-sm font-medium transition-colors
                  ${activePanel === 'myproducts' ? "bg-[#00D4C8]/20 text-[#00D4C8]" : "text-slate-300 hover:bg-slate-700/50 hover:text-white"}`}
              >
                <Package className="w-4 h-4" />
                <span>My Products</span>
              </button>

              {/* Profile Settings */}
              <button 
                onClick={() => handleMenuItemClick('settings')} 
                data-testid="nav-profile-settings"
                className={`flex items-center gap-3 w-full px-4 py-3 text-sm font-medium transition-colors
                  ${activePanel === 'settings' ? "bg-[#00D4C8]/20 text-[#00D4C8]" : "text-slate-300 hover:bg-slate-700/50 hover:text-white"}`}
              >
                <UserCog className="w-4 h-4" />
                <span>Profile Settings</span>
              </button>

              {/* Admin Panel - Only for admins */}
              {isAdmin && (
                <button 
                  onClick={() => handleMenuItemClick('admin')} 
                  data-testid="nav-admin"
                  className={`flex items-center gap-3 w-full px-4 py-3 text-sm font-medium transition-colors
                    ${activePanel === 'admin' ? "bg-[#00D4C8]/20 text-[#00D4C8]" : "text-slate-300 hover:bg-slate-700/50 hover:text-white"}`}
                >
                  <Settings className="w-4 h-4" />
                  <span>Admin Panel</span>
                </button>
              )}

              {/* Admin-only items when a product is selected */}
              {isAdmin && selectedProduct && (
                <>
                  {/* Divider */}
                  <div className="h-px bg-slate-600 mx-3 my-1" />

                  {/* Quad Chart - Admin only */}
                  <button 
                    onClick={() => handleMenuItemClick('quadchart')} 
                    data-testid="nav-quadchart"
                    className={`flex items-center gap-3 w-full px-4 py-3 text-sm font-medium transition-colors
                      ${activePanel === 'quadchart' ? "bg-[#00D4C8]/20 text-[#00D4C8]" : "text-slate-300 hover:bg-slate-700/50 hover:text-white"}`}
                  >
                    <BarChart3 className="w-4 h-4" />
                    <span>Quad Chart</span>
                  </button>

                  {/* Export PRD - Admin only */}
                  <button 
                    onClick={handleExport} 
                    data-testid="nav-export-prd"
                    className="flex items-center gap-3 w-full px-4 py-3 text-sm font-medium text-slate-300 hover:bg-slate-700/50 hover:text-white transition-colors"
                  >
                    <FileDown className="w-4 h-4" />
                    <span>Export PRD</span>
                  </button>
                </>
              )}

              {/* Divider */}
              <div className="h-px bg-slate-600 mx-3 my-1" />

              {/* Sign Out */}
              <button 
                onClick={handleLogout} 
                data-testid="logout-btn"
                className="flex items-center gap-3 w-full px-4 py-3 text-sm font-medium text-red-400 hover:bg-red-900/30 hover:text-red-300 transition-colors"
              >
                <LogOut className="w-4 h-4" />
                <span>Sign Out</span>
              </button>
            </div>
          </div>
        )}

        {/* User Profile Button */}
        <button 
          onClick={() => setShowUserMenu(!showUserMenu)}
          data-testid="user-profile-btn"
          className={`flex items-center w-full rounded-lg transition-all duration-200 ${collapsed ? "justify-center p-2" : "gap-3 px-3 py-2.5"} ${showUserMenu ? "bg-slate-800 ring-1 ring-slate-700" : "hover:bg-slate-800/60"}`}
        >
          <div className="w-9 h-9 rounded-full bg-gradient-to-br from-[#00D4C8] to-[#39D98A] flex items-center justify-center text-[#0F172A] text-sm font-bold flex-shrink-0">
            {user?.name?.charAt(0) || 'U'}
          </div>
          {!collapsed && (
            <>
              <div className="flex-1 min-w-0 text-left">
                <p className="text-sm font-medium text-slate-200 truncate">{user?.name}</p>
                <p className="text-xs text-slate-500 truncate">
                  {user?.role === 'admin' ? 'Administrator' : user?.role === 'product_manager' ? 'Product Manager' : 'Team Member'}
                </p>
              </div>
              <ChevronUp className={`w-4 h-4 text-slate-400 transition-transform duration-200 ${showUserMenu ? "" : "rotate-180"}`} />
            </>
          )}
        </button>
      </div>
    </aside>
  );
};
