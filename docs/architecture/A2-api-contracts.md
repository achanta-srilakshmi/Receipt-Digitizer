# API Contracts — Receipt Digitizer

## Endpoints (for each: method, path, request body, response shape, error codes)

### 1) Upload Receipt
- Method: POST
- Path: /api/receipts/upload
- FastAPI route contract: response_model=ReceiptResponse
- Request body: multipart/form-data
	- file: binary (required; image/jpeg or image/png)
- Response shape (200, application/json): ReceiptResponse
	- receipt_id: UUID
	- status: str
	- extracted: ExtractedReceipt
	- validation: ValidationResult
- Error codes:
	- 422: invalid MIME type, file too large, or invalid request payload
	- 500: processing failure in enhancement/OCR/parsing/validation/persistence

### 2) Get Receipt History
- Method: GET
- Path: /api/receipts/
- FastAPI route contract: response_model=list[ReceiptHistoryItem]
- Request body: none
- Response shape (200, application/json): list[ReceiptHistoryItem]
	- receipt_id: UUID
	- vendor: str | null
	- receipt_date: str | null
	- total: float | null
	- validation_status: str | null
	- created_at: str
- Error codes:
	- 500: backend retrieval failure

### 3) Get Receipt By ID
- Method: GET
- Path: /api/receipts/{receipt_id}
- FastAPI route contract: response_model=ReceiptResponse
- Request body: none
- Path params:
	- receipt_id: UUID
- Response shape (200, application/json): ReceiptResponse
	- receipt_id: UUID
	- status: str
	- extracted: ExtractedReceipt
	- validation: ValidationResult
- Error codes:
	- 404: receipt not found
	- 422: invalid UUID format
	- 500: backend retrieval failure

### 4) Export Receipt PDF
- Method: GET
- Path: /api/receipts/{receipt_id}/export
- FastAPI route contract: returns StreamingResponse(media_type="application/pdf") with explicit Content-Disposition header
- Request body: none
- Path params:
	- receipt_id: UUID
- Response shape (200, application/pdf): binary PDF stream
	- Headers:
		- Content-Type: application/pdf
		- Content-Disposition: attachment; filename="receipt_{receipt_id}.pdf"
- Error codes:
	- 404: receipt not found
	- 422: invalid UUID format
	- 500: PDF generation failure

## Pydantic Schemas (field list per schema with types)

### LineItem
- description: str
- quantity: float | None
- unit_price: float | None
- amount: float

### ExtractedReceipt
- vendor: str
- date: str
- currency: str
- line_items: list[LineItem]
- subtotal: float
- tax: float
- total: float

### ValidationResult
- status: Literal["PASS", "WARN", "FAIL"]
- flags: list[str]
- confidence: dict[str, float]

### ReceiptResponse
- receipt_id: UUID
- status: str
- extracted: ExtractedReceipt
- validation: ValidationResult

### ReceiptHistoryItem
- receipt_id: UUID
- vendor: str | None
- receipt_date: str | None
- total: float | None
- validation_status: str | None
- created_at: str

## Error response format

AI metadata requirement:
- Every LLM invocation must include config.metadata.user_email for cost attribution.

All non-2xx responses should use a structured object in detail for consistency:

```json
{
	"detail": {
		"error": "string_code",
		"message": "Human-readable description"
	}
}
```

Examples:
- 422: {"detail": {"error": "invalid_mime", "message": "Only JPEG and PNG are supported."}}
- 404: {"detail": {"error": "receipt_not_found", "message": "Receipt not found."}}
- 500: {"detail": {"error": "processing_failed", "message": "Receipt processing failed."}}
