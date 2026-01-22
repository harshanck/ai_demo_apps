import os
import json
from pathlib import Path
from typing import Union, List, Tuple
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from docling.datamodel.document import DocumentStream
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
    PictureDescriptionApiOptions,
)
from docling.datamodel.accelerator_options import AcceleratorOptions, AcceleratorDevice
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.backend.docling_parse_v2_backend import DoclingParseV2DocumentBackend

load_dotenv()

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "150"))
MAX_PAGES = int(os.getenv("MAX_PAGES", "50"))
MAX_CHARS = int(os.getenv("MAX_CHARS", "20000"))
MAX_FILE_MB = float(os.getenv("MAX_FILE_MB", "5"))


def _chunk_text(txt: str, chunk_size: int, overlap: int) -> List[str]:
    words, res, cur, cur_len = txt.split(), [], [], 0
    for w in words:
        cur.append(w)
        cur_len += len(w) + 1
        if cur_len >= chunk_size:
            s = " ".join(cur)
            res.append(s)
            if overlap > 0:
                keep, l1 = [], 0
                for ww in reversed(cur):
                    keep.append(ww)
                    l1 += len(ww) + 1
                    if l1 >= overlap:
                        break
                cur = list(reversed(keep))
                cur_len = sum(len(x) + 1 for x in cur)
            else:
                cur, cur_len = [], 0
    if cur:
        res.append(" ".join(cur))
    return res


def get_picture_description_options():
    api_key = os.environ.get("OPENAI_API_KEY", "")
    model = "gpt-5-mini"
    return PictureDescriptionApiOptions(
        url="https://api.openai.com/v1/chat/completions",
        prompt="Describe this image in sentences in a single paragraph.",
        params=dict(model=model),
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=60,
    )


def _validate_pdf_limits(source: Union[Path, str]):
    p = Path(source)
    if not p.exists():
        raise ValueError("PDF file not found")
    size_mb = p.stat().st_size / (1024 * 1024)
    if size_mb > MAX_FILE_MB:
        raise ValueError(
            f"PDF too large ({size_mb:.2f} MB), max allowed {MAX_FILE_MB} MB."
        )
    with p.open("rb") as f:
        reader = PdfReader(f)
        page_count = len(reader.pages)
        if page_count > MAX_PAGES:
            raise ValueError(f"PDF has {page_count} pages; max allowed is {MAX_PAGES}")


def _docling_pages(source: Union[Path, str, DocumentStream]) -> List[Tuple[int, str]]:
    _validate_pdf_limits(source)
    accelerator = AcceleratorOptions(num_threads=4, device=AcceleratorDevice.CPU)
    pdf_opts = PdfPipelineOptions(
        do_ocr=False,
        do_table_structure=False,
        picture_description_options=get_picture_description_options(),
    )
    pdf_opts.accelerator_options = accelerator
    converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(
                pipeline_options=pdf_opts,
                backend=DoclingParseV2DocumentBackend,
            )
        }
    )
    doc = converter.convert(source).document
    marker = "<<<PAGE_BREAK>>>"
    md = doc.export_to_markdown(page_break_placeholder=marker)
    parts = [p.strip() for p in md.split(marker)]
    pages: List[Tuple[int, str]] = []
    used_chars = 0
    for i, part in enumerate(parts, start=1):
        if i > MAX_PAGES:
            break
        if not part:
            continue
        remain = MAX_CHARS - used_chars
        if remain <= 0:
            break
        trimmed = part[:remain]
        if not trimmed:
            break
        pages.append((i, trimmed))
        used_chars += len(trimmed)
    return pages


def extract_pdf_chunks(
    source: Union[str, Path], chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP
):
    source = Path(source) if not isinstance(source, Path) else source

    pages = [text for _, text in _docling_pages(source)]

    chunks = []
    total_used = 0

    for pi, text in enumerate(pages, start=1):
        base = 0
        for c in _chunk_text(text, chunk_size, overlap):
            if total_used >= MAX_CHARS:
                return chunks

            idx = text.find(c, base)
            if idx < 0:
                idx = base

            chunks.append(
                {"page": pi, "start_char": idx, "end_char": idx + len(c), "text": c}
            )
            total_used += len(c)
            base = idx + len(c)
    return chunks


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python pdf_extractor.py <pdf_file>")
        raise SystemExit(1)
    path = sys.argv[1]
    result = extract_pdf_chunks(path)
    out_file = "kb_chatbot/pdf_chunks.txt"
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(json.dumps(result, indent=2, ensure_ascii=False))
    print(f"\nTotal chunks: {len(result)} (saved full output to {out_file})")
