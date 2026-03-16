import { useState, useEffect, useCallback } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { Send, MessageSquare, RefreshCw } from "lucide-react";
import axios from "axios";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

const preloadedQuotes = [
  {
    text: "Thank you so much for doing this! Nothing specific, other than just emphasizing that this will really help speed up the process for reviews, so they're not sitting in apps to be reviewed for so long!",
    author: "Advisor, Discovery Session",
  },
  {
    text: "I like the new process because it allows us to only focus on the prerequisites, which take the most time and need the most focus. Also having all the items filled in helps speed up the logging process. I wasn't sure if it would be needed, but when I had to go back and do it myself for the other 2, I wished it was there for me.",
    author: "Advisor, Discovery Session",
  },
];

const categoryColors = {
  Enhancement: { bg: "bg-blue-50", text: "text-blue-700", border: "border-blue-200" },
  Concern: { bg: "bg-orange-50", text: "text-orange-700", border: "border-orange-200" },
  Approval: { bg: "bg-green-50", text: "text-green-700", border: "border-green-200" },
  Bug: { bg: "bg-red-50", text: "text-red-700", border: "border-red-200" },
  Question: { bg: "bg-purple-50", text: "text-purple-700", border: "border-purple-200" },
};

const statusColors = {
  Open: { bg: "bg-slate-100", text: "text-slate-700" },
  "In Review": { bg: "bg-amber-50", text: "text-amber-700" },
  Resolved: { bg: "bg-green-50", text: "text-green-700" },
};

const statusCycle = { Open: "In Review", "In Review": "Resolved", Resolved: "Open" };

const roleColors = {
  Advisor: "bg-teal-50 text-teal-700 border-teal-200",
  AEA: "bg-blue-50 text-blue-700 border-blue-200",
  EA: "bg-indigo-50 text-indigo-700 border-indigo-200",
  Manager: "bg-amber-50 text-amber-700 border-amber-200",
  Developer: "bg-slate-100 text-slate-700 border-slate-200",
};

