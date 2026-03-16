import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { ChevronRight } from "lucide-react";

const flowSteps = [
  { label: "Applicant Submits in CAS", sub: "Source System" },
  { label: "WebAdmit API Export", sub: "Data Pipeline" },
  { label: "Advisor Opens App Manually", sub: "Manual Step", manual: true },
  { label: "Advisor Copies Reference, Degree, Hours", sub: "Field-by-Field", manual: true },
  { label: "Advisor Checks Prerequisites", sub: "Judgment Call", manual: true },
  { label: "Application Reviewed", sub: "Complete" },
];

export const AsIsProcessFlow = () => {
  return (
    <div data-testid="asis-process-flow-panel">
      <p className="text-xs font-semibold tracking-widest uppercase text-[#475569] mb-3">Current State</p>
      <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-slate-900 font-['Outfit']">As-Is Process Flow</h1>
      <p className="text-base text-slate-500 mt-2">How the current WebAdmit to Salesforce workflow operates</p>

      <Separator className="my-8 bg-slate-200" />

      <Card className="border border-slate-200 shadow-sm bg-white" data-testid="asis-flow-diagram">
        <CardContent className="p-8">
          <h3 className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-6">Current Process Flow</h3>
          <div className="flex flex-wrap items-center justify-center gap-2 md:gap-0">
            {flowSteps.map((step, i) => (
              <div key={i} className="flex items-center">
                <div className={`flow-node ${step.manual ? "manual" : ""}`} data-testid={`asis-flow-node-${i}`}>
                  <p className="font-semibold text-sm font-['Outfit']">{step.label}</p>
                  <p className="text-xs text-slate-400 mt-0.5">{step.sub}</p>
                </div>
                {i < flowSteps.length - 1 && <div className="flow-connector hidden md:flex"><ChevronRight className="w-5 h-5" /></div>}
              </div>
            ))}
          </div>
          <div className="mt-6 flex items-center gap-4 justify-center text-xs text-slate-400">
            <span className="flex items-center gap-1.5"><span className="w-3 h-3 rounded border border-slate-300 bg-white inline-block" /> Automated</span>
            <span className="flex items-center gap-1.5"><span className="w-3 h-3 rounded border border-red-200 bg-red-50 inline-block" /> Manual</span>
          </div>
        </CardContent>
      </Card>

      <Card className="border border-slate-200 shadow-sm bg-white mt-6">
        <CardContent className="p-6">
          <h3 className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-4">Key Issues</h3>
          <ul className="space-y-3">
            {["3 manual steps create bottleneck", "Advisor copies data field-by-field from CAS to Salesforce", "Prerequisites review gets less focus due to data entry overhead", "Applications sit in queue longer"].map((item, i) => (
              <li key={i} className="flex items-start gap-3 text-sm text-slate-600">
                <span className="w-1.5 h-1.5 rounded-full bg-red-400 mt-2 flex-shrink-0" />
                {item}
              </li>
            ))}
          </ul>
        </CardContent>
      </Card>
    </div>
  );
};
