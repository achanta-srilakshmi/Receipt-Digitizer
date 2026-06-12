from __future__ import annotations


def _to_float(value: object, default: float = 0.0) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def validate_receipt(extracted: dict) -> dict:
    flags: list[str] = []
    has_fail = False

    line_items = extracted.get("line_items", []) or []
    items_sum = sum(_to_float(item.get("amount"), 0.0) for item in line_items)
    subtotal_raw = extracted.get("subtotal")
    tax = _to_float(extracted.get("tax"), 0.0)
    total = _to_float(extracted.get("total"), 0.0)

    has_explicit_subtotal = subtotal_raw not in (None, "", 0, 0.0)
    subtotal = _to_float(subtotal_raw, items_sum)

    if has_explicit_subtotal:
        diff1 = abs(items_sum - subtotal)
        if diff1 > 0.05:
            has_fail = True
            flags.append("Line items do not match subtotal")
        elif diff1 > 0.01:
            flags.append("Minor line item discrepancy")

        diff2 = abs((subtotal + tax) - total)
        if diff2 > 0.05:
            has_fail = True
            flags.append("Total does not match subtotal + tax")
        elif diff2 > 0.01:
            flags.append("Total does not match subtotal + tax")
    else:
        diff = abs((items_sum + tax) - total)
        if diff > 0.05:
            has_fail = True
            flags.append("Total does not match line items + tax")
        elif diff > 0.01:
            flags.append("Total does not match line items + tax")

    for field in ("vendor", "date", "total"):
        value = extracted.get(field)
        if value is None or value == "":
            flags.append(f"Missing field: {field}")

    if has_fail:
        status = "FAIL"
    elif flags:
        status = "WARN"
    else:
        status = "PASS"

    confidence = extracted.get("confidence", {})
    if not isinstance(confidence, dict):
        confidence = {}

    return {
        "status": status,
        "flags": flags,
        "confidence": confidence,
    }
    flags: list[str] = []
    has_fail = False

    line_items = extracted.get("line_items", []) or []
    items_sum = sum(_to_float(item.get("amount"), 0.0) for item in line_items)
    subtotal = _to_float(extracted.get("subtotal"), 0.0)
    tax = _to_float(extracted.get("tax"), 0.0)
    total = _to_float(extracted.get("total"), 0.0)

    diff1 = abs(items_sum - subtotal)
    if diff1 > 0.05:
        has_fail = True
        flags.append("Line items do not match subtotal")
    elif diff1 > 0.01:
        flags.append("Minor line item discrepancy")

    diff2 = abs((subtotal + tax) - total)
    if diff2 > 0.05:
        has_fail = True
        flags.append("Total does not match subtotal + tax")
    elif diff2 > 0.01:
        flags.append("Total does not match subtotal + tax")

    for field in ("vendor", "date", "total"):
        value = extracted.get(field)
        if value is None or value == "":
            flags.append(f"Missing field: {field}")

    if has_fail:
        status = "FAIL"
    elif flags:
        status = "WARN"
    else:
        status = "PASS"

    confidence = extracted.get("confidence", {})
    if not isinstance(confidence, dict):
        confidence = {}

    return {
        "status": status,
        "flags": flags,
        "confidence": confidence,
    }
