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
