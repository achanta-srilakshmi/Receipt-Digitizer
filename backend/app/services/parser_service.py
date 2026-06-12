from __future__ import annotations

import json
import re


def _strip_markdown_fences(raw_text: str) -> str:
    text = raw_text.strip()
    fenced_match = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, flags=re.DOTALL)
    if fenced_match:
        return fenced_match.group(1).strip()
    return text


def parse_ocr_output(raw_text: str) -> dict:
    cleaned = _strip_markdown_fences(raw_text)

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid OCR JSON") from exc

    required_fields = ["vendor", "date", "line_items", "total"]
    for field in required_fields:
        if field not in parsed:
            raise ValueError(f"Missing required field: {field}")

    return parsed
