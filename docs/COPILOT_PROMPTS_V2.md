# Receipt Digitizer — Copilot Prompt Playbook v2
## Amzur AI Forge 2026 | Capstone Project 14
## Cost-Optimised: 13 prompts | Each agent saves output to docs/

---

## docs/ Folder Convention (create manually before starting)

```
receipt-digitizer/
├── docs/
│   ├── spec/
│   │   └── S1-feature-spec.md         ← Specification Agent output
│   ├── architecture/
│   │   ├── A1-database-design.md      ← Architect Agent output
│   │   └── A2-api-contracts.md        ← Architect Agent output
│   ├── review/
│   │   ├── R1-spec-review.md          ← Reviewer Agent (pre-build)
│   │   └── R2-code-review.md          ← Reviewer Agent (post-build)
│   └── qa/
│       └── Q1-test-plan.md            ← QA Agent output
├── copilot-instructions.md
├── frontend/
└── backend/
```

---

## Agentic SDLC Flow

```
[S1] Specification Agent  →  docs/spec/S1-feature-spec.md
        ↓
[A1] Architect Agent      →  docs/architecture/A1-database-design.md
        ↓
[A2] Architect Agent      →  docs/architecture/A2-api-contracts.md
        ↓
[R1] Reviewer Agent       →  docs/review/R1-spec-review.md
        ↓
[MANUAL APPROVAL GATE]    ←  Mentor reviews docs/ before build starts
        ↓
[D1] Developer Agent      →  backend/app/ai/llm.py + prompts/
[D2] Developer Agent      →  services: enhancement + OCR + parser
[D3] Developer Agent      →  services: validation + export
[D4] Developer Agent      →  models/ + schemas/ + api/receipts.py
[F1] Developer Agent      →  frontend types/ + lib/api.ts
[F2] Developer Agent      →  frontend components/ (all 5)
[F3] Developer Agent      →  frontend hooks/ + pages/HomePage.tsx
        ↓
[R2] Reviewer Agent       →  docs/review/R2-code-review.md
        ↓
[Q1] QA Agent             →  tests/ + docs/qa/Q1-test-plan.md
```

Total: 13 prompts (S1, A1, A2, R1, D1–D4, F1–F3, R2, Q1)

---

## PHASE 1 — SPECIFICATION AGENT

### PROMPT S1 — Feature Specification
**Before running:** Create empty `docs/spec/S1-feature-spec.md` and open it in VS Code.

```
You are a Specification Agent for the Receipt Digitizer capstone project.

Generate a feature specification and save it as docs/spec/S1-feature-spec.md.

Project: Receipt Digitizer — standalone FastAPI + React app
Stack: FastAPI, React/TypeScript/Tailwind, PostgreSQL (Supabase),
LangChain LCEL, LiteLLM proxy (litellm.amzur.com), OpenCV, ReportLab

Pipeline: Upload → OpenCV Enhancement → Gemini Vision OCR →
JSON Parsing → Math Validation → PostgreSQL → PDF Export

BRD requirements to convert into acceptance criteria:
1. Accept JPEG/PNG upload (max 20MB), MIME validated server-side
2. OpenCV pipeline: grayscale → denoise → deskew → sharpen → CLAHE contrast
3. Gemini Vision OCR via LiteLLM proxy — return strict JSON only
4. LangChain fallback parser if JSON malformed — retry once with correction prompt
5. Extract fields: vendor, date, currency, line_items[], subtotal, tax, total
6. Math validation: sum(line_items) ≈ subtotal and subtotal+tax ≈ total (±0.01 tolerance)
7. Confidence score 0.0–1.0 per extracted field
8. Validation status: PASS / WARN / FAIL with flags list
9. Persist to Supabase PostgreSQL: receipts + receipt_items tables
10. Export clean PDF via ReportLab with line items table and validation badge
11. React UI: upload zone → progress stages → receipt card → export → history list

Output format for docs/spec/S1-feature-spec.md:
# Feature Specification — Receipt Digitizer
## Acceptance Criteria (numbered list, one criterion per line)
## Out of Scope
## Open Questions
## Dependencies (libraries, external services)
```

**After Copilot generates:** Read the .md file. Fix any criteria that look wrong before proceeding.

---

## PHASE 2 — ARCHITECT AGENT

### PROMPT A1 — Database Design
**Before running:** Create empty `docs/architecture/A1-database-design.md` and open it.

