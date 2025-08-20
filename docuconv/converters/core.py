import io
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Tuple

from reportlab.pdfgen import canvas

# Optional imports used in fallback extraction
try:  # python-docx
    import docx  # type: ignore
except Exception:  # pragma: no cover
    docx = None  # type: ignore
try:  # python-pptx
    from pptx import Presentation  # type: ignore
except Exception:  # pragma: no cover
    Presentation = None  # type: ignore
try:  # openpyxl
    import openpyxl  # type: ignore
except Exception:  # pragma: no cover
    openpyxl = None  # type: ignore

try:
    import pypandoc  # type: ignore
    try:
        _PANDOC_AVAILABLE = bool(pypandoc.get_pandoc_version())
    except (OSError, RuntimeError):  # raised if pandoc binary missing
        _PANDOC_AVAILABLE = False
except Exception:  # pragma: no cover
    pypandoc = None  # type: ignore
    _PANDOC_AVAILABLE = False

SUPPORTED_EXTS = {".docx", ".txt", ".md", ".rtf", ".xlsx", ".pptx", ".odt", ".ods", ".odp"}
MAX_FILES = 5
MAX_TOTAL_BYTES = 10 * 1024 * 1024  # 10 MB

class FileValidationError(Exception):
    pass

class BatchConversionError(Exception):
    pass

@dataclass
class ConversionResult:
    source_name: str
    pdf_bytes: bytes
    error: str | None = None


def _validate_batch(files: Iterable[Tuple[str, bytes]]):
    files = list(files)
    if not files:
        raise FileValidationError("No files provided")
    if len(files) > MAX_FILES:
        raise FileValidationError(f"Too many files (max {MAX_FILES})")
    total = sum(len(b) for _, b in files)
    if total > MAX_TOTAL_BYTES:
        raise FileValidationError("Total size exceeds 10MB limit")
    for name, _ in files:
        ext = Path(name).suffix.lower()
        if ext not in SUPPORTED_EXTS:
            raise FileValidationError(f"Unsupported extension: {ext}")
    return files


def _simple_text_to_pdf(text: str) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(595, 842))  # A4
    width, height = 595, 842
    y = height - 50
    for line in text.splitlines() or [""]:
        if y < 50:
            c.showPage()
            y = height - 50
        c.drawString(40, y, line[:120])
        y -= 14
    c.save()
    return buf.getvalue()


def _rtf_to_text(raw: bytes) -> str:
    try:
        text = raw.decode('utf-8', errors='replace')
    except Exception:
        text = raw.decode('latin-1', errors='replace')
    # crude stripping of control sequences
    import re as _re
    text = _re.sub(r"\\'[0-9a-fA-F]{2}", "", text)
    text = _re.sub(r"\\[a-zA-Z]+-?\d* ?", "", text)
    return text.replace('{', '').replace('}', '')


def _extract_docx(data: bytes) -> str:
    if docx is None:  # type: ignore
        return '(python-docx not installed)'
    document = docx.Document(io.BytesIO(data))  # type: ignore
    return '\n'.join(p.text for p in document.paragraphs)


def _extract_pptx(data: bytes) -> str:
    if Presentation is None:  # type: ignore
        return '(python-pptx not installed)'
    prs = Presentation(io.BytesIO(data))  # type: ignore
    lines: list[str] = []
    for slide in prs.slides:  # type: ignore
        for shape in slide.shapes:  # type: ignore
            if hasattr(shape, 'text') and shape.text:
                lines.append(shape.text)
        lines.append("")
    return '\n'.join(lines)


def _extract_xlsx(data: bytes) -> str:
    if openpyxl is None:  # type: ignore
        return '(openpyxl not installed)'
    wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)  # type: ignore
    out: list[str] = []
    for ws in wb.worksheets:  # type: ignore
        out.append(f"### Sheet: {ws.title}")
        for row in ws.iter_rows(values_only=True):  # type: ignore
            if any(cell is not None for cell in row):
                out.append('\t'.join('' if c is None else str(c) for c in row))
        out.append("")
    return '\n'.join(out)


def _convert_single(name: str, data: bytes) -> ConversionResult:
    ext = Path(name).suffix.lower()
    try:
        if '_PANDOC_AVAILABLE' in globals() and globals().get('_PANDOC_AVAILABLE') and pypandoc is not None:  # type: ignore
            with tempfile.TemporaryDirectory() as td:
                src_path = Path(td) / name
                src_path.write_bytes(data)
                out_path = src_path.with_suffix('.pdf')
                if ext in {'.txt', '.md', '.rtf'}:
                    pypandoc.convert_file(str(src_path), 'pdf', outputfile=str(out_path))  # type: ignore[attr-defined]
                    return ConversionResult(source_name=name, pdf_bytes=out_path.read_bytes())
                else:
                    try:
                        md = pypandoc.convert_file(str(src_path), 'md')  # type: ignore[attr-defined]
                    except Exception as ce:
                        return ConversionResult(source_name=name, pdf_bytes=b"", error=f"Pandoc conversion failed: {ce}")
                    return ConversionResult(source_name=name, pdf_bytes=_simple_text_to_pdf(md))
        # Fallback (no pandoc or not convertible directly to pdf)
        if ext in {'.txt', '.md'}:
            text = data.decode('utf-8', errors='replace')
        elif ext == '.rtf':
            text = _rtf_to_text(data)
        elif ext == '.docx':
            text = _extract_docx(data)
        elif ext == '.pptx':
            text = _extract_pptx(data)
        elif ext == '.xlsx':
            text = _extract_xlsx(data)
        else:
            return ConversionResult(source_name=name, pdf_bytes=b"", error="Pandoc not installed; install pandoc for this format.")
        return ConversionResult(source_name=name, pdf_bytes=_simple_text_to_pdf(text))
    except Exception as e:
        if 'pandoc' in str(e).lower():
            return ConversionResult(source_name=name, pdf_bytes=b"", error="Pandoc not installed; install from https://pandoc.org")
        return ConversionResult(source_name=name, pdf_bytes=b"", error=str(e))


def convert_to_pdf(files: Iterable[Tuple[str, bytes]]) -> List[ConversionResult]:
    try:
        files = _validate_batch(files)
    except Exception as e:
        raise BatchConversionError(str(e)) from e

    results: List[ConversionResult] = []
    for name, data in files:
        results.append(_convert_single(name, data))
    return results


