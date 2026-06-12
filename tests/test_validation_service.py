import pytest
from app.services.validation_service import validate_receipt


class TestValidationService:
    """Pure unit tests for validate_receipt() — no DB, no external calls."""

    def test_pass_when_math_correct(self):
        """All items sum correctly, all fields present → PASS."""
        receipt = {
            "vendor": "Whole Foods",
            "date": "2026-06-11",
            "currency": "USD",
            "line_items": [
                {"description": "Apples", "quantity": 2, "unit_price": 1.50, "amount": 3.00},
                {"description": "Milk", "quantity": 1, "unit_price": 4.00, "amount": 4.00},
            ],
            "subtotal": 7.00,
            "tax": 0.49,
            "total": 7.49,
            "confidence": {
                "vendor": 0.95,
                "date": 0.90,
                "total": 0.98,
            },
        }

        result = validate_receipt(receipt)

        assert result["status"] == "PASS"
        assert result["flags"] == []
        assert isinstance(result["confidence"], dict)

    def test_warn_when_item_sum_off_small(self):
        """Difference of 0.03 between items and subtotal → WARN with flag."""
        receipt = {
            "vendor": "Store",
            "date": "2026-06-11",
            "currency": "USD",
            "line_items": [
                {"description": "Item A", "quantity": 1, "unit_price": 10.00, "amount": 10.00},
                {"description": "Item B", "quantity": 1, "unit_price": 5.00, "amount": 5.00},
            ],
            "subtotal": 15.03,  # Off by 0.03 (within WARN tolerance 0.01 < diff <= 0.05)
            "tax": 1.05,
            "total": 16.08,
            "confidence": {"vendor": 0.95, "date": 0.90, "total": 0.95},
        }

        result = validate_receipt(receipt)

        assert result["status"] == "WARN"
        assert len(result["flags"]) > 0
        assert any("line item" in flag.lower() for flag in result["flags"])

    def test_fail_when_total_zero(self):
        """total=0.0 → FAIL."""
        receipt = {
            "vendor": "Store",
            "date": "2026-06-11",
            "currency": "USD",
            "line_items": [
                {"description": "Item", "quantity": 1, "unit_price": 10.00, "amount": 10.00},
            ],
            "subtotal": 10.00,
            "tax": 1.00,
            "total": 0.0,  # Invalid: zero total
            "confidence": {"vendor": 0.95, "date": 0.90, "total": 0.50},
        }

        result = validate_receipt(receipt)

        assert result["status"] == "FAIL"
        assert len(result["flags"]) > 0

    def test_fail_when_math_exceeds_tolerance(self):
        """Difference of 0.10 between subtotal and subtotal+tax → FAIL."""
        receipt = {
            "vendor": "Store",
            "date": "2026-06-11",
            "currency": "USD",
            "line_items": [
                {"description": "Item", "quantity": 1, "unit_price": 10.00, "amount": 10.00},
            ],
            "subtotal": 10.00,
            "tax": 1.00,
            "total": 9.90,  # Off by 0.10 (exceeds FAIL tolerance > 0.05)
            "confidence": {"vendor": 0.95, "date": 0.90, "total": 0.80},
        }

        result = validate_receipt(receipt)

        assert result["status"] == "FAIL"
        assert len(result["flags"]) > 0
        assert any("total" in flag.lower() for flag in result["flags"])

    def test_warn_when_vendor_missing(self):
        """vendor="" → WARN with flag mentioning vendor."""
        receipt = {
            "vendor": "",  # Missing vendor
            "date": "2026-06-11",
            "currency": "USD",
            "line_items": [
                {"description": "Item", "quantity": 1, "unit_price": 10.00, "amount": 10.00},
            ],
            "subtotal": 10.00,
            "tax": 1.00,
            "total": 11.00,
            "confidence": {"vendor": 0.0, "date": 0.90, "total": 0.95},
        }

        result = validate_receipt(receipt)

        assert result["status"] == "WARN"
        assert len(result["flags"]) > 0
        assert any("vendor" in flag.lower() for flag in result["flags"])

    def test_flags_populated_on_warn(self):
        """status=WARN → flags list is non-empty."""
        receipt = {
            "vendor": "Store",
            "date": None,  # Missing date
            "currency": "USD",
            "line_items": [],
            "subtotal": 0.0,
            "tax": 0.0,
            "total": 0.0,
            "confidence": {"vendor": 0.95, "date": 0.0, "total": 0.0},
        }

        result = validate_receipt(receipt)

        assert result["status"] in ["WARN", "FAIL"]
        assert isinstance(result["flags"], list)
        assert len(result["flags"]) > 0
