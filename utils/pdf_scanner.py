"""Universal Multi-Layer PDF & Document Scanner for HireSense AI.

Self-contained extraction pipeline:
  1. Primary Engine: PyMuPDF (pymupdf) with layout-aware sort=True & multi-column reading order.
  2. Secondary Engine: pdfplumber for low-density text & structured tables.
  3. Tertiary Engine: pypdf standard extractor fallback.
  4. OCR Engine: PyMuPDF page pixmap (200 DPI) + pytesseract for scanned image PDFs,
     safely wrapped so missing Tesseract binaries degrade gracefully without crashing.
  5. DOCX & TXT Support: python-docx (paragraphs + tables) and multi-encoding TXT decoder.
  6. Text Normalization: Ligature replacement, Unicode NFKC folding, and contact extraction.
"""

from __future__ import annotations

import io
import os
import re
import shutil
import unicodedata
from typing import Any, BinaryIO, Dict, List, Optional, Tuple


EMAIL_REGEX = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,7}\b")
PHONE_REGEX = re.compile(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b")
LINKEDIN_REGEX = re.compile(
    r"(?:https?:\/\/)?(?:www\.)?linkedin\.com\/(?:in|pub)\/[a-zA-Z0-9_-]+",
    re.IGNORECASE,
)
GITHUB_REGEX = re.compile(
    r"(?:https?:\/\/)?(?:www\.)?github\.com\/[a-zA-Z0-9_-]+",
    re.IGNORECASE,
)

LIGATURE_MAP = {
    "\ufb00": "ff",
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\ufb03": "ffi",
    "\ufb04": "ffl",
    "\ufb05": "ft",
    "\ufb06": "st",
    "\u00a0": " ",
    "\u200b": "",
    "\u200c": "",
    "\u200d": "",
    "\ufeff": "",
    "\u2018": "'",
    "\u2019": "'",
    "\u201c": '"',
    "\u201d": '"',
    "\u2013": "-",
    "\u2014": "-",
    "\u2212": "-",
}

BULLET_CHARS_REGEX = re.compile(
    r"[\u2022\u2023\u25E6\u2043\u2219\u25CF\u25CB\u25AA\u25AB\u25A0\uf0b7\uf0a7\u27a2\u27a4\u2713\u2714]+"
)


def sanitize_filename_to_name(filename: str) -> str:
    """Fallback candidate name derived from uploaded filename."""
    base = os.path.splitext(os.path.basename(filename))[0]
    spaced = re.sub(r"[-_.]+", " ", base)
    cleaned = re.sub(
        r"(?i)\b(resume|cv|curriculum\s*vitae|profile|final|updated|v\d+|\d{4})\b",
        "",
        spaced,
    ).strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    if cleaned and len(cleaned) >= 2:
        return cleaned.title()
    return spaced.strip().title() or "Candidate"


def extract_candidate_name_heuristic(text: str, fallback_name: str) -> str:
    """Extracts candidate name from the top lines of resume text."""
    if not text or not text.strip():
        return fallback_name

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    header_blacklist = {
        "resume",
        "curriculum vitae",
        "cv",
        "summary",
        "professional summary",
        "experience",
        "work experience",
        "education",
        "skills",
        "contact",
        "contact info",
        "personal information",
        "profile",
        "objective",
    }

    for line in lines[:8]:
        clean_line = line.strip()
        lower_line = clean_line.lower()
        if lower_line in header_blacklist:
            continue
        if EMAIL_REGEX.search(clean_line) or PHONE_REGEX.search(clean_line):
            continue
        if "http" in lower_line or "www." in lower_line or ".com" in lower_line:
            continue
        words = clean_line.split()
        if 2 <= len(words) <= 4 and all(re.match(r"^[A-Za-z\.'-]+$", w) for w in words):
            return clean_line.title()

    return fallback_name


def normalize_extracted_text(text: str) -> str:
    """Normalizes ligatures, stylized Unicode glyphs, bullets, and whitespace."""
    if not text:
        return ""

    for src_char, dst_char in LIGATURE_MAP.items():
        text = text.replace(src_char, dst_char)

    text = unicodedata.normalize("NFKC", text)
    text = BULLET_CHARS_REGEX.sub(" - ", text)

    cleaned_lines: List[str] = []
    for raw_line in text.splitlines():
        line = re.sub(r"[ \t]+", " ", raw_line).strip()
        cleaned_lines.append(line)

    normalized = "\n".join(cleaned_lines)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized).strip()
    return normalized


def _readable_char_count(text: str) -> int:
    if not text:
        return 0
    return len(re.findall(r"[A-Za-z0-9]", text))


