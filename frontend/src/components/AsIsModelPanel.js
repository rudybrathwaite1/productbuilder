import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import {
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow,
} from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { ChevronRight } from "lucide-react";

const flowSteps = [
  { label: "Applicant Submits in CAS", sub: "Source System", highlighted: false },
  { label: "WebAdmit API Export", sub: "Data Pipeline", highlighted: false },
  { label: "Advisor Opens App Manually", sub: "Manual Step", manual: true },
  { label: "Advisor Copies Reference, Degree, Hours", sub: "Field-by-Field", manual: true },
  { label: "Advisor Checks Prerequisites", sub: "Judgment Call", manual: true },
  { label: "Application Reviewed", sub: "Complete", highlighted: false },
];

const mappingData = [
  { section: "Applicant", casField: "cas_id", sfField: "CAS_ID__c", process: "Manual" },
  { section: "Applicant", casField: "first_name", sfField: "FirstName / Company", process: "Manual" },
  { section: "Designation", casField: "designation", sfField: "Term__c", process: "Manual" },
  { section: "Colleges", casField: "college_degree", sfField: "Bachelor_Degree_Awarded_CAS__c", process: "Manual" },
  { section: "Observation", casField: "observation_total_completed_hours", sfField: "Observation_Hours_Notes__c", process: "Manual" },
  { section: "References", casField: "reference_evaluation_status", sfField: "Reference_1__c / Reference_2__c", process: "Manual" },
];

export const AsIsModelPanel = () => {
  return (
    <div data-testid="asis-panel">
      <p className="text-xs font-semibold tracking-widest uppercase text-[#475569] mb-3">
        Current State
      </p>
      <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-slate-900 font-['Outfit']">
        As-Is Model
      </h1>
      <p className="text-base text-slate-500 mt-2">
        How the current WebAdmit to Salesforce workflow operates
      </p>

      <Separator className="my-8 bg-slate-200" />

      {/* Flow Diagram */}
      <Card className="border border-slate-200 shadow-sm bg-white mb-8" data-testid="asis-flow-diagram">
        <CardContent className="p-6">
          <h3 className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-5">
            Current Process Flow
          </h3>
          <div className="flex flex-wrap items-center justify-center gap-2 md:gap-0">
            {flowSteps.map((step, i) => (
              <div key={i} className="flex items-center">
                <div
                  className={`flow-node ${step.manual ? "manual" : ""} ${step.highlighted ? "highlighted" : ""}`}
                  data-testid={`asis-flow-node-${i}`}
                >
                  <p className="font-semibold text-sm font-['Outfit']">{step.label}</p>
                  <p className="text-xs text-slate-400 mt-0.5">{step.sub}</p>
                </div>
                {i < flowSteps.length - 1 && (
                  <div className="flow-connector hidden md:flex">
                    <ChevronRight className="w-5 h-5" />
                  </div>
                )}
              </div>
            ))}
          </div>
          <div className="mt-4 flex items-center gap-4 justify-center text-xs text-slate-400">
            <span className="flex items-center gap-1.5">
              <span className="w-3 h-3 rounded border border-slate-300 bg-white inline-block" /> Automated
            </span>
            <span className="flex items-center gap-1.5">
              <span className="w-3 h-3 rounded border border-red-200 bg-red-50 inline-block" /> Manual
            </span>
          </div>
        </CardContent>
      </Card>

      {/* Mapping Table */}
      <Card className="border border-slate-200 shadow-sm bg-white" data-testid="asis-mapping-table">
        <CardContent className="p-6">
          <h3 className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-5">
            Current Field Mapping
          </h3>
          <div className="rounded-lg border border-slate-200 overflow-hidden">
            <Table>
              <TableHeader>
                <TableRow className="bg-slate-50">
                  <TableHead className="font-semibold text-slate-700">Section</TableHead>
                  <TableHead className="font-semibold text-slate-700">CAS API Field</TableHead>
                  <TableHead className="font-semibold text-slate-700">Salesforce Field</TableHead>
                  <TableHead className="font-semibold text-slate-700">Process</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {mappingData.map((row, i) => (
                  <TableRow key={i} data-testid={`mapping-row-${i}`}>
                    <TableCell>
                      <Badge variant="secondary" className="bg-slate-100 text-slate-600 font-medium">
                        {row.section}
                      </Badge>
                    </TableCell>
                    <TableCell>
                      <code className="mono-field">{row.casField}</code>
                    </TableCell>
                    <TableCell>
                      <code className="sf-field">{row.sfField}</code>
                    </TableCell>
                    <TableCell>
                      <Badge className="bg-amber-50 text-amber-700 border border-amber-200 hover:bg-amber-50">
                        {row.process}
                      </Badge>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};
