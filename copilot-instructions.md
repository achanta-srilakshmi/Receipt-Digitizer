# Copilot Instructions — Receipt Digitizer
## Amzur AI Forge 2026 | Capstone Project 14

---

## Project Overview

Receipt Digitizer is a standalone FastAPI + React application that converts receipt images into structured, validated JSON data and exportable PDF reports.

Pipeline: **Upload → OpenCV Enhancement → Gemini Vision OCR → JSON Parsing → Math Validation → PostgreSQL → PDF Export**

All AI calls route exclusively through the Amzur LiteLLM proxy at `litellm.amzur.com`. Direct calls to Google, OpenAI, or Anthropic are not permitted.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18+, TypeScript, Tailwind CSS |
| Backend | FastAPI, Python 3.11+ |
| Image Processing | `opencv-python-headless` |
| AI / OCR | `gemini/gemini-2.5-flash` via LiteLLM proxy |
| AI Orchestration | LangChain LCEL |
| LLM Gateway | `litellm.amzur.com` |
| Database | PostgreSQL — SQLAlchemy 2.0, Alembic |
| PDF Generation | `reportlab` |
| Testing | `pytest` + `pytest-asyncio`; Vitest + React Testing Library |

---

## Repository Structure

```
receipt-digitizer/
├── frontend/src/
│   ├── components/        # UploadZone, ProgressTracker, ReceiptCard, ExportButton
│   ├── pages/             # HomePage
│   ├── hooks/             # useReceiptUpload
│   ├── lib/               # api.ts — all fetch calls here
│   └── types/             # receipt.ts — TypeScript interfaces
│
├── backend/app/
│   ├── api/               # Routers — HTTP only, no business logic
│   ├── services/          # All business logic
│   │   ├── receipt_service.py      # Pipeline orchestrator
│   │   ├── enhancement_service.py  # OpenCV pipeline
│   │   ├── ocr_service.py          # Gemini Vision via LiteLLM
│   │   ├── parser_service.py       # JSON parsing + retry
│   │   ├── validation_service.py   # Math validation + confidence
│   │   └── export_service.py       # ReportLab PDF
│   ├── models/            # SQLAlchemy ORM only
│   ├── schemas/           # Pydantic I/O models
│   ├── ai/
│   │   ├── llm.py         # LiteLLM client singleton — import from here only
│   │   └── prompts/       # ocr_extract.txt, ocr_correction.txt
│   ├── db/
│   └── core/config.py
│
├── tests/
└── copilot-instructions.md
```

---

## Backend Conventions

### Layered Architecture — No Exceptions
- **Routers** (`/api/`): parse request → call service → return response. Zero logic.
- **Services** (`/services/`): all business logic. Framework-agnostic.
- **Models** (`/models/`): SQLAlchemy ORM definitions only. No methods.
- **Schemas** (`/schemas/`): Pydantic I/O models. Always separate from ORM models.

### FastAPI
- `async def` for all route handlers
- `Depends()` for DB sessions and shared services
- All routes declare explicit `response_model`
- Structured errors:
```python
raise HTTPException(status_code=422, detail={"error": "validation_failed", "message": "..."})
```

### SQLAlchemy 2.0
- `select()` style only — no legacy 1.x patterns
- UUID primary keys on all tables
- `DateTime(timezone=True)` — store UTC always
- Schema changes via Alembic only

---

## AI Layer

### LiteLLM — Single Gateway (`/ai/llm.py`)

```python
from langchain_openai import ChatOpenAI
from app.core.config import settings

llm = ChatOpenAI(
    model=settings.LLM_MODEL,          # gemini/gemini-2.5-flash
    base_url=settings.LITELLM_PROXY_URL,
    api_key=settings.LITELLM_API_KEY,
    timeout=30,
    max_retries=2,
)
```

**Every AI call must include user email for cost attribution:**
```python
chain.invoke(
    {"image_b64": image_b64},
    config={"metadata": {"user_email": "receipt-digitizer-system"}}
)
```