def _read_stream_bytes(file_source: BinaryIO | bytes) -> bytes:
    if isinstance(file_source, (bytes, bytearray)):
        return bytes(file_source)
    if hasattr(file_source, "seek"):
        try:
            file_source.seek(0)
        except Exception:
            pass
    data = file_source.read()
    if hasattr(file_source, "seek"):
        try:
            file_source.seek(0)
        except Exception:
            pass
    return data if isinstance(data, (bytes, bytearray)) else bytes(data)


def _sort_blocks_layout_aware(
    blocks: List[Tuple[Any, ...]],
    page_width: float,
) -> str:
    """Orders PyMuPDF blocks across both single-column and multi-column layouts."""
    text_blocks = [
        b for b in blocks
        if len(b) >= 7 and b[6] == 0 and str(b[4]).strip()
    ]
    if not text_blocks:
        return ""

    mid_x = page_width * 0.50 if page_width > 0 else 300.0
    left_blocks, right_blocks, wide_blocks = [], [], []

    for b in text_blocks:
        x0, y0, x1, y1, txt = float(b[0]), float(b[1]), float(b[2]), float(b[3]), str(b[4]).strip()
        width = x1 - x0
        if page_width > 0 and width > page_width * 0.62:
            wide_blocks.append((x0, y0, x1, y1, txt))
        elif x1 <= mid_x + page_width * 0.06:
            left_blocks.append((x0, y0, x1, y1, txt))
        elif x0 >= mid_x - page_width * 0.06:
            right_blocks.append((x0, y0, x1, y1, txt))
        else:
            wide_blocks.append((x0, y0, x1, y1, txt))

    is_two_column = False
    if len(left_blocks) >= 2 and len(right_blocks) >= 2:
        left_min_y = min(b[1] for b in left_blocks)
        left_max_y = max(b[3] for b in left_blocks)
        right_min_y = min(b[1] for b in right_blocks)
        right_max_y = max(b[3] for b in right_blocks)
        if min(left_max_y, right_max_y) - max(left_min_y, right_min_y) > 40:
            is_two_column = True

    if is_two_column:
        col_top_y = min(min(b[1] for b in left_blocks), min(b[1] for b in right_blocks))
        top_wide = sorted([b for b in wide_blocks if b[1] <= col_top_y + 15], key=lambda b: (b[1], b[0]))
        bottom_wide = sorted([b for b in wide_blocks if b[1] > col_top_y + 15], key=lambda b: (b[1], b[0]))
        ordered = (
            top_wide
            + sorted(left_blocks, key=lambda b: (b[1], b[0]))
            + sorted(right_blocks, key=lambda b: (b[1], b[0]))
            + bottom_wide
        )
        return "\n\n".join(b[4] for b in ordered)

    sorted_all = sorted(
        [(float(b[0]), float(b[1]), float(b[2]), float(b[3]), str(b[4]).strip()) for b in text_blocks],
        key=lambda b: (round(b[1] / 6.0) * 6.0, b[0]),
    )
    return "\n\n".join(b[4] for b in sorted_all)


def _extract_pdf_with_pymupdf(raw_bytes: bytes) -> Tuple[str, int, Optional[str]]:
    """Layer 1: Layout-aware PyMuPDF extraction."""
    try:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
    except ImportError:
        return "", 0, "PyMuPDF unavailable"

    try:
        doc = fitz.open(stream=raw_bytes, filetype="pdf")
    except Exception as exc:
        return "", 0, f"PyMuPDF open error: {exc}"

    try:
        if getattr(doc, "needs_pass", False):
            doc.close()
            return "", 0, "ENCRYPTED_PDF"

        page_count = len(doc)
        if page_count == 0:
            doc.close()
            return "", 0, "EMPTY_PAGES"

        pages_text: List[str] = []
        for page in doc:
            try:
                blocks = page.get_text("blocks")
                ordered = _sort_blocks_layout_aware(blocks, page_width=float(page.rect.width))
                sorted_txt = page.get_text("text", sort=True) or ""
                if _readable_char_count(sorted_txt) > _readable_char_count(ordered) + 30:
                    ordered = sorted_txt
                pages_text.append(ordered)
            except Exception:
                try:
                    pages_text.append(page.get_text("text", sort=True) or "")
                except Exception:
                    pages_text.append("")

        doc.close()
        return "\n\n".join(pages_text).strip(), page_count, None
    except Exception as exc:
        try:
            doc.close()
        except Exception:
            pass
        return "", 0, f"PyMuPDF parse error: {exc}"


