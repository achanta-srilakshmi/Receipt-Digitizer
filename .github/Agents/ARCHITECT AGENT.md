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