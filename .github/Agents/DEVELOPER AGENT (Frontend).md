### PROMPT F1 — TypeScript Types + API Client
**Open files:** `frontend/src/types/receipt.ts`, `frontend/src/lib/api.ts`

```
You are a Developer Agent. Create TypeScript types and API client for Receipt Digitizer frontend.

File 1 — frontend/src/types/receipt.ts:
(camelCase — API returns snake_case, transform in api.ts)

export interface LineItem {
  description: string;
  quantity: number | null;
  unitPrice: number | null;
  amount: number;
}
export interface ExtractedReceipt {
  vendor: string;
  date: string;
  currency: string;
  lineItems: LineItem[];
  subtotal: number;
  tax: number;
  total: number;
}
export interface ValidationResult {
  status: "PASS" | "WARN" | "FAIL";
  flags: string[];
  confidence: Record<string, number>;
}
export interface ReceiptResponse {
  receiptId: string;
  status: string;
  extracted: ExtractedReceipt;
  validation: ValidationResult;
}
export interface ReceiptHistoryItem {
  receiptId: string;
  vendor: string | null;
  receiptDate: string | null;
  total: number | null;
  validationStatus: string | null;
  createdAt: string;
}

No any types anywhere.

File 2 — frontend/src/lib/api.ts:
Base URL from import.meta.env.VITE_API_URL.
All fetch calls here. Throw Error on non-2xx responses.

export async function uploadReceipt(file: File): Promise<ReceiptResponse>
  POST VITE_API_URL/api/receipts/upload
  FormData with file field
  Transform snake_case response → camelCase ReceiptResponse before returning

export async function getReceipt(receiptId: string): Promise<ReceiptResponse>
  GET VITE_API_URL/api/receipts/{receiptId}

export async function getReceiptHistory(): Promise<ReceiptHistoryItem[]>
  GET VITE_API_URL/api/receipts/
  Transform each item snake_case → camelCase

export async function exportReceiptPdf(receiptId: string): Promise<void>
  GET VITE_API_URL/api/receipts/{receiptId}/export
  Receive blob, create object URL, trigger <a> download, revoke URL

Import all types from ../types/receipt.
```

### PROMPT F2 — All 5 React Components
**Open folder:** `frontend/src/components/`

```
You are a Developer Agent. Create all 5 React components for Receipt Digitizer.
All named exports. Functional components only. No any types. Tailwind only.

Component 1 — UploadZone.tsx:
Props: { onFileSelected: (file: File) => void }
- Drag-and-drop area + click to browse (hidden input)
- Accept image/jpeg and image/png only
- Client-side validation: max 20MB, show inline error message if exceeded
- Show thumbnail preview + filename + file size after valid file selected
- Tailwind: dashed border, rounded, blue border + bg on drag-over state
- useState for: isDragging, preview (string|null), error (string|null)

Component 2 — ProgressTracker.tsx:
Props: { status: "idle"|"enhancing"|"extracting"|"validating"|"complete"|"failed" }
- Horizontal stepper: Enhancing → Extracting → Validating → Done
- Active step: blue with pulse animation
- Completed step: green with checkmark icon
- Pending step: grey
- Failed step: red with X icon on current active step
- Show nothing when status="idle"

Component 3 — ReceiptCard.tsx:
Props: { receipt: ReceiptResponse }
- Header: vendor name (large bold) + date + currency badge
- Line items table: Description (left) | Amount (right), 2 decimal places
- Subtotal / Tax / Total footer, Total row bold
- Validation badge: PASS=green bg / WARN=amber bg / FAIL=red bg with status text
- Confidence section: collapsible (toggle button), shows field name + progress bar (0–100%)
- Flags: bulleted list in amber/red box if flags array non-empty
Import ReceiptResponse from ../types/receipt.

Component 4 — ExportButton.tsx:
Props: { receiptId: string; disabled: boolean }
- Button "Export PDF"
- onClick: calls exportReceiptPdf(receiptId) from ../lib/api
- States: idle / loading (spinner) / success (green checkmark, reset after 2s) / error (red message)
- disabled prop disables button
useState for: loading, success, error.

Component 5 — ReceiptHistory.tsx:
Props: { items: ReceiptHistoryItem[] }
- List of past receipts, one row per item
- Each row: vendor (or "Unknown") | date | total (2dp) | status badge
- Empty state: centred text "No receipts yet. Upload your first receipt."
Import ReceiptHistoryItem from ../types/receipt.
```

### PROMPT F3 — Upload Hook + Home Page
**Open files:** `frontend/src/hooks/useReceiptUpload.ts`, `frontend/src/pages/HomePage.tsx`

```
You are a Developer Agent. Create the upload hook and home page for Receipt Digitizer.

File 1 — frontend/src/hooks/useReceiptUpload.ts:
Return type: {
  file: File | null,
  status: "idle"|"enhancing"|"extracting"|"validating"|"complete"|"failed",
  receipt: ReceiptResponse | null,
  error: string | null,
  handleFileSelected: (file: File) => Promise<void>,
  reset: () => void
}

handleFileSelected logic:
1. setFile(file), setStatus("enhancing"), setError(null)
2. Simulate pipeline stages: after 1.5s setStatus("extracting"), after 3s setStatus("validating")
3. Await uploadReceipt(file) — the real API call runs in parallel with simulation
4. On resolve: setStatus("complete"), setReceipt(data)
5. On reject: setStatus("failed"), setError(error.message)

reset: set all state back to initial values.

Use useState + useCallback. Import uploadReceipt from ../lib/api.
Import ReceiptResponse from ../types/receipt.

File 2 — frontend/src/pages/HomePage.tsx (default export):
Single page layout, max-w-2xl, mx-auto, px-4, py-8:

Section 1: App header
  <h1>Receipt Digitizer</h1>
  <p>Upload a receipt image to extract structured data</p>

Section 2: UploadZone
  onFileSelected={handleFileSelected}
  Only show when status is "idle" or "failed"

Section 3: ProgressTracker
  status={status}
  Show when status is not "idle"

Section 4: ReceiptCard + ExportButton
  Show when status="complete" and receipt is not null
  ExportButton receiptId={receipt.receiptId} disabled={false}

Section 5: Error message
  Show when status="failed"
  Red box with error text + Reset button

Section 6: Reset button
  Show when status="complete"
  Calls reset() from hook

Section 7: Receipt history
  useQuery({ queryKey:["history"], queryFn: getReceiptHistory })
  Pass items to ReceiptHistory component
  Show at bottom, always visible

Import all components from ../components/ by name.
Import getReceiptHistory from ../lib/api.
```

---