```
You are an Architect Agent for the Receipt Digitizer.

Do two things:

Task 1 — Create docs/architecture/A1-database-design.md with this structure:
# Database Design — Receipt Digitizer
## ERD (text table diagram showing columns and relationships)
## Table: receipts (every column with type and constraint)
## Table: receipt_items (every column with type and constraint)
## Alembic migration note
## Supabase connection note

Task 2 — Create backend/app/models/receipt.py:
SQLAlchemy 2.0 ORM models for two tables.

receipts table columns:
id (UUID PK, gen_random_uuid()), original_filename (Text), image_path (Text),
enhanced_image_path (Text nullable), vendor (Text nullable), receipt_date (Date nullable),
currency (String 3 nullable), subtotal (Numeric 10,2 nullable), tax (Numeric 10,2 nullable),
total (Numeric 10,2 nullable), validation_status (String 10 nullable),
confidence_scores (JSONB nullable), raw_ocr_text (Text nullable),
extracted_json (JSONB nullable), created_at (DateTime timezone=True default now()),
updated_at (DateTime timezone=True default now())

receipt_items table columns:
id (UUID PK), receipt_id (UUID FK → receipts.id CASCADE DELETE),
description (Text), quantity (Numeric 10,3 nullable),
unit_price (Numeric 10,2 nullable), amount (Numeric 10,2), line_order (Integer)

Rules:
- mapped_column() style (SQLAlchemy 2.0) — no legacy Column()
- DateTime(timezone=True) on all timestamps — UTC always
- relationship() with back_populates on both models
- No methods or logic in models — ORM definitions only
- Import Base from app.db.base
```

### PROMPT A2 — API Contracts + Pydantic Schemas
**Before running:** Create empty `docs/architecture/A2-api-contracts.md` and open it.

```
You are an Architect Agent for the Receipt Digitizer.

Do two things:

Task 1 — Create docs/architecture/A2-api-contracts.md with this structure:
# API Contracts — Receipt Digitizer
## Endpoints (for each: method, path, request body, response shape, error codes)
## Pydantic Schemas (field list per schema with types)
## Error response format

Endpoints to document:
- POST /api/receipts/upload → ReceiptResponse
- GET /api/receipts/ → list[ReceiptHistoryItem]
- GET /api/receipts/{receipt_id} → ReceiptResponse
- GET /api/receipts/{receipt_id}/export → PDF file download

Task 2 — Create backend/app/schemas/receipt.py:
Pydantic v2 schemas (model_config style, not class Config):

1. LineItem: description (str), quantity (float|None), unit_price (float|None), amount (float)
2. ExtractedReceipt: vendor (str), date (str), currency (str), line_items (list[LineItem]),
   subtotal (float), tax (float), total (float)
3. ValidationResult: status (Literal["PASS","WARN","FAIL"]), flags (list[str]),
   confidence (dict[str, float])
4. ReceiptResponse: receipt_id (UUID), status (str), extracted (ExtractedReceipt),
   validation (ValidationResult)
5. ReceiptHistoryItem: receipt_id (UUID), vendor (str|None), receipt_date (str|None),
   total (float|None), validation_status (str|None), created_at (str)

Rules:
- All fields explicitly typed — no Any
- Schemas completely separate from ORM models — no cross imports
- model_config = ConfigDict(from_attributes=True) on schemas that map from ORM
```

---

## PHASE 3 — REVIEWER AGENT (Pre-build)

### PROMPT R1 — Spec and Architecture Review
**Before running:** Create empty `docs/review/R1-spec-review.md` and open it.

```
You are a Reviewer Agent for the Receipt Digitizer project.

Read these three files:
- docs/spec/S1-feature-spec.md
- docs/architecture/A1-database-design.md
- docs/architecture/A2-api-contracts.md

Check every item in this checklist and save findings to docs/review/R1-spec-review.md:

1. All AI calls must route through litellm.amzur.com — no direct provider calls
2. Every AI call must include user_email in config metadata for cost attribution
3. Files stored on disk — paths in DB — no image blobs in database
4. UUID primary keys on all tables
5. DateTime(timezone=True) on all timestamps
6. Pydantic schemas must be separate files from ORM models
7. Math validation tolerance is exactly ±0.01 (WARN) and ±0.05 (FAIL)
8. Validation status values are exactly: PASS, WARN, FAIL
9. OpenCV uses opencv-python-headless (not opencv-python)
10. PDF generation uses reportlab (not fpdf or fpdf2)
11. LangChain LCEL only — no LLMChain, SequentialChain, ConversationalRetrievalChain
12. API routes have explicit response_model declarations

Output format for docs/review/R1-spec-review.md:
# Pre-Build Review Report
## ✅ Passed checks (each item)
## ⚠️ Issues found (file reference + issue + fix instruction)
## 🔴 Blockers (must fix before build)
## Recommendation: APPROVED TO BUILD / NEEDS REVISION
```

