from functools import lru_cache
from io import BytesIO
import json
import logging
import os
from pathlib import Path

from docling.datamodel.base_models import DocumentStream, InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
import fitz  # PyMuPDF fallback
from app.services.llm_service import get_groq_llm, parse_json_response
from app.utils.prompt_templates import RESUME_STRUCTURING_PROMPT

logger = logging.getLogger(__name__)

MAX_RESUME_PAGES = 10
MIN_TEXT_CHARS_BEFORE_OCR = 80


@lru_cache(maxsize=2)
def _get_converter(do_ocr: bool) -> DocumentConverter:
    """Builds and caches a Docling PDF converter for non-OCR or OCR mode."""
    artifacts_dir = os.environ.get("DOCLING_ARTIFACTS_PATH")
    pipeline_options = PdfPipelineOptions(
        do_ocr=do_ocr,
        do_table_structure=True,
        artifacts_path=Path(artifacts_dir) if artifacts_dir else None,
    )
    return DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options),
        }
    )


def _convert_with_docling(file_bytes: bytes, filename: str, do_ocr: bool) -> str:
    """Converts PDF bytes to Markdown via Docling."""
    source = DocumentStream(name=filename or "resume.pdf", stream=BytesIO(file_bytes))
    result = _get_converter(do_ocr).convert(source, max_num_pages=MAX_RESUME_PAGES)
    return result.document.export_to_markdown().strip()


def _extract_with_pymupdf(file_bytes: bytes) -> str:
    """Fallback raw text extraction using PyMuPDF."""
    text_parts = []
    with fitz.open(stream=file_bytes, filetype="pdf") as doc:
        for page in doc:
            text_parts.append(page.get_text())
    return "\n".join(text_parts).strip()


def _extract_pdf_links_markdown(file_bytes: bytes, existing_text: str) -> str:
    """
    Extracts embedded PDF URI link annotations (such as inline 'Live Site',
    'LinkedIn', 'LeetCode', or 'Certificate' links that Docling omits) along
    with their horizontal line context so the LLM can map each URL accurately.
    """
    entries: list[str] = []
    seen_uris: set[str] = set()

    try:
        with fitz.open(stream=file_bytes, filetype="pdf") as doc:
            for page in doc[:MAX_RESUME_PAGES]:
                links = page.get_links()
                if not links:
                    continue

                words = page.get_text("words")  # (x0, y0, x1, y1, word, block, line, word_no)
                for link in links:
                    uri = (link.get("uri") or "").strip()
                    if not uri or not uri.startswith(("http://", "https://")):
                        continue
                    if uri in existing_text or uri in seen_uris:
                        continue
                    seen_uris.add(uri)

                    rect = fitz.Rect(link["from"])
                    rect_y_mid = (rect.y0 + rect.y1) / 2

                    anchor_words = [
                        w[4]
                        for w in words
                        if rect.intersects(fitz.Rect(w[0], w[1], w[2], w[3]))
                    ]
                    anchor = " ".join(anchor_words).strip() or "Link"

                    row_words = sorted(
                        (w for w in words if abs(((w[1] + w[3]) / 2) - rect_y_mid) <= 6),
                        key=lambda w: w[0],
                    )
                    context = " ".join(w[4] for w in row_words).strip()

                    if context and context != anchor:
                        entries.append(f"- [{anchor}]({uri}) (line: {context})")
                    else:
                        entries.append(f"- [{anchor}]({uri})")
    except Exception as exc:
        logger.warning("PyMuPDF link extraction failed (%r); skipping links.", exc)
        return ""

    if not entries:
        return ""
    return "## Extracted Hyperlinks\n" + "\n".join(entries)


def extract_text_from_pdf(file_bytes: bytes, filename: str = "resume.pdf") -> str:
    """
    Extracts structured Markdown text (preserving tables and columns) from a PDF.
    Runs Docling without OCR first for speed, falling back to OCR for scanned/image PDFs,
    appends inline PDF hyperlink annotations via PyMuPDF, and falls back to PyMuPDF on error.
    """
    try:
        markdown_text = _convert_with_docling(file_bytes, filename, do_ocr=False)
        non_ws_len = len("".join(markdown_text.split()))

        if non_ws_len < MIN_TEXT_CHARS_BEFORE_OCR:
            ocr_text = _convert_with_docling(file_bytes, filename, do_ocr=True)
            if len("".join(ocr_text.split())) > non_ws_len:
                markdown_text = ocr_text

        links_section = _extract_pdf_links_markdown(file_bytes, markdown_text)
        if links_section:
            return f"{markdown_text}\n\n{links_section}".strip()
        return markdown_text
    except Exception as exc:
        logger.warning("Docling extraction failed (%r); falling back to PyMuPDF.", exc)
        return _extract_with_pymupdf(file_bytes)


def structure_resume_text(resume_text: str) -> dict:
    """
    Sends raw resume text to Groq and returns structured JSON
    with contact, skills, projects, experience, education, and extracurriculars.
    """
    llm = get_groq_llm(temperature=0, json_mode=True)

    prompt = RESUME_STRUCTURING_PROMPT.format(resume_text=resume_text)
    response = llm.invoke(prompt)

    raw_output = response.content.strip()

    try:
        structured_data = parse_json_response(raw_output)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"LLM did not return valid JSON ({exc.msg} at pos {exc.pos}). "
            f"Raw output: {raw_output[:500]}"
        )

    if not isinstance(structured_data, dict):
        raise ValueError(f"Expected JSON object from LLM, got {type(structured_data).__name__}")

    if not structured_data.get("skills") and isinstance(structured_data.get("skill_categories"), dict):
        flat_skills = []
        for items in structured_data["skill_categories"].values():
            if isinstance(items, list):
                flat_skills.extend(str(s) for s in items if s)
        structured_data["skills"] = flat_skills

    return structured_data