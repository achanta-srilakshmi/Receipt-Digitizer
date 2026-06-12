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
