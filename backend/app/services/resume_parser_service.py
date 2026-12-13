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
from langchain_groq import ChatGroq

from app.config import settings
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


def extract_text_from_pdf(file_bytes: bytes, filename: str = "resume.pdf") -> str:
    """
    Extracts structured Markdown text (preserving tables and columns) from a PDF.
    Runs Docling without OCR first for speed, falling back to OCR for scanned/image PDFs,
    and falls back to PyMuPDF if Docling fails unexpectedly.
    """
    try:
        markdown_text = _convert_with_docling(file_bytes, filename, do_ocr=False)
        non_ws_len = len("".join(markdown_text.split()))

        if non_ws_len < MIN_TEXT_CHARS_BEFORE_OCR:
            ocr_text = _convert_with_docling(file_bytes, filename, do_ocr=True)
            if len("".join(ocr_text.split())) > non_ws_len:
                return ocr_text

        return markdown_text
    except Exception as exc:
        logger.warning("Docling extraction failed (%r); falling back to PyMuPDF.", exc)
        return _extract_with_pymupdf(file_bytes)


def structure_resume_text(resume_text: str) -> dict:
    """
    Sends raw resume text to Groq and returns structured JSON
    with skills, projects, experience, and education.
    """
    llm = ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_llm_model,
        temperature=0,
    )

    prompt = RESUME_STRUCTURING_PROMPT.format(resume_text=resume_text)
    response = llm.invoke(prompt)

    raw_output = response.content.strip()

    # Strip markdown code fences if the model wraps the JSON in ```json ... ```
    if raw_output.startswith("```"):
        raw_output = raw_output.strip("`")
        if raw_output.startswith("json"):
            raw_output = raw_output[4:].strip()

    try:
        structured_data = json.loads(raw_output)
    except json.JSONDecodeError:
        raise ValueError(f"LLM did not return valid JSON. Raw output: {raw_output[:500]}")

    return structured_data