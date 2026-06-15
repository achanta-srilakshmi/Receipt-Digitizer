# **Receipt Digitizer — Demo**

## **What it does (User Perspective)**

Your app digitizes paper receipts into structured, searchable data in 3 clicks:

1. Upload — User drags/clicks to upload a receipt image (JPEG/PNG, max 20MB)  
2. Process — App enhances image, extracts data using AI, validates accuracy  
3. Export — User downloads receipt as PDF or views history

---

## **User Journey (Demo Flow)**

### **Step 1: Upload Screen**

* User sees "Drag and drop a receipt image here" or clicks to browse  
* Shows image preview \+ filename \+ file size after selection  
* Validates MIME type and file size client-side before sending

### **Step 2: Real-Time Progress Bar**

* Enhancing (1.5s) — Image preprocessing: grayscale, denoise, deskew, sharpen  
* Extracting (3s) — AI reads the image using Gemini Vision API  
* Validating — Math checks: line items sum ≠ subtotal, subtotal \+ tax ≠ total?  
* Done ✓ — All steps complete, receipt data ready

### **Step 3: Receipt Card Display**

Shows extracted structured data:

* Header: Vendor name, receipt date, currency badge  
* Line Items Table: Item description \+ amount (2 decimal places)  
* Totals Section: Subtotal, Tax, Total (bold)  
* Validation Badge:  
  * 🟢 PASS — Math checks OK, high confidence  
  * 🟡 WARN — Warnings exist (e.g., minor math discrepancy)  
  * 🔴 FAIL — Critical issues (e.g., vendor missing, total mismatch \> ±0.05)  
* Confidence Scores: Collapsible section showing AI confidence per field (vendor 95%, date 90%, etc.)  
* Flags Section: Yellow/red box listing validation warnings

### **Step 4: Export or History**

* Export PDF button — Downloads receipt as formatted PDF  
* History section — Lists all past receipts (vendor, date, total, status, timestamp)

## **Architecture (What Happens Behind the Scenes)**

USER BROWSER (Frontend)

   ↓

   ├─ React \+ TypeScript

   ├─ Upload Zone Component (drag-drop)

   ├─ Progress Tracker (timers \+ API state)

   └─ Receipt Card (displays result)

   

   ↓ HTTP (multipart/form-data)

   

FASTAPI BACKEND (Python)

   ↓

   ├─ 1\. Enhancement Service (OpenCV)

   │  └─ Grayscale → Denoise → Deskew → Sharpen → Contrast

   │

   ├─ 2\. OCR Service (LangChain \+ Gemini Vision)

   │  └─ Base64 image \+ prompt → JSON extraction

   │  └─ Fallback: correction prompt if JSON malformed

   │

   ├─ 3\. Parser Service (LangChain output parser)

   │  └─ Parse JSON string → ReceiptSchema

   │

   ├─ 4\. Validation Service

   │  └─ Math checks: sum items, verify totals

   │  └─ Confidence scoring

   │  └─ Flag generation (PASS/WARN/FAIL)

   │

   └─ 5\. Export Service (ReportLab)

      └─ Convert receipt data → PDF file stream

   

   ↓ SQL Insert

   

SUPABASE POSTGRESQL DATABASE

   ├─ receipts table

   │  ├─ id (UUID), original\_filename, image\_path

   │  ├─ vendor, receipt\_date, currency

   │  ├─ subtotal, tax, total

   │  ├─ validation\_status, confidence\_scores

   │  ├─ raw\_ocr\_text, extracted\_json

   │  └─ created\_at, updated\_at

   │

   └─ receipt\_items table

      ├─ id (UUID), receipt\_id (FK)

      ├─ description, quantity, unit\_price, amount, line\_order

      └─ Cascade delete with receipt

EXTERNAL AI (LiteLLM Proxy)

   └─ gemini-2.5-flash Vision model

   └─ Extracts text/structure from receipt image

   └─ Returns JSON with vendor, date, line items, totals

## **Data Flow Example**

* **Input:** Receipt image (JPG)  
  * *\[Physical receipt photo\]*  
* **Processing:**  
  * OpenCV Enhancement  
    * ↓ \[Clearer, easier-to-read image\]  
  * Gemini Vision API  
    * ↓ Raw OCR: "Starbucks ... June 11, 2026 ..."  
  * JSON Parser  
    * ↓ Structured JSON result  
  * Validation  
    * ↓ Math check: 5.50 \+ 0.44 \= 5.94 ✓ PASS  
  * Database Storage  
    * ↓ Display ReceiptCard on Frontend  
* **Output:**  
  * Extracted receipt data and validation badge  
  * Persistent database record and PDF export

---

## **Key Features for Demo**

| Feature | Benefit | Demo Point |
| ----- | ----- | ----- |
| Real-time progress | Users see what's happening | Show 3-step progress bar filling |
| AI-powered OCR | Accurate data extraction | Upload blurry receipt, see perfect extraction |
| Validation engine | Catches errors | Show FAIL badge if total doesn't match math |
| Confidence scores | Know when to trust AI | Show field-level confidence %s |
| History tracking | Find past receipts | Show multiple receipts in history list |
| PDF export | Audit trail | Click export, download formatted PDF |
| Image enhancement | Works on poor-quality photos | Show before/after grayscale image |

---

## **Technical Highlights (For Technical Stakeholders)**

* Async architecture — All I/O is non-blocking (FastAPI \+ SQLAlchemy async)  
* Cost attribution — Every AI call tagged with user\_email for chargeback tracking  
* Validation math — Line item sum ≠ subtotal → warning; total mismatch \> 5¢ → fail  
* Retry logic — If JSON parsing fails, auto-retry with correction prompt  
* Image optimization — 4-step OpenCV pipeline removes noise, aligns text, sharpens  
* Database-backed — All receipts persisted in Supabase PostgreSQL for audit trail  
* Scalable — Ready for multi-user, multi-receipt workflows

---

## **What Client Should See After Demo**

✅ Upload works  
✅ Progress shows in real time  
✅ AI extracts all fields correctly  
✅ Validation catches errors  
✅ PDF exports cleanly  
✅ History persists  
✅ No manual data entry needed

---

## **Troubleshooting During Demo**

## 

| Issue | Fix |
| ----- | ----- |
| Backend not running | uvicorn app.main:app \--reload in terminal |
| Health check fails | curl http://127.0.0.1:8000/health |
| Frontend API URL wrong | Restart Vite: npm run dev |
| Database connection fails | Check .env DATABASE\_URL, verify Supabase online |
| Image not processing | Check backend console for OCR errors; retry with clearer image |

