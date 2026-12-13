import json
import re

from langchain_groq import ChatGroq

from app.config import settings


def get_groq_llm(
    temperature: float = 0,
    max_tokens: int = 8192,
    json_mode: bool = False,
) -> ChatGroq:
    """
    Returns a configured ChatGroq client with enough output budget for
    reasoning models (which share max_tokens with reasoning_tokens) and
    low reasoning effort to avoid truncation and minimize latency.
    """
    model_kwargs = {
        "extra_body": {"reasoning_effort": "low"},
    }
    if json_mode:
        model_kwargs["response_format"] = {"type": "json_object"}

    return ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_llm_model,
        temperature=temperature,
        max_tokens=max_tokens,
        model_kwargs=model_kwargs,
    )


def parse_json_response(raw_output: str) -> dict | list:
    """
    Parses JSON returned by an LLM, tolerating markdown code fences or
    stray leading/trailing prose around the JSON payload.
    """
    text = (raw_output or "").strip()

    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if fence_match:
        text = fence_match.group(1).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Fall back to extracting the outermost {...} or [...] block
    first_obj = text.find("{")
    first_arr = text.find("[")
    starts = [idx for idx in (first_obj, first_arr) if idx != -1]
    if starts:
        start = min(starts)
        open_ch = text[start]
        close_ch = "}" if open_ch == "{" else "]"
        end = text.rfind(close_ch)
        if end > start:
            candidate = text[start : end + 1]
            return json.loads(candidate)

    return json.loads(text)