def _extract_pdf_with_pdfplumber(raw_bytes: bytes) -> Tuple[str, int, Optional[str]]:
    """Layer 2: pdfplumber text + structured table fallback."""
    try:
        import pdfplumber
    except ImportError:
        return "", 0, "pdfplumber unavailable"

    try:
        pages_text: List[str] = []
        with pdfplumber.open(io.BytesIO(raw_bytes)) as pdf:
            page_count = len(pdf.pages)
            for page in pdf.pages:
                parts: List[str] = []
                try:
                    txt = page.extract_text(layout=True) or page.extract_text() or ""
                    if txt.strip():
                        parts.append(txt.strip())
                except Exception:
                    pass
                try:
                    tables = page.extract_tables() or []
                    for tbl in tables:
                        for row in tbl:
                            cells = [str(c).strip() for c in row if c and str(c).strip()]
                            if cells:
                                parts.append(" | ".join(cells))
                except Exception:
                    pass
                pages_text.append("\n".join(parts))
        return "\n\n".join(pages_text).strip(), page_count, None
    except Exception as exc:
        return "", 0, f"pdfplumber error: {exc}"


def _extract_pdf_with_pypdf(raw_bytes: bytes) -> Tuple[str, int, Optional[str]]:
    """Layer 3: pypdf fallback."""
    try:
        import pypdf
    except ImportError:
        return "", 0, "pypdf unavailable"

    try:
        reader = pypdf.PdfReader(io.BytesIO(raw_bytes))
        if getattr(reader, "is_encrypted", False):
            return "", len(reader.pages), "ENCRYPTED_PDF"
        page_count = len(reader.pages)
        pages = []
        for page in reader.pages:
            try:
                pages.append(page.extract_text() or "")
            except Exception:
                pages.append("")
        return "\n\n".join(pages).strip(), page_count, None
    except Exception as exc:
        return "", 0, f"pypdf error: {exc}"


def _extract_pdf_with_ocr(raw_bytes: bytes) -> Tuple[str, Optional[str]]:
    """Layer 4: OCR fallback via PyMuPDF 200 DPI pixmap + pytesseract."""
    try:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
        from PIL import Image
        import pytesseract
    except ImportError as exc:
        return "", f"OCR dependencies unavailable: {exc}"

    if shutil.which("tesseract") is None:
        win_default = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        if os.path.exists(win_default):
            pytesseract.pytesseract.tesseract_cmd = win_default
        else:
            return "", "Tesseract OCR binary is not installed in this runtime"

    try:
        doc = fitz.open(stream=raw_bytes, filetype="pdf")
        ocr_pages: List[str] = []
        for idx in range(min(len(doc), 8)):
            pix = doc[idx].get_pixmap(dpi=200)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            txt = pytesseract.image_to_string(img) or ""
            if txt.strip():
                ocr_pages.append(txt.strip())
        doc.close()
        return "\n\n".join(ocr_pages).strip(), None
    except Exception as exc:
        return "", f"OCR skipped safely: {exc}"


