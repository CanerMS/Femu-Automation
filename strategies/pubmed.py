# file: strategies/pubmed.py
# Example site-specific strategy for PubMed.
# Still doesn't work perfectly, because PubMed mostly links out to publishers.
# We could need different approaches depending on publisher websites.

from typing import Optional
from bs4 import BeautifulSoup
from .base import register_strategy
from .utils import normalize_pdf_href

PUBMED_HOST = "pubmed.ncbi.nlm.nih.gov"

@register_strategy(PUBMED_HOST)
def pubmed_full_text_link(page_url: str, soup: BeautifulSoup) -> Optional[str]:
    """Pick an external Full text link from PubMed article page.
    PubMed usually doesn't host the PDF; it links out to the publisher under a
    "Full text links" section. We return that URL so the resolver can follow
    to the publisher page, where a generic/publisher strategy can find the PDF.
    """
    # 1) Prefer the explicit full-text links container
    container = soup.select_one(".full-text-links, #full-text-links, section.full-text-links")
    if container:
        a = container.select_one("a[href]")
        if a and a.get("href"):
            return normalize_pdf_href(page_url, a["href"])

    # 2) Look for anchors marked with GA action/category indicating full text
    for a in soup.select("a[href][data-ga-action], a[href][data-ga-category]"):
        ga_action = (a.get("data-ga-action") or "").lower()
        ga_cat = (a.get("data-ga-category") or "").lower()
        if "full text" in ga_action or "fulltext" in ga_action or "full text" in ga_cat or "fulltext" in ga_cat:
            return normalize_pdf_href(page_url, a["href"])

    # 3) Fallback to any anchor whose surrounding text hints at full text
    for a in soup.select("a[href]"):
        txt = (a.get_text(strip=True) or "").lower()
        if "full text" in txt or "pdf" in txt:
            return normalize_pdf_href(page_url, a["href"])
    return None

@register_strategy(PUBMED_HOST)
def pubmed_citation_meta(page_url: str, soup: BeautifulSoup) -> Optional[str]:
    tag = soup.find("meta", attrs={"name": "citation_pdf_url", "content": True})
    if tag and tag.get("content"):
        return normalize_pdf_href(page_url, tag["content"])
    return None

@register_strategy(PUBMED_HOST)
def pubmed_fallback_strategy(page_url: str, soup: BeautifulSoup) -> Optional[str]:
    # Fallback: look for any link that looks like a PDF
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href.lower().endswith(".pdf") or "/pdf/" in href.lower():
            return normalize_pdf_href(page_url, href)
    return None

# Additional strategies can be added here as needed.