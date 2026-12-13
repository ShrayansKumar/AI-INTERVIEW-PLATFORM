import logging
import re

from app.services.embedding_service import generate_embedding
from app.services.llm_service import invoke_groq_json

logger = logging.getLogger(__name__)


CHUNKING_PROMPT = """You are splitting a resume into meaningful, detailed chunks for retrieval.

Below is the full raw resume text. Split it into chunks by section (e.g. each project gets its own chunk,
each work/research experience gets its own chunk, education gets its own chunk, coursework gets its own chunk,
each extracurricular gets its own chunk, skills get their own chunk).

CRITICAL: Preserve ALL detail from the original text in each chunk -- bullet points, specific technologies,
metrics, achievements. Do NOT summarize or shorten anything. Copy the relevant text for each section
faithfully, just reorganized into separate chunks.

Return ONLY a valid JSON object in this exact shape, no markdown, no preamble:
{{
  "chunks": [
    {{"section": "project", "content": "full detailed text for this project, all bullet points included"}},
    {{"section": "experience", "content": "full detailed text for this experience entry"}},
    {{"section": "education", "content": "..."}},
    {{"section": "coursework", "content": "..."}},
    {{"section": "extracurricular", "content": "..."}},
    {{"section": "skills", "content": "..."}}
  ]
}}

Resume text:
---
{resume_text}
---

JSON output:"""


def _split_markdown_sections(raw_text: str) -> list[dict]:
    """Deterministic fallback that splits Docling Markdown on '## ' headings."""
    parts = re.split(r"(?=^##\s+)", raw_text.strip(), flags=re.MULTILINE)
    chunks = []
    for part in parts:
        text = part.strip()
        if not text:
            continue
        first_line = text.splitlines()[0].lstrip("# ").strip().lower()
        if "experience" in first_line:
            section = "experience"
        elif "project" in first_line:
            section = "project"
        elif "skill" in first_line:
            section = "skills"
        elif "education" in first_line:
            section = "education"
        elif "coursework" in first_line:
            section = "coursework"
        elif "extracurricular" in first_line or "achievement" in first_line:
            section = "extracurricular"
        else:
            section = "section"
        chunks.append({"section": section, "content": text})

    return chunks or [{"section": "raw", "content": raw_text}]


def chunk_resume_text_detailed(raw_text: str) -> list[dict]:
    """
    Uses an LLM to split the FULL raw resume text into detailed, section-based
    chunks -- preserving all bullet points and specifics, not just summary fields.
    """
    prompt = CHUNKING_PROMPT.format(resume_text=raw_text)
    chunks = []

    try:
        parsed = invoke_groq_json(prompt, temperature=0)
        if isinstance(parsed, dict):
            chunks = parsed.get("chunks", [])
        elif isinstance(parsed, list):
            chunks = parsed
    except Exception as exc:
        logger.warning("LLM resume chunking failed (%r); using Markdown section split.", exc)

    if not chunks:
        chunks = _split_markdown_sections(raw_text)

    return chunks


async def embed_and_store_resume_chunks(db, user_id, structured_data: dict, raw_text: str):
    from app.models.resume_chunk import ResumeChunk
    from sqlalchemy import delete

    # Clear old chunks for this user first (resume may have been re-uploaded)
    await db.execute(delete(ResumeChunk).where(ResumeChunk.user_id == user_id))

    chunks = chunk_resume_text_detailed(raw_text)

    for chunk in chunks:
        content = chunk.get("content", "").strip()
        if not content:
            continue
        embedding = generate_embedding(content)
        db.add(ResumeChunk(
            user_id=user_id,
            content=content,
            section=chunk.get("section", "raw"),
            embedding=embedding,
        ))

    await db.commit()