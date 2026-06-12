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