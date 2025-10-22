# file: strategies/pmc.py
# Example site-specific strategy for PMC.
# works for pmc.ncbi.nlm.nih.gov

from typing import Optional
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from .base import register_strategy, Strategy

PMC_HOST = "pmc.ncbi.nlm.nih.gov"

@register_strategy(PMC_HOST)
def pmc_citation_meta(page_url: str, soup: BeautifulSoup) -> Optional[str]:
    """
    Extracts the PDF URL from the citation meta tag in a PMC article page.

    Args:
        page_url (str): The URL of the current page.
        soup (BeautifulSoup): Parsed HTML of the page.

    Returns:
        Optional[str]: The absolute URL to the PDF if found, otherwise None.
    """
    tag = soup.find("meta", attrs={"name": "citation_pdf_url", "content": True})
    if tag and tag.get("content"):
        return urljoin(page_url, tag["content"])
    return None

@register_strategy(PMC_HOST)
def pmc_download_button(page_url: str, soup: BeautifulSoup) -> Optional[str]:
    # Common PMC download anchors
    for a in soup.select("a[href]"):
        txt = (a.get_text() or "").strip().lower()
        href = a["href"].lower()
        if "pdf" in txt or "/pdf/" in href or href.endswith(".pdf"):
            return urljoin(page_url, a["href"])
    return None
