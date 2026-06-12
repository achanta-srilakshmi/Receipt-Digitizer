# Business Requirements Document
## Receipt Digitizer — AI Forge 2026 Capstone (Project 14)

**Author:** Srilakshmi Achanta, Evoke Systems  
**Programme:** Amzur AI Forge Phase 2 — 2026  
**Version:** 1.0  
**Date:** June 2026  
**Status:** Awaiting Mentor Approval

---

## 1. Executive Summary

Receipt Digitizer is a standalone AI-powered web application that converts physical or scanned receipt images into structured, validated JSON data and exportable clean PDF reports. The system uses OpenCV for image enhancement, Gemini Vision (via LiteLLM proxy) for OCR, and a LangChain-orchestrated parsing pipeline for data assembly and validation. An agentic workflow (Specification → Architect → Reviewer → Manual Approval → Developer → Reviewer → QA) governs the SDLC.

---

## 2. Business Problem

Manual receipt processing is error-prone, time-consuming, and costly. Finance and operations teams spend significant effort keying in vendor names, dates, line items, and totals from paper or image-based receipts. Errors in this process lead to incorrect expense reporting and audit failures.

**Goal:** Automate receipt data extraction with high accuracy, deliver structured output, and allow users to export clean PDF summaries — reducing manual effort by 80%+.

---

## 3. Stakeholders

| Role | Name | Responsibility |
|---|---|---|
| Developer | Srilakshmi Achanta | Design, build, test, deploy |
| Mentor | Amzur AI Forge Team | Review BRD, architecture, approve build |
| End User | Finance / Operations Staff | Upload receipts, review output, export PDF |

---

## 4. Scope

### 4.1 In Scope (Must Have)
- Receipt image upload (JPEG, PNG, PDF scan)
- Image enhancement pipeline (OpenCV: denoise, deskew, sharpen, contrast)
- OCR via Gemini Vision through LiteLLM proxy
- Structured JSON extraction: vendor, date, line items, subtotal, tax, total
- Math validation (line items sum = subtotal + tax = total)
- Confidence scoring per extracted field
- PostgreSQL persistence of extracted receipt records
- Clean PDF export of digitized receipt
- Agentic SDLC workflow with manual approval gate

### 4.2 Out of Scope
- Multi-receipt batch upload
- ERP/accounting system integration
- Mobile native app
- Multi-language receipt support
- Real-time collaboration

---

## 5. Functional Requirements

### FR-01: Image Upload
- User uploads a receipt image (JPEG/PNG) or PDF scan
- Max file size: 20MB (aligned with existing platform setting)
- MIME type validated server-side; extension not trusted

### FR-02: Image Enhancement
- OpenCV pipeline: grayscale → denoise → deskew → sharpen → contrast normalisation
- Enhanced image stored temporarily on disk; path referenced in DB record

### FR-03: OCR Extraction
- Enhanced image sent to `gemini/gemini-2.5-flash` via `litellm.amzur.com`
- Prompt instructs model to return **only valid JSON** — no preamble
- Fallback: LangChain output parser retries with correction prompt if JSON malformed

### FR-04: Data Assembly & Validation
- Extracted fields: `vendor`, `date`, `currency`, `line_items[]`, `subtotal`, `tax`, `total`
- Math validation: sum(line_items.amount) ≈ subtotal; subtotal + tax ≈ total (±0.01 tolerance)
- Confidence score (0.0–1.0) per field based on model response certainty
- Validation flags returned with result: `PASS`, `WARN`, `FAIL`

### FR-05: Result Display
- React UI shows structured receipt data in a clean card layout
- Processing progress shown: Enhancing → Extracting → Validating → Done
- Validation status and confidence scores visible per field

### FR-06: PDF Export
- User clicks Export → backend generates clean PDF summary
- PDF includes: vendor, date, line items table, totals, validation status
- PDF downloaded to user's browser

### FR-07: Persistence
- Each receipt record saved to PostgreSQL: image path, extracted JSON, validation status, timestamps
- User can view history of past processed receipts

---

## 6. Non-Functional Requirements

| NFR | Requirement |
|---|---|
| Performance | OCR + validation response within 15 seconds for standard receipt |
| Accuracy | ≥85% field-level extraction accuracy on SROIE dataset samples |
| Security | All AI calls via LiteLLM proxy only; no direct provider calls |
| Traceability | Every AI call tagged with `user_email` for cost attribution |
| Reliability | Graceful error handling on OCR failure; user sees clear error message |
| Testability | All service functions unit-tested; AI calls mocked in CI |

---

## 7. Test Data

- **Dataset:** SROIE (Scanned Receipts OCR and Information Extraction) — publicly available
- **CORD dataset** as secondary source for varied receipt formats
- Minimum 10 sample receipts used for manual acceptance testing

---

## 8. Agentic SDLC Workflow

```
[Specification Agent] → generates feature spec from BRD
        ↓
[Architect Agent] → produces component design + API contracts
        ↓
[Reviewer Agent] → validates spec vs architecture
        ↓
[Manual Approval Gate] ← MENTOR REVIEW POINT
        ↓
[Developer Agent] → Copilot-assisted code generation per prompt plan
        ↓
[Reviewer Agent] → code review: conventions, security, AI call compliance
        ↓
[QA Agent] → generates test cases, runs pytest + Vitest
```

Each agent role maps to a defined prompt in the Copilot Prompts document. Manual Approval Gate is the mentor sign-off step between architecture and build.

---

## 9. Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18+, TypeScript, Tailwind CSS |
| Backend | FastAPI, Python 3.11+ |
| Image Processing | OpenCV (`opencv-python-headless`) |
| AI / OCR | Gemini Vision via LiteLLM proxy (`litellm.amzur.com`) |
| AI Orchestration | LangChain LCEL |
| LLM Gateway | `litellm.amzur.com` — all model calls |
| Model | `gemini/gemini-2.5-flash` |
| Database | PostgreSQL — SQLAlchemy 2.0, Alembic |
| PDF Generation | `reportlab` |
| Testing | `pytest` + `pytest-asyncio`; Vitest + React Testing Library |

---

## 10. Delivery Milestones

| Milestone | Deliverable |
|---|---|
| M1 | BRD approved by mentor |
| M2 | Architecture diagram + API contracts approved |
| M3 | Backend: upload + enhancement + OCR pipeline working |
| M4 | Backend: validation + persistence complete |
| M5 | Frontend: upload UI + result display complete |
| M6 | PDF export working end-to-end |
| M7 | All tests passing; demo-ready |

---

## 11. Assumptions & Constraints

- LiteLLM proxy (`litellm.amzur.com`) requires Amzur VPN connection
- Gemini Vision supports base64-encoded image input via the proxy
- Receipt images are single-page; multi-page not in scope
- Developer working solo within an 8-hour capstone window per session

---

## 12. Approval

| Role | Name | Signature | Date |
|---|---|---|---|
| Developer | Srilakshmi Achanta | | June 2026 |
| Mentor | Amzur AI Forge | | |