**STOP HERE. Share the docs/ folder with your mentor for Manual Approval Gate.
Do not run D1 until mentor approves.**

---

## PHASE 4 — DEVELOPER AGENT (Backend)

### PROMPT D1 — AI Layer + OCR Prompt Templates
**Open:** `backend/app/ai/llm.py`

```
You are a Developer Agent building the AI layer for Receipt Digitizer.

Task 1 — Extend backend/app/ai/llm.py (do not remove existing code):
Add a ChatOpenAI instance named vision_llm:
  from langchain_openai import ChatOpenAI
  from app.core.config import settings

  vision_llm = ChatOpenAI(
      model=settings.LLM_MODEL,
      base_url=settings.LITELLM_PROXY_URL,
      api_key=settings.LITELLM_API_KEY,
      timeout=30,
      max_retries=2,
  )

Task 2 — Create backend/app/ai/prompts/ocr_extract.txt (plain text file):
System prompt that instructs Gemini Vision to:
- Analyse the receipt image provided
- Return ONLY valid JSON with no preamble, no markdown fences, no backticks
- Exact JSON structure required:
  {
    "vendor": "",
    "date": "YYYY-MM-DD",
    "currency": "",
    "line_items": [{"description": "", "quantity": null, "unit_price": null, "amount": 0.0}],
    "subtotal": 0.0,
    "tax": 0.0,
    "total": 0.0,
    "confidence": {"vendor": 0.9, "date": 0.8, "total": 0.95}
  }
- Use null for unreadable numbers, empty string for unreadable text fields
- confidence scores must be 0.0 to 1.0 floats

Task 3 — Create backend/app/ai/prompts/ocr_correction.txt (plain text file):
Correction prompt that:
- Receives malformed JSON text
- Instructs model to fix it and return only valid JSON
- Same structure as above — no explanation, JSON output only

Rules:
- No direct OpenAI or Google imports anywhere
- Prompt files are plain text only — no Python code inside them
```

### PROMPT D2 — Enhancement + OCR + Parser Services
**Open folder:** `backend/app/services/`

```
You are a Developer Agent. Create three service files for Receipt Digitizer.

File 1 — backend/app/services/enhancement_service.py:
async def enhance_image(image_path: str) -> str

OpenCV pipeline steps in this exact order:
1. img = cv2.imread(image_path)
2. gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
3. denoised = cv2.fastNlMeansDenoising(gray, h=10)
4. Deskew: detect angle with HoughLines on Canny edges, rotate using warpAffine
5. kernel = np.array([[0,-1,0],[-1,5,-1],[0,-1,0]]); sharpened = cv2.filter2D(denoised, -1, kernel)
6. clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8)); final = clahe.apply(sharpened)
7. Save to UPLOAD_DIR with _enhanced.jpg suffix; return path

Import: import cv2, import numpy as np
Use opencv-python-headless. No FastAPI imports. Raise ValueError on any failure.
settings imported from app.core.config.

File 2 — backend/app/services/ocr_service.py:
async def extract_receipt_data(enhanced_image_path: str, user_email: str) -> dict

Steps:
1. Read image bytes, encode as base64 string
2. Load prompt text from backend/app/ai/prompts/ocr_extract.txt
3. Build LangChain HumanMessage with image (base64) and prompt text
4. Invoke vision_llm from app.ai.llm with:
   config={"metadata": {"user_email": user_email}}
5. Try JSON parse on response content
6. On failure: load ocr_correction.txt, retry once with malformed text
7. On second failure: raise ValueError("OCR extraction failed after retry")
Return parsed dict.
LCEL pattern where applicable. Import vision_llm from app.ai.llm only.

File 3 — backend/app/services/parser_service.py:
def parse_ocr_output(raw_text: str) -> dict

- Strip markdown fences (```json ... ```) if present
- json.loads() safely
- Validate required keys exist: vendor, date, line_items, total
- Return clean dict or raise ValueError("Missing required field: {field}")
Pure Python sync. No FastAPI, no AI calls.
```

### PROMPT D3 — Validation + Export Services
**Open folder:** `backend/app/services/`

