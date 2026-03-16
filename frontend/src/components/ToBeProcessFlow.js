import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { Badge } from "@/components/ui/badge";
import { ChevronRight, ArrowRight } from "lucide-react";

const flowSteps = [
  { label: "Applicant Submits in CAS", sub: "Source System", type: "normal" },
  { label: "WebAdmit API Export", sub: "Data Pipeline", type: "normal" },
  { label: "Automation Layer", sub: "Transform & Map", type: "highlighted" },
  { label: "Advisor Reviews", sub: "Prerequisites Focus", type: "normal" },
  { label: "Application Reviewed", sub: "Complete", type: "normal" },
];

const pipelineRules = [
  { id: 1, source: "reference_evaluation_status + reference_occupation_name", rule: 'IF Completed AND PT/OT/SLP THEN "Clinician"', dest: "Reference 1 / Reference 2", color: "#F5B731", bgColor: "bg-amber-50", borderColor: "border-amber-200" },
  { id: 2, source: "college_degree + code + name + date + major", rule: "Concatenate fields by degree type", dest: "OTS Degree Conferred Notes", color: "#00D4C8", bgColor: "bg-teal-50", borderColor: "border-teal-200" },
  { id: 3, source: "observation_total_completed_hours", rule: "SUM if Verified (OTCAS/PTCAS only)", dest: "Observation Hours Notes", color: "#39D98A", bgColor: "bg-green-50", borderColor: "border-green-200" },
  { id: 4, source: 'prerequisite_fulfilled = "No"', rule: "Append unmet names to running list", dest: "Pending Items (Phase 2)", color: "#FF6B6B", bgColor: "bg-red-50", borderColor: "border-red-200" },
];

export const ToBeProcessFlow = () => {
  return (
    <div data-testid="tobe-process-flow-panel">
      <p className="text-xs font-semibold tracking-widest uppercase text-[#3B82F6] mb-3">Proposed State</p>
      <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-slate-900 font-['Outfit']">To-Be Process Flow</h1>
      <p className="text-base text-slate-500 mt-2">The enhanced workflow with an automation layer</p>

      <Separator className="my-8 bg-slate-200" />

      <Card className="border border-slate-200 shadow-sm bg-white mb-6" data-testid="tobe-flow-diagram">
        <CardContent className="p-8">
          <h3 className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-6">Enhanced Process Flow</h3>
          <div className="flex flex-wrap items-center justify-center gap-2 md:gap-0">
            {flowSteps.map((step, i) => (
              <div key={i} className="flex items-center">
                <div className={`flow-node ${step.type === "highlighted" ? "highlighted" : ""}`} data-testid={`tobe-flow-node-${i}`}>
                  <p className="font-semibold text-sm font-['Outfit']">{step.label}</p>
                  <p className="text-xs text-slate-400 mt-0.5">{step.sub}</p>
                </div>
                {i < flowSteps.length - 1 && <div className="flow-connector hidden md:flex"><ChevronRight className="w-5 h-5" /></div>}
              </div>
            ))}
          </div>
          <div className="mt-6 flex items-center gap-4 justify-center text-xs text-slate-400">
            <span className="flex items-center gap-1.5"><span className="w-3 h-3 rounded border border-slate-300 bg-white inline-block" /> Standard</span>
            <span className="flex items-center gap-1.5"><span className="w-3 h-3 rounded border border-blue-200 bg-blue-50 inline-block" /> Automation</span>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};
