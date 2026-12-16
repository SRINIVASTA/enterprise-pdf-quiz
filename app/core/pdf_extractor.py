from typing import List
import fitz  # PyMuPDF
from app.config import PAGES_PER_CHUNK, PAGE_OVERLAP

def extract_overlapping_chunks(pdf_bytes: bytes) -> List[str]:
    """
    Extracts text page-by-page and groups it into overlapping chunks.
    This prevents questions split across page breaks (e.g., Q5 on Page 1, Answer on Page 2)
    from losing their options or answers.
    """
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    total_pages = len(doc)
    page_texts = []

    for page_num in range(total_pages):
        text = doc[page_num].get_text("text")
        page_texts.append(f"--- PAGE {page_num + 1} ---\n{text}")

    chunks = []
    step = max(1, PAGES_PER_CHUNK - PAGE_OVERLAP)

    for start in range(0, total_pages, step):
        end = min(start + PAGES_PER_CHUNK, total_pages)
        chunk_text = "\n\n".join(page_texts[start:end])
        chunks.append(chunk_text)
        if end == total_pages:
            break

    return chunks
