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
const TABS = ["Region 1", "Region 3", "Region 4", "Region 5"];

const statusStyles = {
  Current: { bg: "bg-slate-100", text: "text-slate-600", border: "border-slate-200" },
  "New Enhancement": { bg: "bg-blue-50", text: "text-blue-700", border: "border-blue-200" },
};

export const EnhancementsMapping = () => {
  const [activeTab, setActiveTab] = useState("Region 1");
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState({});
  const [savedRows, setSavedRows] = useState({});
  const [newSectionName, setNewSectionName] = useState("");
  const [activeSection, setActiveSection] = useState(null);
  const [editingSection, setEditingSection] = useState(null);
  const [editSectionValue, setEditSectionValue] = useState("");

  const fetchRows = useCallback(async (tab) => {
    setLoading(true);
    try {
      const res = await axios.get(`${API}/mappings/${tab}`);
      setRows(res.data);
    } catch (err) {
      console.error("Failed to fetch mappings:", err);
    }
    setLoading(false);
  }, []);

  useEffect(() => {
    fetchRows(activeTab);
  }, [activeTab, fetchRows]);

  const handleCellChange = (rowId, field, value) => {
    setRows((prev) =>
      prev.map((r) => (r.id === rowId ? { ...r, [field]: value } : r))
    );
  };

  const saveRow = async (row) => {
    setSaving((prev) => ({ ...prev, [row.id]: true }));
    try {
      await axios.patch(`${API}/mappings/${row.id}`, {
        section: row.section,
        cas_label: row.cas_label,
        cas_api_field: row.cas_api_field,
        sf_object: row.sf_object,
        sf_field: row.sf_field,
        enhancement_status: row.enhancement_status,
      });
      setSavedRows((prev) => ({ ...prev, [row.id]: true }));
      setTimeout(() => setSavedRows((prev) => ({ ...prev, [row.id]: false })), 1500);
    } catch (err) {
      console.error("Failed to save:", err);
    }
    setSaving((prev) => ({ ...prev, [row.id]: false }));
  };

  const addRowToSection = async (sectionName) => {
    try {
      const res = await axios.post(`${API}/mappings/${activeTab}`, {
        section: sectionName,
        cas_label: "",
        cas_api_field: "",
        sf_object: "Lead",
        sf_field: "",
        enhancement_status: "New Enhancement",
      });
      setRows((prev) => [...prev, res.data]);
    } catch (err) {
      console.error("Failed to add row:", err);
    }
  };

  const createNewSection = async () => {
    const name = newSectionName.trim();
    if (!name) return;
    try {
      const res = await axios.post(`${API}/mappings/${activeTab}`, {
        section: name,
        cas_label: "",
        cas_api_field: "",
        sf_object: "Lead",
        sf_field: "",
        enhancement_status: "New Enhancement",
      });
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
    if (!trimmed || trimmed === oldName) {
      setEditingSection(null);
      return;
    }
    const affectedRows = rows.filter((r) => (r.section || "Other") === oldName);
    try {
      await Promise.all(
        affectedRows.map((r) => axios.patch(`${API}/mappings/${r.id}`, { section: trimmed }))
      );
      setRows((prev) =>
        prev.map((r) => (r.section || "Other") === oldName ? { ...r, section: trimmed } : r)
      );
      if (activeSection === oldName) setActiveSection(trimmed);
    } catch (err) {
      console.error("Failed to rename section:", err);
    }
    setEditingSection(null);
  };

  // Counts
  const currentCount = rows.filter((r) => r.enhancement_status === "Current").length;
  const enhancementCount = rows.filter((r) => r.enhancement_status === "New Enhancement").length;

  // Get unique section names for filter bubbles
  const sectionNames = [...new Set(rows.map((r) => r.section || "Other"))];

  // Group rows by section, filtered
  const sections = rows.reduce((acc, row) => {
    const sec = row.section || "Other";
    if (activeSection && sec !== activeSection) return acc;
    if (!acc[sec]) acc[sec] = [];
    acc[sec].push(row);
    return acc;
  }, {});

  return (
    <div data-testid="enhancements-mapping-panel">
      <p className="text-xs font-semibold tracking-widest uppercase text-[#3B82F6] mb-3">
        To-Be Model
      </p>
      <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-slate-900 font-['Outfit']">
        Enhancements
      </h1>
      <p className="text-base text-slate-500 mt-2">
        Mapping with enhancement status — mark each field as Current or New Enhancement
      </p>

      <Separator className="my-8 bg-slate-200" />

      {/* Tab bar */}
      <div className="flex items-center gap-2 mb-4 flex-wrap" data-testid="enhancement-tabs">
        {TABS.map((tab) => (
          <button
            key={tab}
            onClick={() => { setActiveTab(tab); setActiveSection(null); }}
            data-testid={`enhancement-tab-${tab}`}
            className={`px-4 py-2 rounded-lg text-sm font-semibold transition-all duration-200 ${
              activeTab === tab
                ? "bg-[#0F172A] text-white shadow-sm"
                : "bg-white text-slate-500 border border-slate-200 hover:border-slate-300 hover:text-slate-700"
            }`}
          >
            {tab}
          </button>
        ))}
        <div className="ml-auto flex items-center gap-2">
          <Badge className="bg-slate-100 text-slate-600 border border-slate-200 hover:bg-slate-100">
            {currentCount} Current
          </Badge>
          <Badge className="bg-blue-50 text-blue-700 border border-blue-200 hover:bg-blue-50">
            <Sparkles className="w-3 h-3 mr-1" />
            {enhancementCount} New
          </Badge>
        </div>
      </div>

      {/* Section filter dropdown */}
      {!loading && sectionNames.length > 0 && (
        <div className="flex items-center gap-3 mb-6" data-testid="enh-section-filters">
          <span className="text-xs font-medium text-slate-500">Filter by section:</span>
          <select
            value={activeSection || ""}
            onChange={(e) => setActiveSection(e.target.value || null)}
            className="h-8 px-3 rounded-lg text-xs font-semibold border border-slate-200 bg-white text-slate-700 focus:outline-none focus:ring-2 focus:ring-blue-500/30 focus:border-blue-500 cursor-pointer appearance-auto"
            data-testid="enh-section-filter-select"
          >
            <option value="">All Sections ({sectionNames.length})</option>
            {sectionNames.map((name) => (
              <option key={name} value={name}>{name}</option>
            ))}
          </select>
          {activeSection && (
            <button
              onClick={() => setActiveSection(null)}
              className="px-2.5 py-1 rounded-full text-[11px] font-semibold bg-blue-600 text-white hover:bg-blue-700 transition-colors"
              data-testid="enh-section-filter-clear"
            >
              Clear
            </button>
          )}
        </div>
      )}

      {loading ? (
        <div className="flex items-center justify-center py-20">
          <Loader2 className="w-6 h-6 animate-spin text-slate-400" />
          <span className="ml-2 text-sm text-slate-400">Loading mappings...</span>
        </div>
      ) : (
        <>
          {Object.entries(sections).map(([sectionName, sectionRows]) => {
            const secEnhancements = sectionRows.filter((r) => r.enhancement_status === "New Enhancement").length;
            return (
              <Card key={sectionName} className="border border-slate-200 shadow-sm bg-white mb-4" data-testid={`enh-section-${sectionName}`}>
                <CardContent className="p-0">
                  <div className="px-5 py-3 bg-slate-50 border-b border-slate-200 flex items-center gap-2">
                    {editingSection === sectionName ? (
                      <div className="flex items-center gap-2">
                        <Input
                          value={editSectionValue}
                          onChange={(e) => setEditSectionValue(e.target.value)}
                          className="h-7 text-xs font-semibold w-48"
                          autoFocus
                          data-testid={`enh-edit-section-input-${sectionName}`}
                          onKeyDown={(e) => {
                            if (e.key === "Enter") renameSection(sectionName, editSectionValue);
                            if (e.key === "Escape") setEditingSection(null);
                          }}
                        />
                        <button
                          onClick={() => renameSection(sectionName, editSectionValue)}
                          className="p-1 rounded hover:bg-green-100 text-green-600 transition-colors"
                          data-testid={`enh-save-section-name-${sectionName}`}
                        >
                          <Check className="w-3.5 h-3.5" />
                        </button>
                        <button
                          onClick={() => setEditingSection(null)}
                          className="p-1 rounded hover:bg-slate-200 text-slate-400 transition-colors"
                        >
                          <X className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    ) : (
                      <div className="flex items-center gap-2 group/header">
                        <Badge variant="secondary" className="bg-slate-200 text-slate-700 font-semibold">
                          {sectionName}
                        </Badge>
                        <button
                          onClick={() => { setEditingSection(sectionName); setEditSectionValue(sectionName); }}
                          className="p-1 rounded hover:bg-slate-200 text-slate-400 hover:text-slate-600 transition-colors opacity-0 group-hover/header:opacity-100"
                          title="Rename section"
                          data-testid={`enh-rename-section-${sectionName}`}
                        >
                          <Pencil className="w-3 h-3" />
                        </button>
                      </div>
                    )}
                    <span className="text-xs text-slate-400">{sectionRows.length} fields</span>
                    {secEnhancements > 0 && (
                      <Badge className="bg-blue-50 text-blue-600 border border-blue-200 text-[10px] hover:bg-blue-50">
                        {secEnhancements} enhancement{secEnhancements > 1 ? "s" : ""}
                      </Badge>
                    )}
                  </div>
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead>
                        <tr className="border-b border-slate-100">
                          <th className="text-left px-3 py-2.5 text-xs font-semibold text-slate-500 uppercase tracking-wider w-[14%]">Section</th>
                          <th className="text-left px-3 py-2.5 text-xs font-semibold text-slate-500 uppercase tracking-wider w-[18%]">Source Label</th>
                          <th className="text-left px-3 py-2.5 text-xs font-semibold text-slate-500 uppercase tracking-wider w-[18%]">Source Field</th>
                          <th className="text-left px-3 py-2.5 text-xs font-semibold text-slate-500 uppercase tracking-wider w-[10%]">SF Object</th>
                          <th className="text-left px-3 py-2.5 text-xs font-semibold text-slate-500 uppercase tracking-wider w-[20%]">SF Field</th>
                          <th className="text-left px-3 py-2.5 text-xs font-semibold text-slate-500 uppercase tracking-wider w-[145px]">Status</th>
                          <th className="px-2 py-2.5 w-[70px]"></th>
                        </tr>
                      </thead>
                      <tbody>
                        {sectionRows.map((row) => {
                          const st = statusStyles[row.enhancement_status] || statusStyles.Current;
                          return (
                            <tr
                              key={row.id}
                              className={`border-b border-slate-200 hover:bg-slate-50/50 transition-colors group ${
                                row.enhancement_status === "New Enhancement" ? "bg-blue-50/30" : ""
                              }`}
                              data-testid={`enh-row-${row.id}`}
                            >
                              <td className="px-2 py-1.5">
                                <Input
                                  value={row.section}
                                  onChange={(e) => handleCellChange(row.id, "section", e.target.value)}
                                  className="h-8 text-xs border-transparent bg-transparent hover:border-slate-200 focus:border-slate-300 focus:bg-white"
                                />
                              </td>
                              <td className="px-2 py-1.5">
                                <Input
                                  value={row.cas_label}
                                  onChange={(e) => handleCellChange(row.id, "cas_label", e.target.value)}
                                  className="h-8 text-xs border-transparent bg-transparent hover:border-slate-200 focus:border-slate-300 focus:bg-white"
                                />
                              </td>
                              <td className="px-2 py-1.5">
                                <Input
                                  value={row.cas_api_field}
                                  onChange={(e) => handleCellChange(row.id, "cas_api_field", e.target.value)}
                                  className="h-8 text-xs font-mono border-transparent bg-transparent hover:border-slate-200 focus:border-slate-300 focus:bg-white"
                                />
                              </td>
                              <td className="px-2 py-1.5">
                                <Input
                                  value={row.sf_object}
                                  onChange={(e) => handleCellChange(row.id, "sf_object", e.target.value)}
                                  className="h-8 text-xs border-transparent bg-transparent hover:border-slate-200 focus:border-slate-300 focus:bg-white"
                                />
                              </td>
                              <td className="px-2 py-1.5">
                                <Input
                                  value={row.sf_field}
                                  onChange={(e) => handleCellChange(row.id, "sf_field", e.target.value)}
                                  className="h-8 text-xs font-mono text-blue-700 border-transparent bg-transparent hover:border-slate-200 focus:border-slate-300 focus:bg-white"
                                />
                              </td>
                              <td className="px-2 py-1.5">
                                <Select
                                  value={row.enhancement_status}
                                  onValueChange={(val) => handleCellChange(row.id, "enhancement_status", val)}
                                >
                                  <SelectTrigger
                                    className={`h-8 text-xs border ${st.border} ${st.bg} ${st.text} font-semibold w-[145px]`}
                                    data-testid={`enh-status-${row.id}`}
                                  >
                                    <SelectValue />
                                  </SelectTrigger>
                                  <SelectContent>
                                    <SelectItem value="Current">Current</SelectItem>
                                    <SelectItem value="New Enhancement">New Enhancement</SelectItem>
                                  </SelectContent>
                                </Select>
                              </td>
                              <td className="px-2 py-1.5">
                                <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                                  <button
                                    onClick={() => saveRow(row)}
                                    disabled={saving[row.id]}
                                    className="p-1.5 rounded hover:bg-slate-100 text-slate-400 hover:text-green-600 transition-colors"
                                    title="Save changes"
                                    data-testid={`enh-save-${row.id}`}
                                  >
                                    {saving[row.id] ? (
                                      <Loader2 className="w-3.5 h-3.5 animate-spin" />
                                    ) : savedRows[row.id] ? (
                                      <Check className="w-3.5 h-3.5 text-green-500" />
                                    ) : (
                                      <Save className="w-3.5 h-3.5" />
                                    )}
                                  </button>
                                  <button
                                    onClick={() => deleteRow(row.id)}
                                    className="p-1.5 rounded hover:bg-red-50 text-slate-400 hover:text-red-500 transition-colors"
                                    title="Delete row"
                                    data-testid={`enh-delete-${row.id}`}
                                  >
                                    <Trash2 className="w-3.5 h-3.5" />
                                  </button>
                                </div>
                              </td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>
                {/* Add row within section */}
                <div className="px-5 py-2.5 border-t border-slate-100">
                  <button
                    onClick={() => addRowToSection(sectionName)}
                    className="flex items-center gap-1.5 text-xs font-medium text-slate-400 hover:text-blue-600 transition-colors"
                    data-testid={`enh-add-row-section-${sectionName}`}
                  >
                    <Plus className="w-3.5 h-3.5" />
                    Add row to {sectionName}
                  </button>
                </div>
              </CardContent>
            </Card>
            );
          })}

          {/* Create new section */}
          <Card className="border border-dashed border-blue-300 shadow-sm bg-white mt-4" data-testid="enh-new-section-card">
            <CardContent className="p-5">
              <div className="flex items-center gap-3">
                <FolderPlus className="w-5 h-5 text-blue-400 flex-shrink-0" />
                <Input
                  value={newSectionName}
                  onChange={(e) => setNewSectionName(e.target.value)}
                  placeholder="Enter new section name..."
                  className="h-9 text-sm flex-1"
                  data-testid="enh-new-section-name-input"
                  onKeyDown={(e) => {
                    if (e.key === "Enter") createNewSection();
                  }}
                />
                <Button
                  onClick={createNewSection}
                  disabled={!newSectionName.trim()}
                  className="bg-blue-600 hover:bg-blue-700 text-white shadow-sm"
                  data-testid="enh-create-section-btn"
                >
                  <Plus className="w-4 h-4 mr-2" />
                  Create Section
                </Button>
              </div>
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
};
