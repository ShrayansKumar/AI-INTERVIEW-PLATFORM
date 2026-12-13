import logging

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

TAVILY_SEARCH_URL = "https://api.tavily.com/search"


async def search_company_role_context(
    company_name: str,
    target_role: str,
    max_results: int = 5,
) -> list[str]:
    """
    Queries Tavily Search (basic search = 1 free-tier credit) for real-world
    interview experiences, role expectations, and common questions for a
    company + target role. Returns formatted text snippets or [] on skip/error.
    """
    if not settings.tavily_api_key:
        return []

    query = f"{company_name} {target_role} interview questions process rounds experience"
    payload = {
        "api_key": settings.tavily_api_key,
        "query": query,
        "search_depth": "basic",
        "max_results": max_results,
        "include_answer": True,
    }

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(TAVILY_SEARCH_URL, json=payload)
            response.raise_for_status()
            data = response.json()
    except Exception as exc:
        logger.warning("Tavily lookup failed for %s (%s): %r", company_name, target_role, exc)
        return []

    snippets: list[str] = []
    answer = (data.get("answer") or "").strip()
    if answer:
        snippets.append(f"[{company_name} - {target_role} Overview] {answer}")

    for item in data.get("results", []):
        title = (item.get("title") or "").strip()
        content = (item.get("content") or "").strip()
        if content:
            prefix = f"[{title}] " if title else ""
            snippets.append(f"{prefix}{content}")

    return snippets
