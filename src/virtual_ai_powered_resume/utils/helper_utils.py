import functools
import logging
import os
from pathlib import Path
from typing import Dict, Tuple

from pypdf import PdfReader


logger = logging.getLogger(__name__)


def timed(fn):
    """Simple decorator to log execution time of a function."""
    import time

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        t0 = time.time()
        try:
            return fn(*args, **kwargs)
        finally:
            t1 = time.time()
            logger.debug("%s executed in %.3fs", fn.__name__, t1 - t0)

    return wrapper


def safe_execute(fn):
    """Decorator that catches exceptions and logs them — used for IO/LLM calls."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception as e:
            logger.exception("Exception in %s: %s", fn.__name__, e)
            # Re-raise so caller can handle if needed
            raise
    return wrapper


@safe_execute
@timed
def read_pdf_text(pdf_path: str) -> str:
    """
    Read text from a PDF file and return as a single string.
    Returns empty string if file missing or unreadable.
    """
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        logger.debug("PDF not found: %s", pdf_path)
        return ""

    text_parts = []
    reader = PdfReader(str(pdf_path))
    for page in reader.pages:
        txt = page.extract_text()
        if txt:
            text_parts.append(txt.strip())
    result = "\n".join(text_parts)
    logger.debug("Read %d characters from PDF %s", len(result), pdf_path)
    return result


@safe_execute
@timed
def read_text_file(txt_path: str) -> str:
    """Read text file content or return '' if not found."""
    txt_path = Path(txt_path)
    if not txt_path.exists():
        logger.debug("Text file not found: %s", txt_path)
        return ""
    with txt_path.open("r", encoding="utf-8") as f:
        content = f.read()
    logger.debug("Read %d characters from text file %s", len(content), txt_path)
    return content


def load_context_from_me(base_dir: str, cv_filename: str = "NileshBarge_CV.pdf", summary_filename: str = "summary.txt") -> Dict[str, str]:
    """
    Utility to load cv_text and summary_text from me/ folder relative to base_dir.
    Returns dict: {"cv_text": str, "summary": str}
    """
    ME_DIR = base_dir / "me"
    cv_path = ME_DIR / cv_filename
    summary_path = ME_DIR / summary_filename

    cv_text = read_pdf_text(str(cv_path)) if cv_path.exists() else ""
    summary_text = read_text_file(str(summary_path)) if summary_path.exists() else ""

    #print(f"#### cv_text: {cv_text}, summary_text: {summary_text}")
    return {"cv_text": cv_text, "summary": summary_text}
