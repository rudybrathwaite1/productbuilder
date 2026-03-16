import { useState, useEffect, useCallback } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Plus, Trash2, Pencil, Check, X, Users } from "lucide-react";
import axios from "axios";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export const StakeholdersPanel = () => {
  const [stakeholders, setStakeholders] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({ name: "", position: "" });
  const [editingId, setEditingId] = useState(null);
  const [editData, setEditData] = useState({});

  const fetch = useCallback(async () => {
    try { const r = await axios.get(`${API}/stakeholders`); setStakeholders(r.data); } catch (e) { console.error(e); }
  }, []);

  useEffect(() => { fetch(); }, [fetch]);

  const add = async () => {
    if (!formData.name.trim()) return;
    try {
      const r = await axios.post(`${API}/stakeholders`, formData);
      setStakeholders((p) => [r.data, ...p]);
      setFormData({ name: "", position: "" });
      setShowForm(false);
    } catch (e) { console.error(e); }
  };

  const save = async (s) => {
    try {
      const r = await axios.patch(`${API}/stakeholders/${s.id}`, editData);
      setStakeholders((p) => p.map((x) => (x.id === s.id ? r.data : x)));
      setEditingId(null);
    } catch (e) { console.error(e); }
  };

  const remove = async (id) => {
    try { await axios.delete(`${API}/stakeholders/${id}`); setStakeholders((p) => p.filter((x) => x.id !== id)); } catch (e) { console.error(e); }
  };

  return (
    <div data-testid="stakeholders-panel">
      <p className="text-xs font-semibold tracking-widest uppercase text-[#00D4C8] mb-3">Team</p>
      <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-slate-900 font-['Outfit']">Stakeholders</h1>
      <p className="text-base text-slate-500 mt-2">Project stakeholders and their roles</p>

      <Separator className="my-8 bg-slate-200" />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4" data-testid="stakeholders-list">
        {stakeholders.map((s) => (
          <Card key={s.id} className="border border-slate-200 shadow-sm bg-white hover:shadow-md transition-all" data-testid={`stakeholder-${s.id}`}>
            <CardContent className="p-5">
              {editingId === s.id ? (
                <div className="space-y-2">
                  <Input value={editData.name ?? s.name} onChange={(e) => setEditData((p) => ({ ...p, name: e.target.value }))} className="h-8 text-sm font-semibold" autoFocus />
                  <Input value={editData.position ?? s.position} onChange={(e) => setEditData((p) => ({ ...p, position: e.target.value }))} className="h-8 text-xs" placeholder="Position" />
                  <div className="flex gap-1">
                    <Button size="sm" onClick={() => save(s)} className="h-7 bg-green-600 hover:bg-green-700 text-white text-xs"><Check className="w-3 h-3 mr-1" />Save</Button>
                    <Button size="sm" variant="outline" onClick={() => setEditingId(null)} className="h-7 text-xs"><X className="w-3 h-3 mr-1" />Cancel</Button>
                  </div>
                </div>
              ) : (
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-full bg-teal-50 flex items-center justify-center flex-shrink-0">
                      <span className="text-sm font-bold text-teal-700 font-['Outfit']">{s.name.charAt(0).toUpperCase()}</span>
                    </div>
                    <div>
                      <p className="text-sm font-semibold text-slate-800">{s.name}</p>
                      {s.position && <Badge className="bg-slate-100 text-slate-500 border border-slate-200 text-[10px] mt-1 hover:bg-slate-100">{s.position}</Badge>}
                    </div>
                  </div>
                  <div className="flex gap-1">
                    <button onClick={() => { setEditingId(s.id); setEditData({}); }} className="p-1 rounded hover:bg-slate-100 text-slate-300 hover:text-slate-600"><Pencil className="w-3.5 h-3.5" /></button>
                    <button onClick={() => remove(s.id)} className="p-1 rounded hover:bg-red-50 text-slate-300 hover:text-red-500"><Trash2 className="w-3.5 h-3.5" /></button>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        ))}
      </div>

      {stakeholders.length === 0 && (
        <div className="text-center py-12 text-slate-400"><Users className="w-10 h-10 mx-auto mb-3 opacity-40" /><p className="text-sm">No stakeholders yet.</p></div>
      )}

      {showForm ? (
        <Card className="mt-6 border border-slate-200 shadow-sm bg-white" data-testid="add-stakeholder-form">
          <CardContent className="p-6">
            <h3 className="text-sm font-semibold text-slate-700 font-['Outfit'] mb-4">Add Stakeholder</h3>
            <div className="flex items-end gap-3">
              <div className="flex-1"><label className="text-xs font-medium text-slate-500 mb-1 block">Name</label>
                <Input value={formData.name} onChange={(e) => setFormData((p) => ({ ...p, name: e.target.value }))} placeholder="Full name" data-testid="stakeholder-name-input" /></div>
              <div className="flex-1"><label className="text-xs font-medium text-slate-500 mb-1 block">Position</label>
                <Input value={formData.position} onChange={(e) => setFormData((p) => ({ ...p, position: e.target.value }))} placeholder="e.g. Advisor, Manager" data-testid="stakeholder-position-input" /></div>
              <Button onClick={add} disabled={!formData.name.trim()} className="bg-[#0F172A] hover:bg-slate-800 text-white" data-testid="stakeholder-submit-btn"><Plus className="w-4 h-4 mr-2" />Add</Button>
              <Button variant="outline" onClick={() => setShowForm(false)}>Cancel</Button>
            </div>
          </CardContent>
        </Card>
      ) : (
        <Button onClick={() => setShowForm(true)} className="mt-6 bg-[#0F172A] hover:bg-slate-800 text-white shadow-sm" data-testid="add-stakeholder-btn"><Plus className="w-4 h-4 mr-2" />Add Stakeholder</Button>
      )}
    </div>
  );
};
