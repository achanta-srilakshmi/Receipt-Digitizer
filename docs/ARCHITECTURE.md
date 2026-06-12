# Receipt Digitizer — Tech Stack & Architecture

## Component Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    REACT FRONTEND                        │
│  UploadZone → ProgressTracker → ReceiptCard → ExportBtn  │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP (multipart/form-data, JSON)
┌──────────────────────▼──────────────────────────────────┐
│                   FASTAPI BACKEND                        │
│                                                          │
│  /api/receipts/upload  →  ReceiptService                 │
│  /api/receipts/{id}    →  ReceiptService                 │
│  /api/receipts/{id}/export → ExportService               │
│                                                          │
│  ┌──────────────────────────────────────────────────┐    │
│  │              PIPELINE (services/)                │    │
│  │                                                  │    │
│  │  1. EnhancementService  (OpenCV)                 │    │
│  │     grayscale→denoise→deskew→sharpen→contrast    │    │
│  │                                                  │    │
│  │  2. OCRService  (LangChain + LiteLLM)            │    │
│  │     base64 image → Gemini Vision prompt          │    │
│  │     → raw JSON string                            │    │
│  │                                                  │    │
│  │  3. ParserService  (LangChain output parser)     │    │
│  │     raw JSON → ReceiptSchema                     │    │
│  │     fallback: correction prompt retry            │    │
│  │                                                  │    │
│  │  4. ValidationService                            │    │
│  │     math check → confidence scores               │    │
│  │     → PASS / WARN / FAIL flags                   │    │
│  └──────────────────────────────────────────────────┘    │
│                                                          │
│  ExportService  (ReportLab → PDF)                        │
└──────────┬───────────────────────┬──────────────────────┘
           │                       │
┌──────────▼──────┐    ┌───────────▼─────────────────────┐
│   PostgreSQL    │    │     LiteLLM Proxy               │
│                 │    │     litellm.amzur.com            │
│  receipts       │    │                                  │
│  receipt_items  │    │  gemini/gemini-2.5-flash         │
│                 │    │  (Vision + JSON mode)            │
└─────────────────┘    └─────────────────────────────────┘
```

## API Contracts

### POST /api/receipts/upload
- **Request:** `multipart/form-data` — `file: UploadFile`
- **Response:**
```json
{
  "receipt_id": "uuid",
  "status": "processing | complete | failed",
  "extracted": {
    "vendor": "string",
    "date": "YYYY-MM-DD",
    "currency": "USD",
    "line_items": [{"description": "string", "amount": 0.00}],
    "subtotal": 0.00,
    "tax": 0.00,
    "total": 0.00
  },
  "validation": {
    "status": "PASS | WARN | FAIL",
    "flags": [],
    "confidence": {"vendor": 0.95, "total": 0.99}
  }
}
```

### GET /api/receipts/{receipt_id}
- Returns stored receipt record with extracted data

### GET /api/receipts/{receipt_id}/export
- Returns PDF file stream (`application/pdf`)

### GET /api/receipts/
- Returns list of past receipts for history view

## Database Schema

```sql
-- receipts table
CREATE TABLE receipts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    original_filename TEXT NOT NULL,
    image_path TEXT NOT NULL,
    enhanced_image_path TEXT,
    vendor TEXT,
    receipt_date DATE,
    currency VARCHAR(3),
    subtotal NUMERIC(10,2),
    tax NUMERIC(10,2),
    total NUMERIC(10,2),
    validation_status VARCHAR(10),  -- PASS, WARN, FAIL
    confidence_scores JSONB,
    raw_ocr_text TEXT,
    extracted_json JSONB,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- receipt_items table
CREATE TABLE receipt_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    receipt_id UUID REFERENCES receipts(id) ON DELETE CASCADE,
    description TEXT,
    quantity NUMERIC(10,3),
    unit_price NUMERIC(10,2),
    amount NUMERIC(10,2),
    line_order INTEGER
);
```

## Folder Structure

```
receipt-digitizer/
├── frontend/
│   └── src/
│       ├── components/
│       │   ├── UploadZone.tsx
│       │   ├── ProgressTracker.tsx
│       │   ├── ReceiptCard.tsx
│       │   ├── ReceiptHistory.tsx
│       │   └── ExportButton.tsx
│       ├── pages/
│       │   └── HomePage.tsx
│       ├── hooks/
│       │   └── useReceiptUpload.ts
│       ├── lib/
│       │   └── api.ts
│       └── types/
│           └── receipt.ts
│
├── backend/
│   └── app/
│       ├── api/
│       │   └── receipts.py          # Router only
│       ├── services/
│       │   ├── receipt_service.py   # Orchestrates pipeline
│       │   ├── enhancement_service.py  # OpenCV
│       │   ├── ocr_service.py       # LiteLLM + Gemini Vision
│       │   ├── parser_service.py    # JSON parsing + retry
│       │   ├── validation_service.py   # Math + confidence
│       │   └── export_service.py    # ReportLab PDF
│       ├── models/
│       │   └── receipt.py           # SQLAlchemy ORM
│       ├── schemas/
│       │   └── receipt.py           # Pydantic I/O
│       ├── ai/
│       │   ├── llm.py               # LiteLLM client singleton
│       │   └── prompts/
│       │       ├── ocr_extract.txt
│       │       └── ocr_correction.txt
│       ├── db/
│       └── core/
│           └── config.py
│
├── tests/
│   ├── test_enhancement_service.py
│   ├── test_ocr_service.py
│   ├── test_validation_service.py
│   └── test_receipts_router.py
│
├── copilot-instructions.md
├── requirements.txt
└── .env
```