```
You are a Developer Agent. Create two service files for Receipt Digitizer.

File 1 — backend/app/services/validation_service.py:
def validate_receipt(extracted: dict) -> dict
Returns: {"status": "PASS"|"WARN"|"FAIL", "flags": list[str], "confidence": dict[str, float]}

Rules:
1. items_sum = sum(item["amount"] for item in extracted.get("line_items", []))
   diff1 = abs(items_sum - extracted.get("subtotal", 0))
   If diff1 > 0.05 → FAIL, add flag "Line items do not match subtotal"
   If 0.01 < diff1 <= 0.05 → WARN, add flag "Minor line item discrepancy"

2. diff2 = abs(extracted.get("subtotal", 0) + extracted.get("tax", 0) - extracted.get("total", 0))
   Same threshold logic as above with flag "Total does not match subtotal + tax"

3. For vendor, date, total: if empty string or None → WARN, add flag "Missing field: {field}"

4. PASS only when zero flags. WARN if any warn flags and no fail flags. FAIL if any fail flag.

5. Return confidence from extracted.get("confidence", {}) as-is.

Pure Python sync. No FastAPI imports. No external libraries.

File 2 — backend/app/services/export_service.py:
def generate_pdf(receipt_data: dict) -> bytes
Use reportlab only (not fpdf).

PDF layout using reportlab platypus or canvas:
1. Title "RECEIPT" centered, large font
2. Vendor name + Date on same line
3. Horizontal line
4. Line items table: Description column (left) | Amount column (right-aligned)
   Format amounts to 2 decimal places. Show "-" for None values.
5. Horizontal line
6. Subtotal / Tax / Total rows, right-aligned, Total in bold
7. Validation badge text: PASS in green / WARN in orange / FAIL in red
8. Footer: "Generated by Receipt Digitizer — Amzur AI Forge 2026"

Return BytesIO.getvalue() bytes. Do not write to disk.
Handle None gracefully — show "-" for any missing field.
No FastAPI imports.
```

### PROMPT D4 — Receipt Service + API Router
**Open files:** `backend/app/services/receipt_service.py`, `backend/app/api/receipts.py`

```
You are a Developer Agent. Create the pipeline orchestrator and router for Receipt Digitizer.

File 1 — backend/app/services/receipt_service.py:

async def process_receipt(file: UploadFile, db: AsyncSession, user_email: str) -> dict:
a. Check MIME type in ["image/jpeg","image/png"] — HTTPException 422 if not
b. Check content size ≤ settings.MAX_UPLOAD_MB * 1024 * 1024 — HTTPException 422 if exceeded
c. Save file bytes to UPLOAD_DIR/{uuid}_{filename} — store path only, never bytes in DB
d. Insert Receipt row with status="processing" using SQLAlchemy 2.0 async
e. Call enhancement_service.enhance_image(image_path)
f. Call ocr_service.extract_receipt_data(enhanced_path, user_email)
g. Call parser_service.parse_ocr_output(raw_text) if needed
h. Call validation_service.validate_receipt(extracted)
i. Insert ReceiptItem rows for each line item
j. Update Receipt row: all extracted fields + validation_status + confidence_scores + status="complete"
k. Return dict matching ReceiptResponse schema

On any exception in steps e–j: update Receipt status="failed", raise HTTPException 500.

async def get_receipt(receipt_id: UUID, db: AsyncSession) -> dict:
Fetch Receipt + ReceiptItems (selectinload). Return ReceiptResponse dict. HTTPException 404 if not found.

async def get_history(db: AsyncSession) -> list[dict]:
Fetch all receipts ordered by created_at desc. Return list of ReceiptHistoryItem dicts.

File 2 — backend/app/api/receipts.py:
router = APIRouter(prefix="/api/receipts", tags=["receipts"])

Four routes, all async def, all use Depends() for db session, all have response_model:
- POST /upload → response_model=ReceiptResponse → calls receipt_service.process_receipt()
- GET / → response_model=list[ReceiptHistoryItem] → calls receipt_service.get_history()
- GET /{receipt_id} → response_model=ReceiptResponse → calls receipt_service.get_receipt()
- GET /{receipt_id}/export → returns StreamingResponse(generate_pdf(), media_type="application/pdf")
  with header Content-Disposition: attachment; filename="receipt_{receipt_id}.pdf"

Rules:
- Zero business logic in router — only parse, call service, return
- Structured HTTPException: raise HTTPException(status_code=X, detail={"error":"code","message":"..."})
- Import services by module, not internal functions
```

---

## PHASE 5 — DEVELOPER AGENT (Frontend)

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

## PHASE 6 — REVIEWER AGENT (Post-build)

### PROMPT R2 — Code Review
**Before running:** Create empty `docs/review/R2-code-review.md` and open it.

