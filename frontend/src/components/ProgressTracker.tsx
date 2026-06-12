type UploadStatus =
  | "idle"
  | "enhancing"
  | "extracting"
  | "validating"
  | "complete"
  | "failed";

type ProgressTrackerProps = {
  status: UploadStatus;
};

type Step = {
  key: "enhancing" | "extracting" | "validating" | "complete";
  label: string;
};

const steps: Step[] = [
  { key: "enhancing", label: "Enhancing" },
  { key: "extracting", label: "Extracting" },
  { key: "validating", label: "Validating" },
  { key: "complete", label: "Done" },
];

const order: UploadStatus[] = ["idle", "enhancing", "extracting", "validating", "complete", "failed"];

export function ProgressTracker({ status }: ProgressTrackerProps) {
  if (status === "idle") {
    return null;
  }

const activeIndex =
  status === "failed"
    ? order.indexOf("validating")
    : status === "complete"
    ? steps.length - 1
    : steps.findIndex((step) => step.key === status);

  return (
    <div className="w-full rounded-xl border border-slate-200 bg-white p-4">
      <div className="grid grid-cols-4 gap-2">
        {steps.map((step, index) => {
const isCompleted = status !== "failed" && (index < activeIndex || status === "complete");          const isActive = index === activeIndex && status !== "complete";
          const isFailed = status === "failed" && index === activeIndex;

          const base = "flex items-center justify-center gap-2 rounded-lg px-2 py-3 text-sm font-medium";
          const stateClass = isFailed
            ? "bg-red-50 text-red-700 border border-red-200"
            : isCompleted
            ? "bg-green-50 text-green-700 border border-green-200"
            : isActive
            ? "bg-blue-50 text-blue-700 border border-blue-200 animate-pulse"
            : "bg-slate-100 text-slate-500 border border-slate-200";

          return (
            <div key={step.key} className={`${base} ${stateClass}`}>
              {isFailed ? <span>✕</span> : null}
              {isCompleted ? <span>✓</span> : null}
              <span>{step.label}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
