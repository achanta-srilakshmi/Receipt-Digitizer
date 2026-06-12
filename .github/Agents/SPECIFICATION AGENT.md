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