```
You are a Reviewer Agent for the Receipt Digitizer project.

Review all files in backend/app/ and frontend/src/ against copilot-instructions.md.
Save all findings to docs/review/R2-code-review.md.

Checklist — flag every violation with file path and line reference:

Backend:
□ backend/app/api/receipts.py has zero business logic — only parse, call service, return
□ All AI calls use settings.LITELLM_PROXY_URL and settings.LITELLM_API_KEY
□ All AI calls include user_email in config={"metadata": {"user_email": ...}}
□ No direct OpenAI or Google imports anywhere outside backend/app/ai/llm.py
□ Image file bytes NOT stored in DB — only file path string stored
□ UUID primary keys on all SQLAlchemy models
□ Pydantic schemas in schemas/ — no ORM model imports in schema files
□ Math validation tolerance is ±0.01 for WARN and ±0.05 for FAIL
□ Prompt text in .txt files — no inline prompt strings in Python files
□ opencv-python-headless used (check requirements.txt)
□ reportlab used for PDF (not fpdf)

Frontend:
□ No any TypeScript types anywhere
□ All fetch/API calls in frontend/src/lib/api.ts only — none in components
□ All types imported from ../types/receipt — not redefined inline
□ No direct fetch() calls in components or pages

Output format for docs/review/R2-code-review.md:
# Post-Build Code Review
## ✅ Passed (list each check)
## ⚠️ Issues (file path + issue + fix)
## 🔴 Blockers (must fix before demo)
## Overall: APPROVED / NEEDS REVISION
```

---

## PHASE 7 — QA AGENT

### PROMPT Q1 — Tests + Test Plan
**Before running:** Create empty `docs/qa/Q1-test-plan.md` and open it.

```
You are a QA Agent for the Receipt Digitizer project.

Do two things:

Task 1 — Create these test files:

tests/test_validation_service.py:
6 pytest test cases for validate_receipt() — pure unit tests, no DB, no LiteLLM:
1. test_pass_when_math_correct: all items sum correctly, all fields present → PASS
2. test_warn_when_item_sum_off_small: difference of 0.03 → WARN, flag present
3. test_fail_when_total_zero: total=0.0 → FAIL
4. test_fail_when_math_exceeds_tolerance: difference of 0.10 → FAIL
5. test_warn_when_vendor_missing: vendor="" → WARN, flag mentions "vendor"
6. test_flags_populated_on_warn: status=WARN → flags list is non-empty
Import: from app.services.validation_service import validate_receipt

tests/test_ocr_service.py:
3 pytest-asyncio test cases, mock vision_llm with AsyncMock, no real API calls:
1. test_successful_extraction: mock returns valid JSON string → returns parsed dict
2. test_retry_on_malformed_json: first call returns "{bad json}", second call returns valid JSON → succeeds
3. test_raises_on_double_failure: both calls return malformed JSON → raises ValueError
Patch target: app.services.ocr_service.vision_llm

tests/test_receipts_router.py:
5 integration tests using httpx.AsyncClient + ASGITransport, mock all services:
1. test_upload_valid_image: POST with JPEG → 200, response has receipt_id key
2. test_upload_invalid_mime: POST with text/plain file → 422
3. test_upload_exceeds_size: POST with file > MAX_UPLOAD_MB → 422
4. test_get_receipt_not_found: GET /api/receipts/{random-uuid} → 404
5. test_export_returns_pdf: GET /{valid_id}/export → content-type application/pdf
Mock receipt_service.process_receipt and export_service.generate_pdf — no real pipeline.

Task 2 — Save docs/qa/Q1-test-plan.md with this structure:
# QA Test Plan — Receipt Digitizer
## Test files and what each covers
## How to run: pytest commands with flags
## Mocking strategy (what is mocked and why)
## Test data: SROIE dataset sample images to use for manual testing
## Acceptance criteria from S1-feature-spec.md mapped to test case names
```

---

## Final docs/ structure after all agents complete

```
docs/
├── spec/
│   └── S1-feature-spec.md          ← share with mentor
├── architecture/
│   ├── A1-database-design.md       ← share with mentor
│   └── A2-api-contracts.md         ← share with mentor
├── review/
│   ├── R1-spec-review.md           ← Manual Approval Gate checkpoint
│   └── R2-code-review.md           ← post-build quality gate
└── qa/
    └── Q1-test-plan.md             ← demo readiness check
```

---

## Quick Reviewer Checklist (paste after every Developer Agent prompt)

After each D1–D4 and F1–F3 prompt, quickly verify:

- [ ] No logic in router
- [ ] All AI calls via litellm.amzur.com — settings.LITELLM_PROXY_URL
- [ ] user_email in every AI call metadata
- [ ] File path in DB — never file bytes
- [ ] opencv-python-headless in requirements.txt
- [ ] No `any` in TypeScript
- [ ] All fetch in api.ts only
- [ ] Prompt text in .txt files — not inline Python strings
