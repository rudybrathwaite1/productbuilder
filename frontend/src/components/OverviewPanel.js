import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";

export const OverviewPanel = () => {
  return (
    <div data-testid="overview-panel">
      <p className="text-xs font-semibold tracking-widest uppercase text-[#00D4C8] mb-3">
        Integration Proposal
      </p>
      <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-slate-900 font-['Outfit'] leading-tight" data-testid="overview-title">
        CAS Enhancements
      </h1>
      <p className="text-base sm:text-lg text-slate-500 mt-2 font-medium">
        WebAdmit to Salesforce Integration
      </p>

      <Separator className="my-8 bg-slate-200" />

      <Card className="border border-slate-200 shadow-sm bg-white" data-testid="overview-summary">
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
    </div>
  );
};
