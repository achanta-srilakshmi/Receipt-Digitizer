import { useEffect, useState } from "react";

import { exportReceiptPdf } from "../lib/api";

type ExportButtonProps = {
  receiptId: string;
  disabled: boolean;
};

export function ExportButton({ receiptId, disabled }: ExportButtonProps) {
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!success) {
      return;
    }
    const timer = window.setTimeout(() => setSuccess(false), 2000);
    return () => window.clearTimeout(timer);
  }, [success]);

  const handleExport = async () => {
    if (disabled || loading) {
      return;
    }

    setLoading(true);
    setError(null);
    setSuccess(false);

    try {
      await exportReceiptPdf(receiptId);
      setSuccess(true);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to export PDF.";
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <button
        type="button"
        disabled={disabled || loading}
        onClick={handleExport}
        className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:bg-slate-300"
      >
        {loading ? <span className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" /> : null}
        {success ? <span>✓</span> : null}
        <span>Export PDF</span>
      </button>

      {error ? <p className="mt-2 text-sm text-red-600">{error}</p> : null}
    </div>
  );
}