### OCR Prompt Pattern
- Primary: Gemini Vision with strict JSON-only output instruction
- Fallback: LangChain output parser correction prompt on malformed JSON
- Prompts stored in `/ai/prompts/` — never inline strings

### LangChain
- LCEL syntax only: `prompt | llm | parser`
- Never generate: `LLMChain`, `SequentialChain`, `ConversationalRetrievalChain`
- All AI logic in `/ai/` and `/services/` — never in route handlers

---

## Frontend Conventions

### Components
- Functional components + hooks only
- Named exports; default exports for pages only
- Single responsibility — split at ~150 lines

### State & API
- All API calls through `/src/lib/api.ts` only
- All types in `/src/types/receipt.ts`
- TypeScript strict mode — `any` is a type error
- TanStack Query for server state

### UI
- Tailwind utility classes inline — no custom CSS files
- Show processing stages: `Enhancing → Extracting → Validating → Done`
- Confidence scores and validation flags displayed per field

---

## Environment Variables

```
# App
APP_NAME=receipt-digitizer
ENVIRONMENT=development

# Database
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/receipts_db

# LiteLLM Proxy
LITELLM_PROXY_URL=https://litellm.amzur.com
LITELLM_API_KEY=sk-
LLM_MODEL=gemini/gemini-2.5-flash

# File Storage
MAX_UPLOAD_MB=20
UPLOAD_DIR=./uploads
```

---

## Testing

- Backend: `pytest` + `pytest-asyncio`; mock all LiteLLM calls in CI
- Frontend: Vitest + React Testing Library
- Naming: `test_<service>.py` / `<Component>.test.tsx`
- Every service function has a unit test
- Use SROIE dataset sample images for integration tests

---

## Agentic SDLC Roles

When generating code, assume these agent roles apply in order:

1. **Specification Agent** — generates feature spec from BRD section
2. **Architect Agent** — produces service design and API contract
3. **Reviewer Agent** — validates spec vs architecture
4. **[Manual Approval Gate]** — mentor review; do not proceed past this in prompts
5. **Developer Agent** — generates implementation per prompt plan
6. **Reviewer Agent** — reviews code for convention compliance
7. **QA Agent** — generates test cases for the feature

---

## Copilot Directives — Apply on Every Generation

- Router → service → schema → model. Logic in router = move to service.
- LCEL only. Never generate `LLMChain` or `SequentialChain`.
- Every AI call includes `config={"metadata": {"user_email": ...}}`.
- All AI calls use `settings.LITELLM_PROXY_URL` and `settings.LITELLM_API_KEY`. No direct provider calls.
- OpenCV processing in `enhancement_service.py` only — never in routers.
- UUID primary keys on all tables.
- Files to disk. Paths to DB. Never store image blobs in database.
- Math validation tolerance: ±0.01 (floating point rounding on receipts).
- Confidence scores: 0.0–1.0 float per field, returned in every OCR response.
- Validation status: `PASS` (all pass), `WARN` (minor mismatch), `FAIL` (math error or missing critical field).

---

## Known Issues

**KI-01 — LiteLLM proxy requires VPN**
`litellm.amzur.com` is internal. `httpx.ConnectError` = not on Amzur VPN. Connect first.

**KI-02 — opencv-python vs opencv-python-headless**
Server environments have no display. Always use `opencv-python-headless` in `requirements.txt`.

**KI-03 — Gemini Vision base64 format**
Image must be sent as base64 string. Prefix `data:image/jpeg;base64,` is NOT required — send raw base64 data only via the LiteLLM proxy message content format.

**KI-04 — ReportLab vs fpdf**
Use `reportlab` only. `fpdf2` has Unicode issues with special characters in vendor names.

**KI-05 — Alembic async config**
`DATABASE_URL` uses `asyncpg` driver for FastAPI. Alembic needs a sync URL (`psycopg2`). Use `_build_sync_db_url()` helper in `db/` to convert.
