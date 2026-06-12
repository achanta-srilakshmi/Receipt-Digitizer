import { useQuery } from "@tanstack/react-query";

import { ExportButton } from "../components/ExportButton";
import { ProgressTracker } from "../components/ProgressTracker";
import { ReceiptCard } from "../components/ReceiptCard";
import { ReceiptHistory } from "../components/ReceiptHistory";
import { UploadZone } from "../components/UploadZone";
import { getReceiptHistory } from "../lib/api";
import { useReceiptUpload } from "../hooks/useReceiptUpload";

export default function HomePage() {
 const { file, status, receipt, error, handleFileSelected, reset } = useReceiptUpload({
  onSuccess: async () => {
    await historyQuery.refetch();
  },
});

  const historyQuery = useQuery({
    queryKey: ["history"],
    queryFn: getReceiptHistory,
    retry: false,
  });

  return (
    <div className="mx-auto max-w-2xl px-4 py-8">
      {/* Section 1: App Header */}
      <div className="mb-8 text-center">
        <h1 className="text-3xl font-bold text-slate-900">Receipt Digitizer</h1>
        <p className="mt-2 text-slate-600">Upload a receipt image to extract structured data</p>
      </div>

      {/* Section 2: UploadZone */}
{(status === "idle" || status === "failed") && (
  <div className="mb-8">
    <UploadZone onFileSelected={handleFileSelected} />
  </div>
)}

{/* Section 2b: File Preview (persists during upload) */}
{file && status !== "idle" && (
  <div className="mb-8 rounded-xl border border-slate-200 p-4 bg-slate-50">
    <img 
      src={URL.createObjectURL(file)} 
      alt="Receipt preview" 
      className="h-40 w-auto rounded-md border border-slate-200" 
    />
    <p className="mt-3 text-sm font-medium text-slate-700">{file.name}</p>
    <p className="text-xs text-slate-500">{(file.size / (1024 * 1024)).toFixed(2)} MB</p>
  </div>
)}

{/* Section 3: ProgressTracker */}
{status !== "idle" && (
  <div className="mb-8">
    <ProgressTracker status={status} />
  </div>
)}

      {/* Section 4: ReceiptCard + ExportButton */}
      {status === "complete" && receipt ? (
        <div className="mb-8 space-y-4">
          <ReceiptCard receipt={receipt} />
          <div className="flex items-center justify-between">
            <ExportButton receiptId={receipt.receiptId} disabled={false} />
            <button
              type="button"
              onClick={reset}
              className="text-sm font-medium text-blue-600 hover:text-blue-700"
            >
              Start Over
            </button>
          </div>
        </div>
      ) : null}

      {/* Section 5 & 6: Error Message + Reset Button (when status="failed") */}
      {status === "failed" && error ? (
        <div className="mb-8 rounded-lg border border-red-200 bg-red-50 p-4">
          <p className="text-sm text-red-700">{error}</p>
          <button
            type="button"
            onClick={reset}
            className="mt-3 inline-block text-sm font-medium text-red-600 hover:text-red-700"
          >
            Try Again
          </button>
        </div>
      ) : null}

      {/* Section 7: Receipt History */}
      <div>
        <h2 className="mb-4 text-lg font-bold text-slate-900">Receipt History</h2>
        {historyQuery.isLoading ? (
          <div className="rounded-lg border border-slate-200 bg-white p-4 text-center text-slate-500">
            Loading receipts...
          </div>
        ) : historyQuery.isError ? (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            Failed to load receipt history.
          </div>
        ) : (
          <ReceiptHistory items={historyQuery.data || []} />
        )}
      </div>
    </div>
  );
}
