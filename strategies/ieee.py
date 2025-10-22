# file: ieee.py
# Strategies specific to IEEE Xplore.
# works for ieeexplore.ieee.org

from typing import Optional
from urllib.parse import urljoin
import re
from bs4 import BeautifulSoup
from .base import register_strategy

IEEE_HOST = "ieeexplore.ieee.org"

@register_strategy(IEEE_HOST)
def ieee_citation_meta(page_url: str, soup: BeautifulSoup) -> Optional[str]:
    # Try standard citation meta if present
    tag = soup.find("meta", attrs={"name": "citation_pdf_url", "content": True})
    if tag and tag.get("content"):
        return urljoin(page_url, tag["content"])
    return None

@register_strategy(IEEE_HOST)
def ieee_download_button(page_url: str, soup: BeautifulSoup) -> Optional[str]:
    # Heuristics: "PDF" button or stamp URLs commonly used by IEEE Xplore
    for a in soup.select("a[href]"):
        txt = (a.get_text() or "").strip().lower()
        href = a["href"].lower()
        if (
            "pdf" in txt
            or "pdf" in href
            or "/stamp/stamp.jsp" in href
        ):
            return urljoin(page_url, a["href"])
    return None

@register_strategy(IEEE_HOST)
def ieee_fallback_from_url(page_url: str, soup: BeautifulSoup) -> Optional[str]:
    """Fallback: derive a direct PDF URL using the arnumber from the page URL.
    Many IEEE pages are rendered client-side, so the static HTML may not contain
    any PDF anchors. However, the document ID is present in URLs like:
      https://ieeexplore.ieee.org/document/8826541
    For such cases, construct the well-known direct PDF endpoint which typically
    serves application/pdf:
      https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber=<ID>
    """
    m = re.search(r"/document/(\d+)", page_url)
    if not m:
        return None
    arnumber = m.group(1)
    # Prefer getPDF.jsp which usually returns the PDF directly. If that fails at
    # runtime, the downloader will fall back to browser navigation.
    return f"https://{IEEE_HOST}/stampPDF/getPDF.jsp?tp=&arnumber={arnumber}"
