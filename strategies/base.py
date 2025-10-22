# file: strategies/base.py
# Orchestrator + registry for strategies.
from __future__ import annotations
from typing import Callable, Optional, Dict, List
from urllib.parse import urlparse, urlsplit
from bs4 import BeautifulSoup

SITE_LABELS = {
    "arxiv.org": "arXiv",
    "ieeexplore.ieee.org": "IEEE Xplore",
    "nature.com": "Nature",
    "www.nature.com": "Nature",
    "pubmed.ncbi.nlm.nih.gov": "PubMed",
    "pmc.ncbi.nlm.nih.gov": "PMC",
    "biorxiv.org": "bioRxiv",
    "medrxiv.org": "medRxiv",
    "sciencedirect.com": "ScienceDirect",
    "www.sciencedirect.com": "ScienceDirect",
    "link.springer.com": "SpringerLink", # works with open-full access papers
    "www.link.springer.com": "SpringerLink",
    "dl.acm.org": "ACM Digital Library",
    "www.dl.acm.org": "ACM Digital Library",
    "jstor.org": "JSTOR",
    "www.jstor.org": "JSTOR",
    "scopus.com": "Scopus",
    "www.scopus.com": "Scopus",
    "researchgate.net": "ResearchGate",
    "www.researchgate.net": "ResearchGate",
    "academia.edu": "Academia.edu",
    "www.academia.edu": "Academia.edu",
    "www.taylorfrancis.com": "Taylor & Francis Online",
    "taylorfrancis.com": "Taylor & Francis Online",
    "wiley.com": "Wiley Online Library",
    "onlinelibrary.wiley.com": "Wiley Online Library",
    "www.wiley.com": "Wiley Online Library",
}

def site_label_from_url(url: str) -> str:
    "Get a human-friendly site label from a URL."
    host = (urlsplit(url).netloc or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return SITE_LABELS.get(host, host or "unknown")

Strategy = Callable[[str, BeautifulSoup], Optional[str]]
_registry: Dict[str, List[Strategy]] = {}  # key: host pattern or "generic"

# Lazy load guard
_strategies_loaded = False

def register_strategy(host_pattern: str):
    def _decorator(func: Strategy) -> Strategy:
        _registry.setdefault(host_pattern.lower(), []).append(func)
        return func
    return _decorator

def _strategies_for_host(host: str) -> List[Strategy]:
    host = (host or "").lower()
    ordered: List[Strategy] = []
    # Exact host match first
    ordered += _registry.get(host, [])
    # Suffix matches (e.g., ".ncbi.nlm.nih.gov")
    for pattern, funcs in _registry.items():
        if pattern.startswith(".") and (host.endswith(pattern) or host == pattern[1:]):
            ordered += funcs
    return ordered


def _ensure_strategies_loaded() -> None:
    global _strategies_loaded
    if _strategies_loaded:
        return
    # Import sibling modules for side-effect registration
    try:
        from . import generic  # noqa: F401
        from . import pmc  # noqa: F401
        from . import pubmed  # noqa: F401
        from . import nature  # noqa: F401
        from . import arxiv  # noqa: F401
        from . import ieee  # noqa: F401
    finally:
        _strategies_loaded = True


def pick_pdf_from_html(page_url: str, html: str) -> Optional[str]:
    _ensure_strategies_loaded()
    soup = BeautifulSoup(html, "html.parser")
    host = urlparse(page_url).netloc.lower()

    for strat in _strategies_for_host(host) + _registry.get("generic", []):
        try:
            result = strat(page_url, soup)
            if result:
                return result
        except Exception:
            # Fail soft per strategy
            continue
    return None
