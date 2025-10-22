# file: strategies/generic.py
# Generic fallbacks used for any site not covered by a specific strategy
# These strategies attempt to find PDF links using common patterns
from typing import Optional
from bs4 import BeautifulSoup
from .base import register_strategy, Strategy
from .utils import normalize_pdf_href

@register_strategy("generic")
def formats_menu_strategy(page_url: str, soup: BeautifulSoup) -> Optional[str]:
    link = soup.select_one(".format-menu a[href*='/pdf/']")
    if link and link.get("href"):
        return normalize_pdf_href(page_url, link["href"])
    return None

@register_strategy("generic")
def citation_meta_strategy(page_url: str, soup: BeautifulSoup) -> Optional[str]:
    tag = soup.find("meta", attrs={"name": "citation_pdf_url", "content": True})
    if tag and tag.get("content"):
        return normalize_pdf_href(page_url, tag["content"])
    return None

@register_strategy("generic")
def anchor_pdf_strategy(page_url: str, soup: BeautifulSoup) -> Optional[str]:
    for a in soup.find_all("a", href=True):
        text = (a.get_text() or "").strip().lower()
        href = a["href"]
        if "pdf" in text or "/pdf" in href.lower() or href.lower().endswith(".pdf"):
            return normalize_pdf_href(page_url, href)
    return None
