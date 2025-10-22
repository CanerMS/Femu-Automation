# file: strategies/arxiv.py
# works for arxiv.org
from typing import Optional
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from .base import register_strategy
from .utils import ensure_pdf_suffix, normalize_pdf_href

ARXIV_HOST = "arxiv.org"

@register_strategy(ARXIV_HOST)
def arxiv_pdf_link(page_url: str, soup: BeautifulSoup) -> Optional[str]:
    tag = soup.find("meta", attrs={"name": "citation_pdf_url", "content": True})
    if tag and tag.get("content"):
        return ensure_pdf_suffix(urljoin(page_url, tag["content"]))
    # Fallback: derive PDF from /abs/ URL
    if "/abs/" in page_url:
        base = page_url.split("#", 1)[0].split("?", 1)[0]
        return ensure_pdf_suffix(base.replace("/abs/", "/pdf/"))
    return None

@register_strategy(ARXIV_HOST)
def arxiv_download_button(page_url: str, soup: BeautifulSoup) -> Optional[str]:
    for a in soup.select("a[href]"):
        txt = (a.get_text() or "").strip().lower()
        href = a.get("href", "")
        href_l = href.lower()
        if "pdf" in txt or "/pdf/" in href_l or href_l.endswith(".pdf"):
            return normalize_pdf_href(page_url, href)
    return None
