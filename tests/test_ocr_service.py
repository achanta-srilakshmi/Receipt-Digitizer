import pytest
import json
from unittest.mock import AsyncMock, patch, MagicMock
from app.services.ocr_service import extract_receipt_data


@pytest.mark.asyncio
class TestOCRService:
    """pytest-asyncio tests for OCR extraction with mocked vision_llm."""

    async def test_successful_extraction(self):
        """Mock returns valid JSON string → returns parsed dict."""
        valid_json = json.dumps({
            "vendor": "Whole Foods",
            "date": "2026-06-11",
            "currency": "USD",
            "line_items": [
                {"description": "Apples", "quantity": 2, "unit_price": 1.50, "amount": 3.00},
            ],
            "subtotal": 3.00,
            "tax": 0.21,
            "total": 3.21,
            "confidence": {"vendor": 0.95, "date": 0.90, "total": 0.98},
        })

        mock_response = MagicMock()
        mock_response.content = valid_json

        with patch("app.services.ocr_service.vision_llm") as mock_llm:
            mock_llm.invoke = AsyncMock(return_value=mock_response)

            result = await extract_receipt_data(
                "tests/fixtures/receipt.jpg",
                user_email="test@example.com"
            )

            assert isinstance(result, dict)
            assert result["vendor"] == "Whole Foods"
            assert result["total"] == 3.21
            assert result["confidence"]["vendor"] == 0.95

    async def test_retry_on_malformed_json(self):
        """First call returns malformed JSON, second call returns valid JSON → succeeds."""
        malformed_json = "{bad json"
        valid_json = json.dumps({
            "vendor": "Store",
            "date": "2026-06-11",
            "currency": "USD",
            "line_items": [],
            "subtotal": 0.0,
            "tax": 0.0,
            "total": 0.0,
            "confidence": {},
        })

        mock_response_bad = MagicMock()
        mock_response_bad.content = malformed_json

        mock_response_good = MagicMock()
        mock_response_good.content = valid_json

        with patch("app.services.ocr_service.vision_llm") as mock_llm:
            # First call returns bad JSON, second call returns good JSON
            mock_llm.invoke = AsyncMock(side_effect=[mock_response_bad, mock_response_good])

            result = await extract_receipt_data(
                "tests/fixtures/receipt.jpg",
                user_email="test@example.com"
            )

            assert isinstance(result, dict)
            assert result["vendor"] == "Store"
            # Verify invoke was called twice (retry)
            assert mock_llm.invoke.call_count == 2

    async def test_raises_on_double_failure(self):
        """Both calls return malformed JSON → raises ValueError."""
        malformed_json = "{bad json"

        mock_response_bad = MagicMock()
        mock_response_bad.content = malformed_json

        with patch("app.services.ocr_service.vision_llm") as mock_llm:
            # Both calls return bad JSON
            mock_llm.invoke = AsyncMock(return_value=mock_response_bad)

            with pytest.raises(ValueError) as exc_info:
                await extract_receipt_data(
                    "tests/fixtures/receipt.jpg",
                    user_email="test@example.com"
                )

            assert "OCR extraction failed after retry" in str(exc_info.value)
