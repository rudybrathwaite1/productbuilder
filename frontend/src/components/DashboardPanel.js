import { useState, useEffect } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { Badge } from "@/components/ui/badge";
import { BarChart3, AlertCircle, CheckCircle2, Users, MessageSquare, ThumbsUp, ThumbsDown, FlaskConical, Milestone, Bell } from "lucide-react";
import axios from "axios";
import { useAuth } from "@/contexts/AuthContext";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export const DashboardPanel = () => {
  const { selectedProduct } = useAuth();
  const productId = selectedProduct?.id;
  const [data, setData] = useState(null);

  useEffect(() => {
    const params = productId ? { product_id: productId } : {};
    axios.get(`${API}/dashboard`, { params }).then((r) => setData(r.data)).catch(console.error);
  }, [productId]);

  if (!data) return <div className="flex items-center justify-center py-20 text-slate-400">Loading dashboard...</div>;

  const cards = [
    { label: "Stakeholders", value: data.stakeholders, icon: Users, color: "#00D4C8", bg: "bg-teal-50" },
    { label: "Pain Points", value: `${data.painpoints.completed}/${data.painpoints.total}`, sub: "resolved", icon: AlertCircle, color: "#FF6B6B", bg: "bg-red-50" },
    { label: "Requirements", value: `${data.requirements.completed}/${data.requirements.total}`, sub: "done", icon: CheckCircle2, color: "#39D98A", bg: "bg-green-50" },
    { label: "UAT Items", value: `${data.uat.completed}/${data.uat.total}`, sub: "passed", icon: FlaskConical, color: "#A78BFA", bg: "bg-violet-50" },
    { label: "Completed", value: `${data.milestones.completed}/${data.milestones.total}`, sub: "milestones", icon: Milestone, color: "#3B82F6", bg: "bg-blue-50" },
    { label: "In Progress", value: data.milestones.in_progress, sub: "milestones", icon: Milestone, color: "#22C55E", bg: "bg-green-50" },
    { label: "Delayed/At Risk", value: data.milestones.delayed, sub: "milestones", icon: Milestone, color: "#EF4444", bg: "bg-red-50" },
    { label: "Feedback", value: data.feedback.total, sub: data.feedback.needs_response > 0 ? `${data.feedback.needs_response} needs response` : null, icon: MessageSquare, color: "#64748B", bg: "bg-slate-100", alert: data.feedback.needs_response > 0 ? data.feedback.needs_response : 0 },
  ];

  const goPercent = data.gonogo.total > 0 ? Math.round((data.gonogo.go / data.gonogo.total) * 100) : 0;

  return (
    <div data-testid="dashboard-panel">
      <p className="text-xs font-semibold tracking-widest uppercase text-[#00D4C8] mb-3">Project Overview</p>
      <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-slate-900 font-['Outfit']">Dashboard</h1>
      <p className="text-base text-slate-500 mt-2">{selectedProduct?.name || "Product Builder"} at a glance</p>

      <Separator className="my-8 bg-slate-200" />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5 mb-8" data-testid="dashboard-cards">
        {cards.map((c) => {
          const Icon = c.icon;
          return (
            <Card key={c.label} className="border border-slate-200 shadow-sm bg-white hover:shadow-md transition-all duration-300 hover:-translate-y-1 relative">
              {c.alert > 0 && (
                <div className="absolute -top-2 -right-2 w-6 h-6 rounded-full bg-red-500 text-white text-xs font-bold flex items-center justify-center shadow-md animate-pulse" data-testid="feedback-alert-badge">
                  {c.alert}
                </div>
              )}
              <CardContent className="p-5 flex items-start justify-between">
                <div>
                  <p className="text-sm text-slate-500 font-medium">{c.label}</p>
                  <p className="text-3xl font-bold text-slate-900 mt-1 font-['Outfit']">{c.value}</p>
                  {c.sub && <p className={`text-xs mt-0.5 ${c.alert > 0 ? "text-red-500 font-semibold" : "text-slate-400"}`}>{c.sub}</p>}
                </div>
                <div className={`w-10 h-10 rounded-lg ${c.bg} flex items-center justify-center flex-shrink-0`}>
                  <Icon className="w-5 h-5" style={{ color: c.color }} />
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Go/No-Go Summary */}
      <Card className="border border-slate-200 shadow-sm bg-white" data-testid="dashboard-gonogo">
        <CardContent className="p-6">
          <h3 className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-4">Go / No-Go Status</h3>
          {data.gonogo.total > 0 ? (
            <div className="flex items-center gap-6">
              <div className="flex items-center gap-3">
                <div className="flex items-center gap-2">
                  <ThumbsUp className="w-5 h-5 text-green-500" />
                  <span className="text-2xl font-bold text-slate-900 font-['Outfit']">{data.gonogo.go}</span>
                  <span className="text-sm text-slate-400">Go</span>
                </div>
                <div className="flex items-center gap-2">
                  <ThumbsDown className="w-5 h-5 text-red-500" />
                  <span className="text-2xl font-bold text-slate-900 font-['Outfit']">{data.gonogo.nogo}</span>
                  <span className="text-sm text-slate-400">No Go</span>
                </div>
              </div>
              <div className="flex-1">
                <div className="h-3 bg-slate-100 rounded-full overflow-hidden">
                  <div className="h-full bg-green-500 rounded-full transition-all duration-500" style={{ width: `${goPercent}%` }} />
                </div>
                <p className="text-xs text-slate-400 mt-1">{goPercent}% approval</p>
              </div>
            </div>
          ) : (
            <p className="text-sm text-slate-400">No votes yet. Add stakeholders and start voting in the Go/No-Go section.</p>
          )}
        </CardContent>
      </Card>
    </div>
  );
};
