import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { Settings, FileText, Layers, Zap } from "lucide-react";

const stats = [
  { label: "CAS Configs", value: "4", icon: Settings, color: "#F5B731", bg: "bg-amber-50" },
  { label: "Auto-Filled Fields", value: "6+", icon: FileText, color: "#00D4C8", bg: "bg-teal-50" },
  { label: "CAS Programs", value: "3", icon: Layers, color: "#A78BFA", bg: "bg-violet-50" },
  { label: "Faster Reviews", value: "\u2191", icon: Zap, color: "#39D98A", bg: "bg-green-50" },
];

export const OverviewPanel = () => {
  return (
    <div data-testid="overview-panel">
      {/* Eyebrow */}
      <p className="text-xs font-semibold tracking-widest uppercase text-[#00D4C8] mb-3">
        Integration Proposal
      </p>

      {/* Hero headline */}
      <h1
        className="text-4xl sm:text-5xl font-bold tracking-tight text-slate-900 font-['Outfit'] leading-tight"
        data-testid="overview-title"
      >
        CAS Enhancements
      </h1>
      <p className="text-base sm:text-lg text-slate-500 mt-2 font-medium">
        WebAdmit to Salesforce Integration
      </p>

      <Separator className="my-8 bg-slate-200" />

      {/* Stat cards */}
      <div
        className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5"
        data-testid="stat-cards"
      >
        {stats.map((stat, i) => {
          const Icon = stat.icon;
          return (
            <Card
              key={stat.label}
              className={`border border-slate-200 shadow-sm hover:shadow-md transition-all duration-300 hover:-translate-y-1 stagger-${i + 1} bg-white`}
              data-testid={`stat-card-${i}`}
            >
              <CardContent className="p-5 flex items-start justify-between">
                <div>
                  <p className="text-sm text-slate-500 font-medium">{stat.label}</p>
                  <p className="text-3xl font-bold text-slate-900 mt-1 font-['Outfit']">
                    {stat.value}
                  </p>
                </div>
                <div
                  className={`w-10 h-10 rounded-lg ${stat.bg} flex items-center justify-center flex-shrink-0`}
                >
                  <Icon className="w-5 h-5" style={{ color: stat.color }} />
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Summary */}
      <Card className="mt-8 border border-slate-200 shadow-sm bg-white" data-testid="overview-summary">
        <CardContent className="p-6">
          <h3 className="text-lg font-semibold text-slate-800 font-['Outfit'] mb-3">
            Project Goal
          </h3>
          <p className="text-slate-600 leading-relaxed">
            The CAS Enhancements project automates the population of{" "}
            <span className="font-semibold text-slate-800">References</span>,{" "}
            <span className="font-semibold text-slate-800">Degrees</span>, and{" "}
            <span className="font-semibold text-slate-800">Observation Hours</span>{" "}
            fields from the WebAdmit CAS API into Salesforce Lead records. By
            eliminating manual transcription of structured data, advisors can focus
            their time and cognitive bandwidth on{" "}
            <span className="font-semibold text-slate-800">prerequisite review</span>{" "}
            &mdash; the most judgment-intensive part of the application evaluation
            process. The integration targets CSDCAS, OTCAS, and PTCAS program
            configurations across four campus setups (FLSA, CASM, TXAU, TXDA).
          </p>
        </CardContent>
      </Card>

      {/* Enhancement pills */}
      <div className="mt-6 flex flex-wrap gap-2" data-testid="enhancement-pills">
        {["References", "Degrees", "Observation Hours", "Prerequisites (Phase 2)"].map(
          (item, i) => (
            <span
              key={item}
              className={`px-3 py-1.5 rounded-full text-xs font-semibold ${
                i === 3
                  ? "bg-red-50 text-red-600 border border-red-200"
                  : "bg-teal-50 text-teal-700 border border-teal-200"
              }`}
            >
              {item}
            </span>
          )
        )}
      </div>
    </div>
  );
};
