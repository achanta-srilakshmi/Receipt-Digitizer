# Feature Specification — Receipt Digitizer

## Acceptance Criteria
1. The system shall accept receipt image uploads in JPEG and PNG formats only, with a maximum file size of 20 MB; the backend shall perform server-side MIME type validation and reject unsupported or oversized files with a clear error response.
2. After a valid upload, the backend shall run an OpenCV enhancement pipeline in this order: grayscale conversion, denoise, deskew, sharpen, and CLAHE contrast enhancement.
3. The OCR stage shall call Gemini Vision through the LiteLLM proxy at litellm.amzur.com and require a strict JSON response payload (no prose, markdown, or extra keys outside the defined schema); every AI call must include config metadata with user_email for cost attribution.
4. If OCR JSON parsing fails due to malformed JSON, the system shall invoke a LangChain LCEL fallback parser and perform exactly one retry using a correction prompt; if parsing still fails, processing shall end with a failure status and error details.
5. The extraction output schema shall include: vendor, date, currency, line_items[] (with item-level details), subtotal, tax, and total; fields must represent data evidenced in the uploaded receipt image, and missing/uncertain values shall be returned as null with confidence and flags rather than inferred.
6. The validation engine shall verify monetary consistency for both checks (sum(line_items) vs subtotal, and subtotal+tax vs total) using thresholds: PASS when difference <= 0.01, WARN when 0.01 < difference <= 0.05, and FAIL when difference > 0.05.
7. Each extracted field (including core receipt fields and each line item field) shall include a confidence score normalized between 0.0 and 1.0.
8. The system shall assign a validation status of PASS, WARN, or FAIL and return a flags list describing each validation issue or warning detected, with business thresholds: PASS when math checks pass and all critical fields (vendor, date, total, currency) have confidence >= 0.85; WARN when math checks pass but any critical field confidence is between 0.70 and 0.84 or any non-critical extracted field confidence is below 0.70; FAIL when math checks fail, parsing fails after retry, or any critical field confidence is below 0.70.
9. On successful processing, receipt data shall be persisted in Supabase PostgreSQL using two related tables: receipts (header-level data) and receipt_items (line-level data linked to receipt).
10. The system shall generate a clean PDF export using ReportLab that includes receipt header data, a tabular line-items section, totals, and a visible validation badge reflecting PASS/WARN/FAIL.
11. The React UI shall provide this end-to-end workflow: upload zone, visible progress stages for each pipeline step, receipt result card with extracted data and validation summary, export action, and a history list of previously processed receipts.
12. Date parsing shall accept common local receipt formats and normalize stored values to ISO 8601 date representation using the configured local timezone and locale rules for ambiguity resolution.
13. Processing shall run asynchronously (job-based) with progress updates for pipeline stages and a completion state that supports later retrieval from history.
14. The canonical line_items[] schema shall use required keys item_name, quantity, unit_price, line_total, confidence, and evidence_text; optional keys unit, sku, category, discount, and tax_rate; decimal precision shall be 2 places for currency fields and up to 3 places for quantity, with default quantity = 1 when omitted in source evidence.

## Out of Scope
- Multi-page receipt ingestion and stitching.
- Non-image document types (for example PDF, HEIC, TIFF).
- Manual in-app editing and human approval workflows for extracted fields.
- User authentication, role-based access control, and multi-tenant account management.
- Mobile-native apps (iOS/Android) beyond responsive web support.
- Real-time collaboration and shared review queues.

## Open Questions
- Retention policy: retain original uploaded images for 30 days, purge derived intermediate artifacts within 7 days, and retain generated PDFs plus structured receipt records for 1 year for audit/accounting use.
- No open requirement to expose raw OCR JSON download in the UI; only formatted PDF export is required.

## Dependencies
- FastAPI for backend API endpoints and orchestration.
- React + TypeScript + Tailwind CSS for frontend UI.
- OpenCV (opencv-python-headless) for image preprocessing pipeline.
- LangChain LCEL for parser/fallback orchestration.
- LiteLLM proxy service at litellm.amzur.com for Gemini Vision model access.
- Supabase PostgreSQL for persistent storage.
- ReportLab for PDF generation.
- Pydantic for strict request/response and extracted payload validation.
