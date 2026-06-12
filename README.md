Receipt Digitizer
AI-powered receipt extraction, validation, history tracking, and PDF export.

Overview
Receipt Digitizer is a full-stack app that converts receipt images into structured data through an OCR + validation pipeline.

Flow:
Upload image -> enhancement -> OCR extraction -> JSON parsing -> validation -> database storage -> PDF export

Tech Stack
Frontend: React, TypeScript, Vite, Tailwind CSS, React Query
Backend: FastAPI, SQLAlchemy async, asyncpg
AI/OCR orchestration: LangChain + LiteLLM proxy
Image/PDF: OpenCV, Pillow, ReportLab
Database: PostgreSQL
Project Structure
Backend API and services: backend
Frontend app: frontend
Tests: tests
Architecture/spec docs: docs
Prerequisites
Python 3.11+
Node.js 18+
PostgreSQL (local or hosted)
LiteLLM API key
Backend Setup
Open terminal in backend folder

Create virtual environment

Windows PowerShell:
python -m venv .venv
.venv\Scripts\Activate.ps1

Install dependencies
pip install -r requirements.txt

Create env file at .env with values like:

LITELLM_API_KEY=your_litellm_api_key
OPENAI_API_KEY=your_litellm_api_key
LITELLM_PROXY_URL=https://litellm.amzur.com
LLM_MODEL=gemini/gemini-2.5-flash
DATABASE_URL=postgresql+asyncpg://username:password@host:5432/database
ENVIRONMENT=development

Important:

DATABASE_URL must use postgresql+asyncpg
OPENAI_API_KEY is required by langchain_openai validation (can be same as LiteLLM key)
Run backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

Health check
GET http://127.0.0.1:8000/health

Frontend Setup
Open terminal in frontend folder

Install dependencies
npm install

Create env file at .env with:
VITE_API_URL=http://127.0.0.1:8000

Run frontend
npm run dev

API Endpoints
Base: http://127.0.0.1:8000

POST /api/receipts/upload
form-data: file, user_email (optional)
GET /api/receipts/
returns receipt history
GET /api/receipts/{receipt_id}
returns full receipt details
GET /api/receipts/{receipt_id}/export
downloads receipt PDF
Testing
From backend folder:
pytest

Common Troubleshooting
ModuleNotFoundError: No module named app
Start backend from backend
Use: uvicorn app.main:app --reload
Missing credentials from OpenAI client
Ensure .env exists
Ensure both LITELLM_API_KEY and OPENAI_API_KEY are set
Restart backend after changes
database "receipts" does not exist
Verify DATABASE_URL in .env
Ensure URL is postgresql+asyncpg format
Confirm app is loading the correct env file
Restart backend process
Receipt history not refreshing after upload
Upload success should trigger history refetch in frontend hook/page integration
Security Notes
Never commit real API keys or DB passwords
Rotate any credentials that were accidentally exposed
Keep .env files out of version control
License
Internal/capstone project. Add your preferred license terms if publishing.