# file: utils.py
# Sharred helpers extracted from main.py

import re
from urllib.parse import urljoin, urlparse, urlsplit, urlunsplit
from pathlib import Path


def is_pdf_url(url: str) -> bool:
    """Checks if a URL likely points to a PDF."""
    parsed = urlparse(url)
    path = (parsed.path or "").lower()
    return path.endswith(".pdf") or "/pdf" in path


def extract_pmc_id(text: str) -> str | None:
    """Extracts a PMC ID (e.g., PMC12345) from a string."""
    m = re.search(r"(PMC\d+)", text or "", re.IGNORECASE)
    return m.group(1) if m else None


def extract_arxiv_id(text: str) -> str | None:
    """Extracts an arXiv ID (e.g., arXiv: 1234.56789) from a string."""
    m = re.search(r"(arXiv:\s*\d{4}\.\d{4,5}(v\d+)?)", text or "", re.IGNORECASE)
    return m.group(1).replace(" ", "") if m else None


def sanitize_filename(name: str) -> str:
    """Removes characters not allowed in filenames."""
    name = re.sub(r'[\\/:*?"<>|]', "_", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name or "download"


# New helpers

def ensure_pdf_suffix(full_url: str) -> str:
    """If the URL path contains '/pdf/' but doesn't end with .pdf, append .pdf.
    This normalizes sites like arXiv that omit the extension in anchors.
    """
    parts = urlsplit(full_url)
    path = parts.path or ""
    if "/pdf/" in path and not path.lower().endswith(".pdf"):
        path = path + ".pdf"
        parts = parts._replace(path=path)
        return urlunsplit(parts)
    return full_url


def normalize_pdf_href(page_url: str, href: str) -> str:
    """Join a relative href to page_url and normalize to a final PDF URL when possible."""
    absolute = urljoin(page_url, href)
    return ensure_pdf_suffix(absolute)


def derive_pdf_filename_from_url(url: str) -> str:
    """Derive a reasonable filename from a PDF URL, ensuring .pdf suffix."""
    parts = urlsplit(url)
    name = Path(parts.path).name or "download.pdf"
    if not name.lower().endswith(".pdf"):
        name = f"{name}.pdf"
    return name


# Batch processing helpers

def read_urls_from_file(file_path: Path) -> list[str]:
    """
    Read URLs from a file. Supports multiple formats:
    - Plain text (.txt): one URL per line
    - CSV (.csv): expects 'url' column or first column
    - JSON (.json): expects array of URLs or array of objects with 'url' field
    
    Args:
        file_path: Path to the file containing URLs
        
    Returns:
        List of URLs (empty lines and comments are filtered out)
        
    Raises:
        ValueError: If file format is unsupported
        FileNotFoundError: If file doesn't exist
    """
    import json
    import csv
    
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    suffix = file_path.suffix.lower()
    urls = []
    
    if suffix == ".txt":
        # Plain text file - one URL per line
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                # Skip empty lines and comments
                if line and not line.startswith("#"):
                    urls.append(line)
    
    elif suffix == ".csv":
        # CSV file - look for 'url' column or use first column
        with open(file_path, "r", encoding="utf-8", newline="") as f:
            content = f.read()
        import io
        f1 = io.StringIO(content)
        reader = csv.DictReader(f1)
        if reader.fieldnames and "url" in reader.fieldnames:
            # Has 'url' column
            for row in reader:
                url = row.get("url", "").strip()
                if url:
                    urls.append(url)
        else:
            # Use first column
            f2 = io.StringIO(content)
            csv_reader = csv.reader(f2)
            for row in csv_reader:
                if row and row[0].strip():
                    url = row[0].strip()
                    # Skip header if it looks like a header
                    if not url.lower().startswith("http") and urls:
                        continue
                    if url.lower().startswith("http"):
                        urls.append(url)
    
    elif suffix == ".json":
        # JSON file - array of URLs or objects with 'url' field
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, str):
                        # Array of strings
                        urls.append(item.strip())
                    elif isinstance(item, dict) and "url" in item:
                        # Array of objects with 'url' field
                        url = item["url"].strip()
                        if url:
                            urls.append(url)
            elif isinstance(data, dict) and "urls" in data:
                # Object with 'urls' array
                urls = [u.strip() for u in data["urls"] if isinstance(u, str) and u.strip()]
    
    else:
        raise ValueError(f"Unsupported file format: {suffix}. Supported: .txt, .csv, .json")
    
    return urls


def validate_url(url: str) -> bool:
    """
    Validate that a string is a properly formatted URL.
    
    Args:
        url: The URL to validate
        
    Returns:
        True if valid, False otherwise
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc]) and result.scheme in ["http", "https"]
    except Exception:
        return False


def filter_valid_urls(urls: list[str]) -> tuple[list[str], list[str]]:
    """
    Filter a list of URLs into valid and invalid lists.
    
    Args:
        urls: List of URLs to filter
        
    Returns:
        Tuple of (valid_urls, invalid_urls)
    """
    valid = []
    invalid = []
    
    for url in urls:
        if validate_url(url):
            valid.append(url)
        else:
            invalid.append(url)
    
    return valid, invalid
