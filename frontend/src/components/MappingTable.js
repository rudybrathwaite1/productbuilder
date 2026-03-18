import { useState, useEffect, useCallback } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { Save, Plus, Trash2, Loader2, Check, Sparkles, FolderPlus, Pencil, X } from "lucide-react";
import axios from "axios";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

const PROGRAM_TABS = {
  "Program A": ["Region 1", "Region 2", "Region 3", "Region 4", "Region 5"],
  "Program B": ["Region 1", "Region 2", "Region 3", "Region 4", "Region 5"],
  "Program C": ["Region 1", "Region 3", "Region 4", "Region 5"],
};
const PROGRAMS = Object.keys(PROGRAM_TABS);

const statusStyles = {
  Current: { bg: "bg-slate-100", text: "text-slate-600", border: "border-slate-200" },
  "New Enhancement": { bg: "bg-blue-50", text: "text-blue-700", border: "border-blue-200" },
};

export const MappingTable = ({
  panelTestId,
  subtitleLabel,
  subtitleColor = "text-[#475569]",
  title,
  description,
  showEnhancementStatus = false,
  showProgramFilter = false,
  showTabs = true,
  accentColor = "teal",
  testIdPrefix = "",
}) => {
  const [activeProgram, setActiveProgram] = useState("Program C");
  const tabs = showProgramFilter ? (PROGRAM_TABS[activeProgram] || PROGRAM_TABS["Program C"]) : PROGRAM_TABS["Program C"];
  const [activeTab, setActiveTab] = useState(tabs[0]);
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState({});
  const [savedRows, setSavedRows] = useState({});
  const [newSectionName, setNewSectionName] = useState("");
  const [activeSection, setActiveSection] = useState(null);
  const [editingSection, setEditingSection] = useState(null);
  const [editSectionValue, setEditSectionValue] = useState("");

  const p = testIdPrefix ? `${testIdPrefix}-` : "";

  const fetchRows = useCallback(async (tab) => {
    setLoading(true);
    try {
      const params = showProgramFilter ? `?program=${activeProgram}` : "";
      const res = await axios.get(`${API}/mappings/${tab}${params}`);
      setRows(res.data);
    } catch (err) {
      console.error("Failed to fetch mappings:", err);
    }
    setLoading(false);
  }, [activeProgram, showProgramFilter]);

  useEffect(() => { fetchRows(activeTab); }, [activeTab, fetchRows]);

  // Reset tab when program changes
  useEffect(() => {
    if (showProgramFilter) {
      const newTabs = PROGRAM_TABS[activeProgram] || PROGRAM_TABS["Program C"];
      if (!newTabs.includes(activeTab)) {
        setActiveTab(newTabs[0]);
      } else {
        fetchRows(activeTab);
      }
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeProgram]);

  const handleCellChange = (rowId, field, value) => {
    setRows((prev) => prev.map((r) => (r.id === rowId ? { ...r, [field]: value } : r)));
  };

  const saveRow = async (row) => {
    setSaving((prev) => ({ ...prev, [row.id]: true }));
    try {
      const payload = {
        section: row.section, cas_label: row.cas_label, cas_api_field: row.cas_api_field,
        sf_object: row.sf_object, sf_field: row.sf_field,
      };
      if (showEnhancementStatus) payload.enhancement_status = row.enhancement_status;
      await axios.patch(`${API}/mappings/${row.id}`, payload);
      setSavedRows((prev) => ({ ...prev, [row.id]: true }));
      setTimeout(() => setSavedRows((prev) => ({ ...prev, [row.id]: false })), 1500);
    } catch (err) {
      console.error("Failed to save:", err);
    }
    setSaving((prev) => ({ ...prev, [row.id]: false }));
  };

  const addRowToSection = async (sectionName) => {
    try {
      const payload = { section: sectionName, cas_label: "", cas_api_field: "", sf_object: "Lead", sf_field: "" };
      if (showEnhancementStatus) payload.enhancement_status = "New Enhancement";
      const params = showProgramFilter ? `?program=${activeProgram}` : "";
      const res = await axios.post(`${API}/mappings/${activeTab}${params}`, payload);
      setRows((prev) => [...prev, res.data]);
    } catch (err) {
      console.error("Failed to add row:", err);
    }
  };

  const createNewSection = async () => {
    const name = newSectionName.trim();
    if (!name) return;
    try {
      const payload = { section: name, cas_label: "", cas_api_field: "", sf_object: "Lead", sf_field: "" };
      if (showEnhancementStatus) payload.enhancement_status = "New Enhancement";
      const params = showProgramFilter ? `?program=${activeProgram}` : "";
      const res = await axios.post(`${API}/mappings/${activeTab}${params}`, payload);
      setRows((prev) => [...prev, res.data]);
      setNewSectionName("");
    } catch (err) {
      console.error("Failed to create section:", err);
    }
  };

  const deleteRow = async (rowId) => {
    try {
      await axios.delete(`${API}/mappings/${rowId}`);
      setRows((prev) => prev.filter((r) => r.id !== rowId));
    } catch (err) {
      console.error("Failed to delete:", err);
    }
  };

  const renameSection = async (oldName, newName) => {
    const trimmed = newName.trim();
    if (!trimmed || trimmed === oldName) { setEditingSection(null); return; }
    const affectedRows = rows.filter((r) => (r.section || "Other") === oldName);
    try {
      await Promise.all(affectedRows.map((r) => axios.patch(`${API}/mappings/${r.id}`, { section: trimmed })));
      setRows((prev) => prev.map((r) => (r.section || "Other") === oldName ? { ...r, section: trimmed } : r));
      if (activeSection === oldName) setActiveSection(trimmed);
    } catch (err) {
      console.error("Failed to rename section:", err);
    }
    setEditingSection(null);
  };

  const isBlue = accentColor === "blue";
  const clearBtnClass = isBlue
    ? "bg-blue-600 text-white hover:bg-blue-700"
    : "bg-[#00D4C8] text-white hover:bg-[#00bfb5]";
  const filterRingClass = isBlue
    ? "focus:ring-blue-500/30 focus:border-blue-500"
    : "focus:ring-[#00D4C8]/30 focus:border-[#00D4C8]";
  const createBtnClass = isBlue
    ? "bg-blue-600 hover:bg-blue-700 text-white shadow-sm"
    : "bg-[#0F172A] hover:bg-slate-800 text-white shadow-sm";
  const dashedBorderClass = isBlue ? "border-blue-300" : "border-slate-300";
  const folderIconClass = isBlue ? "text-blue-400" : "text-slate-400";
  const addRowHoverClass = isBlue ? "hover:text-blue-600" : "hover:text-slate-600";

  const [statusFilter, setStatusFilter] = useState("");

  const currentCount = rows.filter((r) => r.enhancement_status === "Current").length;
  const enhancementCount = rows.filter((r) => r.enhancement_status === "New Enhancement").length;
  const sectionNames = [...new Set(rows.map((r) => r.section || "Other"))];

  const filteredRows = showEnhancementStatus && statusFilter
    ? rows.filter((r) => r.enhancement_status === statusFilter)
    : rows;

  const sections = filteredRows.reduce((acc, row) => {
    const sec = row.section || "Other";
    if (activeSection && sec !== activeSection) return acc;
    if (!acc[sec]) acc[sec] = [];
    acc[sec].push(row);
    return acc;
  }, {});

  return (
    <div data-testid={panelTestId}>
      <p className={`text-xs font-semibold tracking-widest uppercase ${subtitleColor} mb-3`}>{subtitleLabel}</p>
      <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-slate-900 font-['Outfit']">{title}</h1>
      <p className="text-base text-slate-500 mt-2">{description}</p>

      <Separator className="my-8 bg-slate-200" />

      {/* Program selector */}
      {showProgramFilter && (
        <div className="flex items-center gap-2 mb-5" data-testid={`${p}program-selector`}>
          {PROGRAMS.map((prog) => (
            <button key={prog} onClick={() => { setActiveProgram(prog); setActiveSection(null); setStatusFilter(""); }} data-testid={`${p}program-${prog}`}
              className={`px-5 py-2.5 rounded-xl text-sm font-bold transition-all duration-200 ${activeProgram === prog ? "bg-[#0F172A] text-white shadow-md" : "bg-white text-slate-500 border border-slate-200 hover:border-slate-300 hover:text-slate-700"}`}>
              {prog}
            </button>
          ))}
        </div>
      )}

      {/* Tab bar */}
      {showTabs && (
        <div className="flex items-center gap-2 mb-4 flex-wrap" data-testid={`${p}tabs`}>
          {tabs.map((tab) => (
            <button key={tab} onClick={() => { setActiveTab(tab); setActiveSection(null); }} data-testid={`${p}tab-${tab}`}
              className={`px-4 py-2 rounded-lg text-sm font-semibold transition-all duration-200 ${activeTab === tab ? "bg-[#0F172A] text-white shadow-sm" : "bg-white text-slate-500 border border-slate-200 hover:border-slate-300 hover:text-slate-700"}`}>
              {tab}
            </button>
          ))}
          <div className="ml-auto flex items-center gap-2">
            {showEnhancementStatus ? (
              <>
                <Badge className="bg-slate-100 text-slate-600 border border-slate-200 hover:bg-slate-100">{currentCount} Current</Badge>
                <Badge className="bg-blue-50 text-blue-700 border border-blue-200 hover:bg-blue-50"><Sparkles className="w-3 h-3 mr-1" />{enhancementCount} New</Badge>
              </>
            ) : (
              <Badge className="bg-slate-100 text-slate-600 border border-slate-200 hover:bg-slate-100">{rows.length} fields</Badge>
            )}
          </div>
        </div>
      )}

      {/* Status counts when tabs are hidden */}
      {!showTabs && (
        <div className="flex items-center gap-2 mb-4">
          {showEnhancementStatus ? (
            <>
              <Badge className="bg-slate-100 text-slate-600 border border-slate-200 hover:bg-slate-100">{currentCount} Current</Badge>
              <Badge className="bg-blue-50 text-blue-700 border border-blue-200 hover:bg-blue-50"><Sparkles className="w-3 h-3 mr-1" />{enhancementCount} New</Badge>
            </>
          ) : (
            <Badge className="bg-slate-100 text-slate-600 border border-slate-200 hover:bg-slate-100">{rows.length} fields</Badge>
          )}
        </div>
      )}

      {/* Section filter */}
      {!loading && sectionNames.length > 0 && (
        <div className="flex items-center gap-3 mb-6" data-testid={`${p}section-filters`}>
          <span className="text-xs font-medium text-slate-500">Filter by section:</span>
          <select value={activeSection || ""} onChange={(e) => setActiveSection(e.target.value || null)}
            className={`h-8 px-3 rounded-lg text-xs font-semibold border border-slate-200 bg-white text-slate-700 focus:outline-none focus:ring-2 ${filterRingClass} cursor-pointer appearance-auto`}
            data-testid={`${p}section-filter-select`}>
            <option value="">All Sections ({sectionNames.length})</option>
            {sectionNames.map((name) => <option key={name} value={name}>{name}</option>)}
          </select>
          {activeSection && (
            <button onClick={() => setActiveSection(null)} className={`px-2.5 py-1 rounded-full text-[11px] font-semibold ${clearBtnClass} transition-colors`} data-testid={`${p}section-filter-clear`}>Clear</button>
          )}
          {showEnhancementStatus && (
            <>
              <span className="text-xs font-medium text-slate-400 ml-4">|</span>
              <span className="text-xs font-medium text-slate-500">Status:</span>
              <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}
                className={`h-8 px-3 rounded-lg text-xs font-semibold border border-slate-200 bg-white text-slate-700 focus:outline-none focus:ring-2 ${filterRingClass} cursor-pointer appearance-auto`}
                data-testid={`${p}status-filter-select`}>
                <option value="">All Statuses</option>
                <option value="Current">Current</option>
                <option value="New Enhancement">New Enhancement</option>
              </select>
              {statusFilter && (
                <button onClick={() => setStatusFilter("")} className={`px-2.5 py-1 rounded-full text-[11px] font-semibold ${clearBtnClass} transition-colors`} data-testid={`${p}status-filter-clear`}>Clear</button>
              )}
            </>
          )}
        </div>
      )}

      {loading ? (
        <div className="flex items-center justify-center py-20"><Loader2 className="w-6 h-6 animate-spin text-slate-400" /><span className="ml-2 text-sm text-slate-400">Loading mappings...</span></div>
      ) : (
        <>
          {Object.entries(sections).map(([sectionName, sectionRows]) => {
            const secEnhancements = showEnhancementStatus ? sectionRows.filter((r) => r.enhancement_status === "New Enhancement").length : 0;
            return (
              <Card key={sectionName} className="border border-slate-200 shadow-sm bg-white mb-4" data-testid={`${p}section-${sectionName}`}>
                <CardContent className="p-0">
                  <div className="px-5 py-3 bg-slate-50 border-b border-slate-200 flex items-center gap-2">
                    {editingSection === sectionName ? (
                      <div className="flex items-center gap-2">
                        <Input value={editSectionValue} onChange={(e) => setEditSectionValue(e.target.value)} className="h-7 text-xs font-semibold w-48" autoFocus data-testid={`${p}edit-section-input-${sectionName}`}
                          onKeyDown={(e) => { if (e.key === "Enter") renameSection(sectionName, editSectionValue); if (e.key === "Escape") setEditingSection(null); }} />
                        <button onClick={() => renameSection(sectionName, editSectionValue)} className="p-1 rounded hover:bg-green-100 text-green-600 transition-colors" data-testid={`${p}save-section-name-${sectionName}`}><Check className="w-3.5 h-3.5" /></button>
                        <button onClick={() => setEditingSection(null)} className="p-1 rounded hover:bg-slate-200 text-slate-400 transition-colors"><X className="w-3.5 h-3.5" /></button>
                      </div>
                    ) : (
                      <div className="flex items-center gap-2 group/header">
                        <Badge variant="secondary" className="bg-slate-200 text-slate-700 font-semibold">{sectionName}</Badge>
                        <button onClick={() => { setEditingSection(sectionName); setEditSectionValue(sectionName); }}
                          className="p-1 rounded hover:bg-slate-200 text-slate-400 hover:text-slate-600 transition-colors opacity-0 group-hover/header:opacity-100" title="Rename section" data-testid={`${p}rename-section-${sectionName}`}>
                          <Pencil className="w-3 h-3" />
                        </button>
                      </div>
                    )}
                    <span className="text-xs text-slate-400">{sectionRows.length} fields</span>
                    {showEnhancementStatus && secEnhancements > 0 && (
                      <Badge className="bg-blue-50 text-blue-600 border border-blue-200 text-[10px] hover:bg-blue-50">{secEnhancements} enhancement{secEnhancements > 1 ? "s" : ""}</Badge>
                    )}
                  </div>
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead>
                        <tr className="border-b border-slate-100">
                          <th className={`text-left px-3 py-2.5 text-xs font-semibold text-slate-500 uppercase tracking-wider ${showEnhancementStatus ? "w-[14%]" : "w-[15%]"}`}>Section</th>
                          <th className={`text-left px-3 py-2.5 text-xs font-semibold text-slate-500 uppercase tracking-wider ${showEnhancementStatus ? "w-[18%]" : "w-[22%]"}`}>Source Label</th>
                          <th className={`text-left px-3 py-2.5 text-xs font-semibold text-slate-500 uppercase tracking-wider ${showEnhancementStatus ? "w-[18%]" : "w-[22%]"}`}>Source Field</th>
                          <th className={`text-left px-3 py-2.5 text-xs font-semibold text-slate-500 uppercase tracking-wider ${showEnhancementStatus ? "w-[10%]" : "w-[12%]"}`}>SF Object</th>
                          <th className={`text-left px-3 py-2.5 text-xs font-semibold text-slate-500 uppercase tracking-wider ${showEnhancementStatus ? "w-[20%]" : "w-[22%]"}`}>SF Field</th>
                          {showEnhancementStatus && <th className="text-left px-3 py-2.5 text-xs font-semibold text-slate-500 uppercase tracking-wider w-[145px]">Status</th>}
                          <th className="px-2 py-2.5 w-[70px]"></th>
                        </tr>
                      </thead>
                      <tbody>
                        {sectionRows.map((row) => {
                          const st = statusStyles[row.enhancement_status] || statusStyles.Current;
                          return (
                            <tr key={row.id} className={`border-b border-slate-200 hover:bg-slate-50/50 transition-colors group ${showEnhancementStatus && row.enhancement_status === "New Enhancement" ? "bg-blue-50/30" : ""}`} data-testid={`${p}row-${row.id}`}>
                              <td className="px-2 py-1.5"><Input value={row.section} onChange={(e) => handleCellChange(row.id, "section", e.target.value)} className="h-8 text-xs border-transparent bg-transparent hover:border-slate-200 focus:border-slate-300 focus:bg-white" /></td>
                              <td className="px-2 py-1.5"><Input value={row.cas_label} onChange={(e) => handleCellChange(row.id, "cas_label", e.target.value)} className="h-8 text-xs border-transparent bg-transparent hover:border-slate-200 focus:border-slate-300 focus:bg-white" /></td>
                              <td className="px-2 py-1.5"><Input value={row.cas_api_field} onChange={(e) => handleCellChange(row.id, "cas_api_field", e.target.value)} className="h-8 text-xs font-mono border-transparent bg-transparent hover:border-slate-200 focus:border-slate-300 focus:bg-white" /></td>
                              <td className="px-2 py-1.5"><Input value={row.sf_object} onChange={(e) => handleCellChange(row.id, "sf_object", e.target.value)} className="h-8 text-xs border-transparent bg-transparent hover:border-slate-200 focus:border-slate-300 focus:bg-white" /></td>
                              <td className="px-2 py-1.5"><Input value={row.sf_field} onChange={(e) => handleCellChange(row.id, "sf_field", e.target.value)} className="h-8 text-xs font-mono text-blue-700 border-transparent bg-transparent hover:border-slate-200 focus:border-slate-300 focus:bg-white" /></td>
                              {showEnhancementStatus && (
                                <td className="px-2 py-1.5">
                                  <Select value={row.enhancement_status} onValueChange={(val) => handleCellChange(row.id, "enhancement_status", val)}>
                                    <SelectTrigger className={`h-8 text-xs border ${st.border} ${st.bg} ${st.text} font-semibold w-[145px]`} data-testid={`${p}status-${row.id}`}><SelectValue /></SelectTrigger>
                                    <SelectContent>
                                      <SelectItem value="Current">Current</SelectItem>
                                      <SelectItem value="New Enhancement">New Enhancement</SelectItem>
                                    </SelectContent>
                                  </Select>
                                </td>
                              )}
                              <td className="px-2 py-1.5">
                                <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                                  <button onClick={() => saveRow(row)} disabled={saving[row.id]} className="p-1.5 rounded hover:bg-slate-100 text-slate-400 hover:text-green-600 transition-colors" title="Save" data-testid={`${p}save-${row.id}`}>
                                    {saving[row.id] ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : savedRows[row.id] ? <Check className="w-3.5 h-3.5 text-green-500" /> : <Save className="w-3.5 h-3.5" />}
                                  </button>
                                  <button onClick={() => deleteRow(row.id)} className="p-1.5 rounded hover:bg-red-50 text-slate-400 hover:text-red-500 transition-colors" title="Delete" data-testid={`${p}delete-${row.id}`}><Trash2 className="w-3.5 h-3.5" /></button>
                                </div>
                              </td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>
                  <div className="px-5 py-2.5 border-t border-slate-100">
                    <button onClick={() => addRowToSection(sectionName)} className={`flex items-center gap-1.5 text-xs font-medium text-slate-400 ${addRowHoverClass} transition-colors`} data-testid={`${p}add-row-section-${sectionName}`}>
                      <Plus className="w-3.5 h-3.5" /> Add row to {sectionName}
                    </button>
                  </div>
                </CardContent>
              </Card>
            );
          })}

          <Card className={`border border-dashed ${dashedBorderClass} shadow-sm bg-white mt-4`} data-testid={`${p}new-section-card`}>
            <CardContent className="p-5">
              <div className="flex items-center gap-3">
                <FolderPlus className={`w-5 h-5 ${folderIconClass} flex-shrink-0`} />
                <Input value={newSectionName} onChange={(e) => setNewSectionName(e.target.value)} placeholder="Enter new section name..." className="h-9 text-sm flex-1" data-testid={`${p}new-section-name-input`}
                  onKeyDown={(e) => { if (e.key === "Enter") createNewSection(); }} />
                <Button onClick={createNewSection} disabled={!newSectionName.trim()} className={createBtnClass} data-testid={`${p}create-section-btn`}>
                  <Plus className="w-4 h-4 mr-2" /> Create Section
                </Button>
              </div>
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
};
