import { useMemo, useState } from "react";

import type { ReceiptResponse } from "../types/receipt";

type ReceiptCardProps = {
  receipt: ReceiptResponse;
};

export function ReceiptCard({ receipt }: ReceiptCardProps) {
  const [showConfidence, setShowConfidence] = useState(false);

  const badgeClass = useMemo(() => {
    if (receipt.validation.status === "PASS") {
      return "bg-green-100 text-green-800";
    }
    if (receipt.validation.status === "WARN") {
      return "bg-amber-100 text-amber-800";
    }
    return "bg-red-100 text-red-800";
  }, [receipt.validation.status]);

  const hasFlags = receipt.validation.flags.length > 0;

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h3 className="text-xl font-bold text-slate-800">{receipt.extracted.vendor || "Unknown Vendor"}</h3>
          <p className="text-sm text-slate-500">{receipt.extracted.date || "-"}</p>
        </div>
        <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">
          {receipt.extracted.currency || "N/A"}
        </span>
      </div>

      <div className="mt-4 overflow-hidden rounded-lg border border-slate-200">
        <table className="min-w-full">
          <thead className="bg-slate-50">
            <tr>
              <th className="px-4 py-2 text-left text-xs font-semibold text-slate-600 uppercase">Description</th>
              <th className="px-4 py-2 text-right text-xs font-semibold text-slate-600 uppercase">Amount</th>
            </tr>
          </thead>
          <tbody>
            {receipt.extracted.lineItems.map((item, index) => (
              <tr key={`${item.description}-${index}`} className="border-t border-slate-100">
                <td className="px-4 py-2 text-sm text-slate-700">{item.description}</td>
                <td className="px-4 py-2 text-sm text-right text-slate-700">{item.amount.toFixed(2)}</td>
              </tr>
            ))}
          </tbody>
          <tfoot className="bg-slate-50 border-t border-slate-200">
            <tr>
              <td className="px-4 py-2 text-sm text-slate-600">Subtotal</td>
              <td className="px-4 py-2 text-sm text-right text-slate-600">{receipt.extracted.subtotal.toFixed(2)}</td>
            </tr>
            <tr>
              <td className="px-4 py-2 text-sm text-slate-600">Tax</td>
              <td className="px-4 py-2 text-sm text-right text-slate-600">{receipt.extracted.tax.toFixed(2)}</td>
            </tr>
            <tr>
              <td className="px-4 py-2 text-sm font-bold text-slate-800">Total</td>
              <td className="px-4 py-2 text-sm text-right font-bold text-slate-800">{receipt.extracted.total.toFixed(2)}</td>
            </tr>
          </tfoot>
        </table>
      </div>

      <div className="mt-4 flex items-center gap-3">
        <span className={`rounded-full px-3 py-1 text-xs font-semibold ${badgeClass}`}>
          {receipt.validation.status}
        </span>
        <button
          type="button"
          className="text-sm font-medium text-blue-600 hover:text-blue-700"
          onClick={() => setShowConfidence((value) => !value)}
        >
          {showConfidence ? "Hide Confidence" : "Show Confidence"}
        </button>
      </div>

      {showConfidence ? (
        <div className="mt-4 space-y-2">
          {Object.entries(receipt.validation.confidence).map(([field, value]) => {
            const percentage = Math.max(0, Math.min(100, Math.round(value * 100)));
            return (
              <div key={field}>
                <div className="mb-1 flex justify-between text-xs text-slate-600">
                  <span>{field}</span>
                  <span>{percentage}%</span>
                </div>
                <div className="h-2 w-full rounded bg-slate-200">
                  <div className="h-2 rounded bg-blue-500" style={{ width: `${percentage}%` }} />
                </div>
              </div>
            );
          })}
        </div>
      ) : null}

      {hasFlags ? (
        <div
          className={`mt-4 rounded-lg border p-3 text-sm ${
            receipt.validation.status === "FAIL"
              ? "border-red-200 bg-red-50 text-red-700"
              : "border-amber-200 bg-amber-50 text-amber-700"
          }`}
        >
          <p className="font-semibold">Validation Flags</p>
          <ul className="mt-2 list-disc pl-5">
            {receipt.validation.flags.map((flag) => (
              <li key={flag}>{flag}</li>
            ))}
          </ul>
        </div>
      ) : null}
    </div>
  );
}