export const StakeholderFeedbackPanel = () => {
  const [feedbackItems, setFeedbackItems] = useState([]);
  const [summary, setSummary] = useState({ total: 0, breakdown: {} });
  const [formData, setFormData] = useState({
    stakeholder_name: "",
    role: "",
    category: "",
    comment: "",
  });
  const [submitting, setSubmitting] = useState(false);

  const fetchFeedback = useCallback(async () => {
    try {
      const [itemsRes, summaryRes] = await Promise.all([
        axios.get(`${API}/feedback`),
        axios.get(`${API}/feedback/summary`),
      ]);
      setFeedbackItems(itemsRes.data);
      setSummary(summaryRes.data);
    } catch (err) {
      console.error("Failed to fetch feedback:", err);
    }
  }, []);

  useEffect(() => {
    fetchFeedback();
  }, [fetchFeedback]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!formData.stakeholder_name || !formData.role || !formData.category || !formData.comment) return;
    setSubmitting(true);
    try {
      await axios.post(`${API}/feedback`, formData);
      setFormData({ stakeholder_name: "", role: "", category: "", comment: "" });
      await fetchFeedback();
    } catch (err) {
      console.error("Failed to submit feedback:", err);
    }
    setSubmitting(false);
  };

  const cycleStatus = async (item) => {
    const nextStatus = statusCycle[item.status];
    try {
      await axios.patch(`${API}/feedback/${item.id}/status`, { status: nextStatus });
      await fetchFeedback();
    } catch (err) {
      console.error("Failed to update status:", err);
    }
  };

  const formatTimestamp = (ts) => {
    const date = new Date(ts);
    return date.toLocaleDateString("en-US", {
      month: "short", day: "numeric", year: "numeric", hour: "2-digit", minute: "2-digit",
    });
  };

  return (
    <div data-testid="feedback-panel">
      <p className="text-xs font-semibold tracking-widest uppercase text-[#00D4C8] mb-3">
        Validation
      </p>
      <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-slate-900 font-['Outfit']">
        Stakeholder Feedback
      </h1>
      <p className="text-base text-slate-500 mt-2">
        Advisor discovery quotes and stakeholder input
      </p>

      <Separator className="my-8 bg-slate-200" />

      {/* Preloaded Quotes */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mb-8" data-testid="quote-cards">
        {preloadedQuotes.map((quote, i) => (
          <Card
            key={i}
            className="border border-slate-200 shadow-sm bg-white border-l-4 border-l-[#00D4C8]"
            data-testid={`quote-card-${i}`}
          >
            <CardContent className="p-6 quote-card">
              <p className="text-sm text-slate-600 italic leading-relaxed mb-4">
                {quote.text}
              </p>
              <p className="text-xs font-semibold text-slate-400">
                &mdash; {quote.author}
              </p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Summary Counter */}
      {summary.total > 0 && (
        <Card className="border border-slate-200 shadow-sm bg-white mb-6" data-testid="feedback-summary">
          <CardContent className="p-5 flex items-center gap-4 flex-wrap">
            <div className="flex items-center gap-2">
              <MessageSquare className="w-4 h-4 text-slate-400" />
              <span className="text-sm font-semibold text-slate-700">
                {summary.total} Feedback{summary.total !== 1 ? " Items" : " Item"}
              </span>
            </div>
            <Separator orientation="vertical" className="h-5" />
            <div className="flex items-center gap-2 flex-wrap">
              {Object.entries(summary.breakdown).map(([cat, count]) => {
                const colors = categoryColors[cat] || categoryColors.Enhancement;
                return (
                  <Badge
                    key={cat}
                    className={`${colors.bg} ${colors.text} ${colors.border} border hover:${colors.bg}`}
                  >
                    {cat}: {count}
                  </Badge>
                );
              })}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Feedback Form */}
      <Card className="border border-slate-200 shadow-sm bg-white mb-8" data-testid="feedback-form-card">
        <CardContent className="p-6">
          <h3 className="text-lg font-semibold text-slate-800 font-['Outfit'] mb-5">
            Submit Feedback
          </h3>
          <form onSubmit={handleSubmit} className="space-y-4" data-testid="feedback-form">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="text-sm font-medium text-slate-700 mb-1.5 block">
                  Stakeholder Name
                </label>
                <Input
                  data-testid="input-stakeholder-name"
                  placeholder="Enter name"
                  value={formData.stakeholder_name}
                  onChange={(e) =>
                    setFormData((prev) => ({ ...prev, stakeholder_name: e.target.value }))
                  }
                />
              </div>
              <div>
                <label className="text-sm font-medium text-slate-700 mb-1.5 block">
                  Role
                </label>
                <Select
                  value={formData.role}
                  onValueChange={(val) =>
                    setFormData((prev) => ({ ...prev, role: val }))
                  }
                >
                  <SelectTrigger data-testid="select-role">
                    <SelectValue placeholder="Select role" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="Advisor">Advisor</SelectItem>
                    <SelectItem value="AEA">AEA</SelectItem>
                    <SelectItem value="EA">EA</SelectItem>
                    <SelectItem value="Manager">Manager</SelectItem>
                    <SelectItem value="Developer">Developer</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div>
                <label className="text-sm font-medium text-slate-700 mb-1.5 block">
                  Feedback Category
                </label>
                <Select
                  value={formData.category}
                  onValueChange={(val) =>
                    setFormData((prev) => ({ ...prev, category: val }))
                  }
                >
                  <SelectTrigger data-testid="select-category">
                    <SelectValue placeholder="Select category" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="Bug">Bug</SelectItem>
                    <SelectItem value="Enhancement">Enhancement</SelectItem>
                    <SelectItem value="Concern">Concern</SelectItem>
                    <SelectItem value="Approval">Approval</SelectItem>
                    <SelectItem value="Question">Question</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
            <div>
              <label className="text-sm font-medium text-slate-700 mb-1.5 block">
                Comment
              </label>
              <Textarea
                data-testid="textarea-comment"
                placeholder="Share your feedback, concerns, or suggestions..."
                rows={4}
                value={formData.comment}
                onChange={(e) =>
                  setFormData((prev) => ({ ...prev, comment: e.target.value }))
                }
              />
            </div>
            <Button
              type="submit"
              disabled={submitting || !formData.stakeholder_name || !formData.role || !formData.category || !formData.comment}
              className="bg-[#0F172A] hover:bg-slate-800 text-white"
              data-testid="submit-feedback-btn"
            >
              <Send className="w-4 h-4 mr-2" />
              {submitting ? "Submitting..." : "Submit Feedback"}
            </Button>
          </form>
        </CardContent>
      </Card>

      {/* Feedback Action Cards */}
      <div className="flex flex-col gap-4" data-testid="feedback-cards-list">
        {feedbackItems.map((item) => {
          const catColor = categoryColors[item.category] || categoryColors.Enhancement;
          const statColor = statusColors[item.status] || statusColors.Open;
          const roleBadge = roleColors[item.role] || roleColors.Developer;
          return (
            <Card
              key={item.id}
              className="border border-slate-200 shadow-sm bg-white hover:shadow-md transition-all duration-300"
              data-testid={`feedback-card-${item.id}`}
            >
              <CardContent className="p-5">
                <div className="flex items-start justify-between gap-4 mb-3">
                  <div className="flex items-center gap-3 flex-wrap">
                    <span className="text-base font-semibold text-slate-800 font-['Outfit']">
                      {item.stakeholder_name}
                    </span>
                    <Badge className={`${roleBadge} border text-xs hover:opacity-90`}>
                      {item.role}
                    </Badge>
                    <Badge
                      className={`${catColor.bg} ${catColor.text} ${catColor.border} border text-xs hover:${catColor.bg}`}
                    >
                      {item.category}
                    </Badge>
                  </div>
                  <button
                    onClick={() => cycleStatus(item)}
                    className={`status-badge px-3 py-1 rounded-full text-xs font-semibold ${statColor.bg} ${statColor.text} flex items-center gap-1.5 border border-transparent hover:border-slate-300`}
                    data-testid={`status-toggle-${item.id}`}
                    title="Click to cycle status"
                  >
                    <RefreshCw className="w-3 h-3" />
                    {item.status}
                  </button>
                </div>
                <p className="text-sm text-slate-600 leading-relaxed mb-3">
                  {item.comment}
                </p>
                <p className="text-xs text-slate-400">
                  {formatTimestamp(item.timestamp)}
                </p>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {feedbackItems.length === 0 && (
        <div className="text-center py-12 text-slate-400" data-testid="no-feedback">
          <MessageSquare className="w-10 h-10 mx-auto mb-3 opacity-40" />
          <p className="text-sm">No feedback submitted yet. Use the form above to get started.</p>
        </div>
      )}
    </div>
  );
};
