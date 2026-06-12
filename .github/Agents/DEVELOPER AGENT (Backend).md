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
