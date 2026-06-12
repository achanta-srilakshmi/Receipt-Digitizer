from __future__ import annotations

import asyncio
import base64
import json
from pathlib import Path

from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableLambda

from app.ai.llm import get_vision_llm


def _load_prompt(prompt_file: str) -> str:
    prompt_path = Path(__file__).resolve().parents[1] / "ai" / "prompts" / prompt_file
    return prompt_path.read_text(encoding="utf-8")


def _build_message(prompt_text: str, image_b64: str) -> HumanMessage:
    return HumanMessage(
        content=[
            {"type": "text", "text": prompt_text},
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"},
            },
        ]
    )


def _extract_content(response: object) -> str:
    content = getattr(response, "content", "")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and "text" in item:
                parts.append(str(item["text"]))
            else:
                parts.append(str(item))
        return "".join(parts)
    return str(content)


async def extract_receipt_data(enhanced_image_path: str, user_email: str) -> dict:
    try:
        llm = get_vision_llm()
        image_bytes = await asyncio.to_thread(Path(enhanced_image_path).read_bytes)
        image_b64 = base64.b64encode(image_bytes).decode("utf-8")

        extract_prompt = _load_prompt("ocr_extract.txt")
        message = _build_message(extract_prompt, image_b64)

        invoke_chain = RunnableLambda(
            lambda input_message: llm.invoke(
                [input_message],
                config={"metadata": {"user_email": user_email}},
            )
        )

        first_response = await asyncio.to_thread(invoke_chain.invoke, message)
        raw_output = _extract_content(first_response)

        try:
            return json.loads(raw_output)
        except json.JSONDecodeError:
            correction_prompt = _load_prompt("ocr_correction.txt")
            correction_message = HumanMessage(
                content=f"{correction_prompt}\n\nMalformed JSON:\n{raw_output}"
            )
            second_response = await asyncio.to_thread(
                llm.invoke,
                [correction_message],
                config={"metadata": {"user_email": user_email}},
            )
            corrected_output = _extract_content(second_response)
            try:
                return json.loads(corrected_output)
            except json.JSONDecodeError as exc:
                raise ValueError("OCR extraction failed after retry") from exc
    except ValueError:
        raise
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"OCR extraction failed: {exc}") from exc
