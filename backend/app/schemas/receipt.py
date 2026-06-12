from __future__ import annotations

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class LineItem(BaseModel):
    description: str
    quantity: float | None
    unit_price: float | None
    amount: float


class ExtractedReceipt(BaseModel):
    vendor: str
    date: str
    currency: str
    line_items: list[LineItem]
    subtotal: float
    tax: float
    total: float


class ValidationResult(BaseModel):
    status: Literal["PASS", "WARN", "FAIL"]
    flags: list[str]
    confidence: dict[str, float]


class ReceiptResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    receipt_id: UUID
    status: str
    extracted: ExtractedReceipt
    validation: ValidationResult


class ReceiptHistoryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    receipt_id: UUID
    vendor: str | None
    receipt_date: str | None
    total: float | None
    validation_status: str | None
    created_at: str
