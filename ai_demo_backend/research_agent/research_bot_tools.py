import asyncio
import os
import tempfile

import httpx
from agents import function_tool
from bs4 import BeautifulSoup
from ddgs import DDGS
from docling.document_converter import DocumentConverter

from events import get_emitter

doc_converter = DocumentConverter()
_http_client: httpx.AsyncClient | None = None


async def _get_http_client() -> httpx.AsyncClient:
    global _http_client
    if _http_client is None:
        _http_client = httpx.AsyncClient(
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=30,
            follow_redirects=True,
        )
    return _http_client


async def close_http_client():
    global _http_client
    if _http_client:
        await _http_client.aclose()
        _http_client = None


def _ddg_search_sync(query: str, max_results: int = 5):
    with DDGS() as ddgs:
        return ddgs.text(query, max_results=max_results) or []


@function_tool
async def search_web(query: str) -> str:
    emitter = get_emitter()
    if emitter:
        await emitter.emit(f"Searching for '{query}'")

    results = await asyncio.to_thread(_ddg_search_sync, query, 5)

    if not results:
        if emitter:
            await emitter.emit("No search results found")
        return "No results found."

    if emitter:
        await emitter.emit(f"Found {len(results)} search results")

    out = []
    for r in results:
        title = r.get("title", "No title")
        url = r.get("href") or r.get("url") or ""
        snippet = r.get("body") or ""
        out.append(f"Title: {title}\nURL: {url}\nSnippet: {snippet}")

    return "\n\n".join(out)


def _convert_pdf_sync(path: str) -> str:
    result = doc_converter.convert(path)
    return result.document.export_to_markdown()


@function_tool
async def fetch_content(url: str) -> str:
    emitter = get_emitter()
    if emitter:
        await emitter.emit(f"Reading content from {url}")

    try:
        client = await _get_http_client()
        resp = await client.get(url)
        resp.raise_for_status()
    except Exception:
        if emitter:
            await emitter.emit(f"Failed to read {url}")
        return "Failed to fetch content."

    content_type = resp.headers.get("Content-Type", "")
    is_pdf = "pdf" in content_type.lower() or url.lower().endswith(".pdf")

    if is_pdf:
        if emitter:
            await emitter.emit("Extracting text from PDF")

        tmp = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
                f.write(resp.content)
                tmp = f.name

            text = await asyncio.to_thread(_convert_pdf_sync, tmp)
        except Exception:
            text = "Failed to extract PDF content."
        finally:
            try:
                if tmp and os.path.exists(tmp):
                    os.remove(tmp)
            except Exception:
                pass

        return text

    if emitter:
        await emitter.emit("Extracting readable text from webpage")

    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.extract()

    text = soup.get_text(separator="\n")
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    return "\n".join(lines) if lines else "No readable content found."
