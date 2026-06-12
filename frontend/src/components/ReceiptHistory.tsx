import type { ReceiptHistoryItem } from "../types/receipt";

type ReceiptHistoryProps = {
  items: ReceiptHistoryItem[];
};

export function ReceiptHistory({ items }: ReceiptHistoryProps) {
  if (items.length === 0) {
    return (
      <div className="rounded-xl border border-dashed border-slate-300 bg-white p-8 text-center text-slate-500">
        No receipts yet. Upload your first receipt.
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-slate-200 bg-white">
      <div className="grid grid-cols-4 gap-2 border-b border-slate-200 px-4 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
        <span>Vendor</span>
        <span>Date</span>
        <span className="text-right">Total</span>
        <span className="text-right">Status</span>
      </div>

      <div className="divide-y divide-slate-100">
        {items.map((item) => {
          const status = item.validationStatus ?? "UNKNOWN";
          const badgeClass =
            status === "PASS"
              ? "bg-green-100 text-green-700"
              : status === "WARN"
              ? "bg-amber-100 text-amber-700"
              : status === "FAIL"
              ? "bg-red-100 text-red-700"
              : "bg-slate-100 text-slate-700";

          return (
            <div key={item.receiptId} className="grid grid-cols-4 gap-2 px-4 py-3 text-sm text-slate-700">
              <span>{item.vendor || "Unknown"}</span>
              <span>{item.receiptDate || "-"}</span>
              <span className="text-right">{item.total !== null ? item.total.toFixed(2) : "-"}</span>
              <span className="text-right">
                <span className={`rounded-full px-2 py-1 text-xs font-semibold ${badgeClass}`}>{status}</span>
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
