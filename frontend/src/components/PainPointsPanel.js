import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";

const painPoints = [
  {
    id: 1,
    title: "Manual Reference Transcription",
    description:
      "Reference type information (Clinician, Instructor, etc.) must be manually read from CAS and transcribed into Salesforce picklist fields for each applicant.",
  },
  {
    id: 2,
    title: "Degree Fields Copied Field-by-Field",
    description:
      "Degree data including degree code, college name, date, and major must be individually copied and formatted into three separate Salesforce free-text fields.",
  },
  {
    id: 3,
    title: "Observation Hours Manual Summation",
    description:
      "Advisors must manually sum verified observation hours from CAS and enter the total into Salesforce. Only OTCAS and PTCAS programs require this step.",
  },
  {
    id: 4,
    title: "Applications Sit in Queue Longer",
    description:
      "The cumulative data entry overhead extends the time each application spends waiting for review, creating a backlog that impacts processing timelines.",
  },
  {
    id: 5,
    title: "Prerequisite Review Gets Less Focus",
    description:
      "Because advisors spend significant time on rote data entry tasks, the most judgment-intensive work \u2014 prerequisite review \u2014 receives less dedicated attention.",
  },
];

export const PainPointsPanel = () => {
  return (
    <div data-testid="painpoints-panel">
      <p className="text-xs font-semibold tracking-widest uppercase text-[#FF6B6B] mb-3">
        Current Challenges
      </p>
      <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-slate-900 font-['Outfit']">
        Pain Points
      </h1>
      <p className="text-base text-slate-500 mt-2">
        Key friction areas in the current manual review workflow
      </p>

      <Separator className="my-8 bg-slate-200" />

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5" data-testid="pain-points-grid">
        {painPoints.map((point, i) => (
          <Card
            key={point.id}
            className={`border border-slate-200 shadow-sm bg-white border-l-4 border-l-[#FF6B6B] hover:shadow-md transition-all duration-300 hover:-translate-y-1 stagger-${i + 1} ${
              i === 4 ? "md:col-span-2 lg:col-span-1" : ""
            }`}
            data-testid={`pain-point-card-${point.id}`}
          >
            <CardContent className="p-6">
              <div className="flex items-start gap-4">
                <span className="flex-shrink-0 w-8 h-8 rounded-full bg-red-50 text-[#FF6B6B] flex items-center justify-center text-sm font-bold font-['Outfit']">
                  {point.id}
                </span>
                <div>
                  <h3 className="text-base font-semibold text-slate-800 font-['Outfit'] mb-2">
                    {point.title}
                  </h3>
                  <p className="text-sm text-slate-500 leading-relaxed">
                    {point.description}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
};