def _extract_docx_bytes(raw_bytes: bytes) -> Tuple[str, int, Optional[str]]:
    """Extracts paragraphs and tables from .docx resumes."""
    try:
        import docx
    except ImportError:
        return "", 0, "python-docx is not installed."

    try:
        document = docx.Document(io.BytesIO(raw_bytes))
        chunks: List[str] = []
        seen: set[str] = set()

        for para in document.paragraphs:
            txt = para.text.strip()
            if txt and txt not in seen:
                chunks.append(txt)
                seen.add(txt)

        for table in document.tables:
            for row in table.rows:
                vals: List[str] = []
                for cell in row.cells:
                    c_txt = cell.text.strip()
                    if c_txt and c_txt not in vals:
                        vals.append(c_txt)
                joined = " | ".join(vals).strip()
                if joined and joined not in seen:
                    chunks.append(joined)
                    seen.add(joined)

        full_text = "\n".join(chunks).strip()
        estimated_pages = max(1, (len(full_text) // 2500) + 1) if full_text else 1
        return full_text, estimated_pages, None
    except Exception as exc:
        return "", 0, f"Failed to parse DOCX document: {exc}"


def _extract_txt_bytes(raw_bytes: bytes) -> Tuple[str, int, Optional[str]]:
    for enc in ("utf-8", "utf-8-sig", "cp1252", "latin-1"):
        try:
            text = raw_bytes.decode(enc)
            pages = max(1, (len(text) // 2500) + 1) if text.strip() else 1
            return text.strip(), pages, None
        except UnicodeDecodeError:
            continue
    return raw_bytes.decode("utf-8", errors="replace").strip(), 1, None


def extract_resume_document(
    file_source: BinaryIO | bytes,
    filename: str = "Uploaded_Resume.pdf",
) -> Dict[str, Any]:
    """Universal document scanner supporting PDF (PyMuPDF, pdfplumber, pypdf, OCR), DOCX, and TXT."""
    fallback_name = sanitize_filename_to_name(filename)
    ext = os.path.splitext(filename)[1].lower()

    result: Dict[str, Any] = {
        "filename": filename,
        "file_type": ext.lstrip(".").upper() or "PDF",
        "candidate_name": fallback_name,
        "text": "",
        "page_count": 0,
        "char_count": 0,
        "email": None,
        "phone": None,
        "linkedin": None,
        "github": None,
        "extraction_method": "None",
        "ocr_attempted": False,
        "ocr_note": None,
        "is_valid": False,
        "is_scanned_or_empty": False,
        "error": None,
    }

    try:
        raw_bytes = _read_stream_bytes(file_source)
        if not raw_bytes:
            result["is_scanned_or_empty"] = True
            result["error"] = f"The uploaded file '{filename}' contains 0 bytes."
            return result

        extracted_text = ""
        page_count = 0

        if ext == ".docx":
            txt, pg, err = _extract_docx_bytes(raw_bytes)
            if err:
                result["error"] = err
                return result
            extracted_text = txt
            page_count = pg
            result["extraction_method"] = "python-docx (Paragraphs & Tables)"

        elif ext == ".txt":
            txt, pg, err = _extract_txt_bytes(raw_bytes)
            if err:
                result["error"] = err
                return result
            extracted_text = txt
            page_count = pg
            result["extraction_method"] = "Plain Text Decoder"

        elif ext in (".pdf", ""):
            fitz_txt, fitz_pages, fitz_err = _extract_pdf_with_pymupdf(raw_bytes)
            if fitz_err == "ENCRYPTED_PDF":
                result["error"] = f"The PDF '{filename}' is password-protected. Please upload an unencrypted document."
                return result
            if fitz_err == "EMPTY_PAGES":
                result["is_scanned_or_empty"] = True
                result["error"] = f"The PDF '{filename}' contains 0 pages."
                return result

            page_count = fitz_pages
            best_text = fitz_txt
            method = "PyMuPDF Layout-Aware"

            if len(best_text.strip()) < 50 or _readable_char_count(best_text) < 40:
                plumber_txt, plumber_pages, _ = _extract_pdf_with_pdfplumber(raw_bytes)
                if plumber_pages > 0:
                    page_count = max(page_count, plumber_pages)
                if _readable_char_count(plumber_txt) > _readable_char_count(best_text):
                    best_text = plumber_txt
                    method = "pdfplumber Table & Layout Fallback"

            if len(best_text.strip()) < 50 or _readable_char_count(best_text) < 40:
                pypdf_txt, pypdf_pages, pypdf_err = _extract_pdf_with_pypdf(raw_bytes)
                if pypdf_err == "ENCRYPTED_PDF":
                    result["error"] = f"The PDF '{filename}' is password-protected."
                    return result
                if pypdf_pages > 0:
                    page_count = max(page_count, pypdf_pages)
                if _readable_char_count(pypdf_txt) > _readable_char_count(best_text):
                    best_text = pypdf_txt
                    method = "pypdf Fallback"

            if len(best_text.strip()) < 50 and page_count > 0:
                result["ocr_attempted"] = True
                ocr_txt, ocr_note = _extract_pdf_with_ocr(raw_bytes)
                result["ocr_note"] = ocr_note
                if _readable_char_count(ocr_txt) > _readable_char_count(best_text):
                    best_text = ocr_txt
                    method = "PyMuPDF + Tesseract OCR (200 DPI)"

            extracted_text = best_text
            result["extraction_method"] = method

        else:
            result["error"] = f"Unsupported file type '{ext}'. Upload a PDF, DOCX, or TXT file."
            return result

        normalized = normalize_extracted_text(extracted_text)
        result["text"] = normalized
        result["page_count"] = page_count
        result["char_count"] = len(normalized)

        if len(normalized.strip()) < 30:
            result["is_scanned_or_empty"] = True
            ocr_hint = f" ({result['ocr_note']})" if result.get("ocr_note") else ""
            result["error"] = (
                f"No extractable text found in '{filename}'. "
                f"The document appears to be an empty or scanned image PDF{ocr_hint}."
            )
            return result

        result["is_valid"] = True
        result["candidate_name"] = extract_candidate_name_heuristic(normalized, fallback_name)

        emails = EMAIL_REGEX.findall(normalized)
        if emails:
            result["email"] = emails[0]

        phones = PHONE_REGEX.findall(normalized)
        if phones:
            result["phone"] = phones[0]

        li = LINKEDIN_REGEX.search(normalized)
        if li:
            result["linkedin"] = li.group(0)

        gh = GITHUB_REGEX.search(normalized)
        if gh:
            result["github"] = gh.group(0)

        return result

    except Exception as exc:
        result["error"] = f"Failed to scan '{filename}': {exc}"
        return result
