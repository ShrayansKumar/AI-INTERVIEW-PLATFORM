import json
import logging

from sqlalchemy import func, select

from app.agents.state import InterviewState
from app.db.session import AsyncSessionLocal
from app.models.knowledge_chunk import KnowledgeChunk
from app.services.difficulty_service import compute_next_difficulty, difficulty_instruction
from app.services.embedding_service import generate_embedding
from app.services.llm_service import get_groq_llm, parse_json_response
from app.services.resume_retrieval_service import retrieve_resume_chunks
from app.services.retrieval_service import retrieve_relevant_chunks
from app.services.tavily_service import search_company_role_context

logger = logging.getLogger(__name__)

QUESTION_GENERATION_PROMPT = """You are an expert technical interviewer preparing questions for a candidate interviewing at {company_name} for the {target_role} role.

Relevant excerpts retrieved from the candidate's resume:
{resume_context}

Relevant company and role-specific context (job requirements, past interview patterns, OA/round topics):
{company_context}

Difficulty guidance: {difficulty_note}

Generate EXACTLY 5 personalized interview questions tailored to {company_name} and the {target_role} role, with this STRICT mandatory distribution:

- Question 1: Must be about the candidate's WORK/RESEARCH EXPERIENCE (look for an "experience" section in
  the resume excerpts above -- reference specific technical details, methods, or results mentioned there).
  If truly no experience section exists in the excerpts, ask about the candidate's most technically complex project instead.
- Question 2: Must be about ONE of the candidate's PROJECTS (reference the project name directly).
- Question 3: Must be about a DIFFERENT project than Question 2 OR a {company_name} {target_role} technical/system-design/ML/DSA topic grounded in the company context above.
- Question 4: Must draw on EDUCATION or COURSEWORK (e.g. a fundamentals question relevant to {target_role} tied to a listed course).
- Question 5: Must be BEHAVIORAL, ideally referencing an EXTRACURRICULAR activity if one is listed in the excerpts.

Each question must reference SPECIFIC details from the resume excerpts (names, technologies, metrics) --
do not write a generic version of any question. Question 1 in particular must not be skipped or merged into
a project question if an experience section with real content is present in the excerpts above.

Return ONLY a valid JSON object in this exact shape, no markdown, no preamble:
{{"questions": ["question 1", "question 2", "question 3", "question 4", "question 5"]}}
"""


async def _get_or_fetch_company_context(db, company_name: str, target_role: str) -> str:
    """
    Retrieves seeded pgvector chunks for the company and enriches/caches with
    Tavily web search results for (company_name, target_role) if not yet cached.
    """
    company_chunks = await retrieve_relevant_chunks(
        db,
        query=f"{company_name} {target_role} interview questions topics",
        company=company_name,
        top_k=5,
    )

    role_slug = "_".join(target_role.lower().split())[:60] or "general"
    tavily_source = f"tavily:{role_slug}"

    existing_tavily = await db.execute(
        select(KnowledgeChunk.id)
        .where(func.lower(KnowledgeChunk.company) == company_name.strip().lower())
        .where(KnowledgeChunk.source == tavily_source)
        .limit(1)
    )
    has_tavily_cache = existing_tavily.scalar_one_or_none() is not None

    tavily_snippets: list[str] = []
    if not has_tavily_cache:
        tavily_snippets = await search_company_role_context(company_name, target_role)
        if tavily_snippets:
            try:
                for snippet in tavily_snippets[:3]:
                    embedding = generate_embedding(snippet)
                    db.add(
                        KnowledgeChunk(
                            content=snippet,
                            embedding=embedding,
                            source=tavily_source,
                            company=company_name.strip(),
                        )
                    )
                await db.commit()
            except Exception as exc:
                logger.warning("Failed to cache Tavily chunks: %r", exc)
                await db.rollback()

    combined_parts = [c.content for c in company_chunks]
    for snippet in tavily_snippets:
        if snippet not in combined_parts:
            combined_parts.append(snippet)

    return "\n".join(combined_parts) or (
        f"No pre-seeded context found; tailor questions to {company_name}'s typical hiring bar for {target_role}."
    )


async def question_agent(state: InterviewState) -> dict:
    company_name = (state.get("company_name") or "Amazon").strip()
    target_role = (state.get("target_role") or "Software Engineer").strip()
    user_id = state.get("user_id")
    evaluations_so_far = state.get("evaluations", [])

    async with AsyncSessionLocal() as db:
        company_context = await _get_or_fetch_company_context(db, company_name, target_role)

        resume_chunks = []
        if user_id:
            resume_chunks = await retrieve_resume_chunks(
                db, user_id=user_id, query=f"interview question topics for {company_name} {target_role} role", top_k=8
            )

    resume_context = "\n".join(c.content for c in resume_chunks) or "No resume data available."

    difficulty_level = compute_next_difficulty(evaluations_so_far)
    difficulty_note = difficulty_instruction(difficulty_level)

    llm = get_groq_llm(temperature=0.3, json_mode=True)

    prompt = QUESTION_GENERATION_PROMPT.format(
        company_name=company_name,
        target_role=target_role,
        resume_context=resume_context,
        company_context=company_context,
        difficulty_note=difficulty_note,
    )

    response = llm.invoke(prompt)
    raw_output = response.content.strip()

    try:
        parsed = parse_json_response(raw_output)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"LLM did not return valid JSON ({exc.msg} at pos {exc.pos}). "
            f"Raw output: {raw_output[:500]}"
        )

    if isinstance(parsed, dict):
        questions = parsed.get("questions", [])
    elif isinstance(parsed, list):
        questions = parsed
    else:
        questions = []

    if not isinstance(questions, list) or not questions:
        raise ValueError(f"LLM JSON missing 'questions' list. Raw output: {raw_output[:500]}")

    return {
        "company_context": company_context,
        "questions": [str(q) for q in questions],
    }
