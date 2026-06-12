from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.models.receipt import Receipt, ReceiptItem
from app.services import enhancement_service, ocr_service, parser_service, validation_service


def _http_error(status_code: int, code: str, message: str) -> HTTPException:
    return HTTPException(status_code=status_code, detail={"error": code, "message": message})


def _to_float(value: object, default: float = 0.0) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _parse_receipt_date(value: object) -> date | None:
    if value is None:
        return None
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        raw = value.strip()
        if not raw:
            return None
        try:
            return date.fromisoformat(raw)
        except ValueError:
            return None
    return None


def _set_status_if_present(receipt: Receipt, value: str) -> None:
    if hasattr(type(receipt), "status"):
        setattr(receipt, "status", value)


def _derive_status(receipt: Receipt) -> str:
    current = getattr(receipt, "status", None)
    if isinstance(current, str) and current:
        return current
    if receipt.extracted_json:
        return "complete"
    if receipt.validation_status == "FAIL":
        return "failed"
    return "processing"


def _receipt_to_response(receipt: Receipt) -> dict[str, object]:
    extracted_json = receipt.extracted_json if isinstance(receipt.extracted_json, dict) else {}
    extracted = {
        "vendor": extracted_json.get("vendor") or (receipt.vendor or ""),
        "date": extracted_json.get("date")
        or (receipt.receipt_date.isoformat() if receipt.receipt_date else ""),
        "currency": extracted_json.get("currency") or (receipt.currency or ""),
        "line_items": extracted_json.get("line_items")
        or [
            {
                "description": item.description,
                "quantity": _to_float(item.quantity, 0.0) if item.quantity is not None else None,
                "unit_price": _to_float(item.unit_price, 0.0)
                if item.unit_price is not None
                else None,
                "amount": _to_float(item.amount, 0.0),
            }
            for item in sorted(receipt.items, key=lambda x: x.line_order)
        ],
        "subtotal": _to_float(extracted_json.get("subtotal"), _to_float(receipt.subtotal, 0.0)),
        "tax": _to_float(extracted_json.get("tax"), _to_float(receipt.tax, 0.0)),
        "total": _to_float(extracted_json.get("total"), _to_float(receipt.total, 0.0)),
    }

    validation = {
        "status": receipt.validation_status or "WARN",
        "flags": extracted_json.get("flags") if isinstance(extracted_json.get("flags"), list) else [],
        "confidence": receipt.confidence_scores if isinstance(receipt.confidence_scores, dict) else {},
    }

    return {
        "receipt_id": receipt.id,
        "status": _derive_status(receipt),
        "extracted": extracted,
        "validation": validation,
    }


async def process_receipt(
    file: UploadFile,
    db: AsyncSession,
    user_email: str,
) -> dict[str, object]:
    allowed_mime = {"image/jpeg", "image/png"}
    if file.content_type not in allowed_mime:
        raise _http_error(422, "invalid_mime", "Only image/jpeg and image/png are supported.")

    content = await file.read()
    max_size = int(getattr(settings, "MAX_UPLOAD_MB", 20)) * 1024 * 1024
    if len(content) > max_size:
        raise _http_error(422, "file_too_large", f"Maximum upload size is {getattr(settings, 'MAX_UPLOAD_MB', 20)} MB.")

    upload_dir = Path(getattr(settings, "UPLOAD_DIR", "uploads"))
    upload_dir.mkdir(parents=True, exist_ok=True)

    filename = file.filename or "receipt.jpg"
    stored_name = f"{uuid4()}_{filename}"
    image_path = upload_dir / stored_name
    image_path.write_bytes(content)

    receipt = Receipt(
        original_filename=filename,
        image_path=str(image_path),
        validation_status=None,
    )
    _set_status_if_present(receipt, "processing")
    db.add(receipt)
    await db.commit()
    await db.refresh(receipt)

    try:
        enhanced_path = await enhancement_service.enhance_image(str(image_path))

        raw_result = await ocr_service.extract_receipt_data(enhanced_path, user_email)
        if isinstance(raw_result, str):
            extracted = parser_service.parse_ocr_output(raw_result)
            raw_ocr_text = raw_result
        else:
            extracted = raw_result
            raw_ocr_text = json.dumps(raw_result)

        validation = validation_service.validate_receipt(extracted)

        line_items = extracted.get("line_items", []) or []
        for index, item in enumerate(line_items):
            if not isinstance(item, dict):
                continue
            db.add(
                ReceiptItem(
                    receipt_id=receipt.id,
                    description=str(item.get("description") or ""),
                    quantity=item.get("quantity"),
                    unit_price=item.get("unit_price"),
                    amount=_to_float(item.get("amount"), 0.0),
                    line_order=index,
                )
            )

        receipt.enhanced_image_path = enhanced_path
        receipt.vendor = extracted.get("vendor") or None
        receipt.receipt_date = _parse_receipt_date(extracted.get("date"))
        receipt.currency = extracted.get("currency") or None
        receipt.subtotal = extracted.get("subtotal")
        receipt.tax = extracted.get("tax")
        receipt.total = extracted.get("total")
        receipt.validation_status = validation.get("status")
        receipt.confidence_scores = validation.get("confidence", {})
        receipt.raw_ocr_text = raw_ocr_text
        receipt.extracted_json = extracted
        _set_status_if_present(receipt, "complete")

        await db.commit()
        return await get_receipt(receipt.id, db)
    except HTTPException:
        _set_status_if_present(receipt, "failed")
        receipt.validation_status = "FAIL"
        await db.commit()
        raise
    except Exception as exc:  # noqa: BLE001
        _set_status_if_present(receipt, "failed")
        receipt.validation_status = "FAIL"
        await db.commit()
        raise _http_error(500, "processing_failed", f"Receipt processing failed: {exc}") from exc


async def get_receipt(receipt_id: UUID, db: AsyncSession) -> dict[str, object]:
    stmt = select(Receipt).options(selectinload(Receipt.items)).where(Receipt.id == receipt_id)
    result = await db.execute(stmt)
    receipt = result.scalar_one_or_none()
    if receipt is None:
        raise _http_error(404, "receipt_not_found", "Receipt not found.")
    return _receipt_to_response(receipt)


async def get_history(db: AsyncSession) -> list[dict[str, object]]:
    stmt = select(Receipt).order_by(Receipt.created_at.desc())
    result = await db.execute(stmt)
    receipts = result.scalars().all()
    return [
        {
            "receipt_id": receipt.id,
            "vendor": receipt.vendor,
            "receipt_date": receipt.receipt_date.isoformat() if receipt.receipt_date else None,
            "total": _to_float(receipt.total, 0.0) if receipt.total is not None else None,
            "validation_status": receipt.validation_status,
            "created_at": receipt.created_at.isoformat(),
        }
        for receipt in receipts
    ]
