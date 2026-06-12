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