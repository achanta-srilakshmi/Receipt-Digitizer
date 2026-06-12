from __future__ import annotations

from collections.abc import AsyncGenerator
from io import BytesIO
from typing import cast
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.schemas.receipt import ReceiptHistoryItem, ReceiptResponse
from app.services import export_service, receipt_service

router = APIRouter(prefix="/api/receipts", tags=["receipts"])


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session

def _http_error(status_code: int, code: str, message: str) -> HTTPException:
	return HTTPException(status_code=status_code, detail={"error": code, "message": message})


@router.post("/upload", response_model=ReceiptResponse)
async def upload_receipt(
    file: UploadFile = File(...),
    user_email: str = Form("local-user@example.com"),
    db: AsyncSession = Depends(get_db),
) -> dict[str, object]:
	try:
		return await receipt_service.process_receipt(file=file, db=db, user_email=user_email)
	except HTTPException:
		raise
	except Exception as exc:  # noqa: BLE001
		raise _http_error(500, "upload_failed", f"Receipt upload failed: {exc}") from exc


@router.get("/", response_model=list[ReceiptHistoryItem])
async def list_receipts(db: AsyncSession = Depends(get_db)) -> list[dict[str, object]]:
	try:
		return await receipt_service.get_history(db=db)
	except HTTPException:
		raise
	except Exception as exc:  # noqa: BLE001
		raise _http_error(500, "history_fetch_failed", f"Failed to fetch receipt history: {exc}") from exc


@router.get("/{receipt_id}", response_model=ReceiptResponse)
async def get_receipt(receipt_id: UUID, db: AsyncSession = Depends(get_db)) -> dict[str, object]:
	try:
		return await receipt_service.get_receipt(receipt_id=receipt_id, db=db)
	except HTTPException:
		raise
	except Exception as exc:  # noqa: BLE001
		raise _http_error(500, "receipt_fetch_failed", f"Failed to fetch receipt: {exc}") from exc


@router.get("/{receipt_id}/export")
async def export_receipt(receipt_id: UUID, db: AsyncSession = Depends(get_db)) -> StreamingResponse:
	try:
		receipt_data = await receipt_service.get_receipt(receipt_id=receipt_id, db=db)
		extracted = cast(dict[str, object], receipt_data.get("extracted", {}))
		validation = cast(dict[str, object], receipt_data.get("validation", {}))
		pdf_payload: dict[str, object] = {
			**extracted,
			"validation": validation,
		}
		pdf_bytes = export_service.generate_pdf(pdf_payload)
		return StreamingResponse(
			BytesIO(pdf_bytes),
			media_type="application/pdf",
			headers={"Content-Disposition": f'attachment; filename="receipt_{receipt_id}.pdf"'},
		)
	except HTTPException:
		raise
	except Exception as exc:  # noqa: BLE001
		raise _http_error(500, "pdf_export_failed", f"Failed to export receipt PDF: {exc}") from exc
