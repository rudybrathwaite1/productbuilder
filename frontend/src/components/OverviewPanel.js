import { useState, useEffect, useCallback } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Pencil, Check, X } from "lucide-react";
import axios from "axios";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export const OverviewPanel = () => {
  const [goalText, setGoalText] = useState("");
  const [editing, setEditing] = useState(false);
  const [editText, setEditText] = useState("");
  const [saving, setSaving] = useState(false);

  const fetchGoal = useCallback(async () => {
    try { const r = await axios.get(`${API}/project-goal`); setGoalText(r.data.text); } catch (e) { console.error(e); }
  }, []);

  useEffect(() => { fetchGoal(); }, [fetchGoal]);

  const startEdit = () => { setEditText(goalText); setEditing(true); };
  const cancelEdit = () => { setEditing(false); setEditText(""); };

  const saveGoal = async () => {
    setSaving(true);
    try { await axios.put(`${API}/project-goal`, { text: editText }); setGoalText(editText); setEditing(false); } catch (e) { console.error(e); }
    setSaving(false);
  };

  return (
    <div data-testid="overview-panel">
      <p className="text-xs font-semibold tracking-widest uppercase text-[#00D4C8] mb-3">Integration Proposal</p>
      <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-slate-900 font-['Outfit'] leading-tight" data-testid="overview-title">CAS Enhancements</h1>
      <p className="text-base sm:text-lg text-slate-500 mt-2 font-medium">WebAdmit to Salesforce Integration</p>
      <Separator className="my-8 bg-slate-200" />

      <Card className="border border-slate-200 shadow-sm bg-white" data-testid="overview-summary">
        <CardContent className="p-6">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-lg font-semibold text-slate-800 font-['Outfit']">Project Goal</h3>
            {!editing && (
              <button onClick={startEdit} className="p-1.5 rounded-md text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition-all" data-testid="project-goal-edit-btn">
                <Pencil className="w-4 h-4" />
              </button>
            )}
          </div>
          {editing ? (
            <div className="space-y-3">
              <Textarea value={editText} onChange={(e) => setEditText(e.target.value)} rows={6} className="text-sm" data-testid="project-goal-textarea" />
              <div className="flex gap-2">
                <Button onClick={saveGoal} disabled={saving} size="sm" className="bg-[#0F172A] hover:bg-slate-800 text-white" data-testid="project-goal-save-btn">
                  <Check className="w-4 h-4 mr-1" />{saving ? "Saving..." : "Save"}
                </Button>
                <Button onClick={cancelEdit} variant="outline" size="sm" data-testid="project-goal-cancel-btn"><X className="w-4 h-4 mr-1" />Cancel</Button>
              </div>
            </div>
          ) : (
            <p className="text-slate-600 leading-relaxed whitespace-pre-wrap" data-testid="project-goal-text">{goalText}</p>
          )}
        </CardContent>
      </Card>
    </div>
  );
};
