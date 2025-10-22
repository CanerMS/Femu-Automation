import os
import time
import logging
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager
from strategies import pick_pdf_from_html
from strategies.utils import is_pdf_url, sanitize_filename, ensure_pdf_suffix, derive_pdf_filename_from_url

# New imports for direct HTTP download
import requests
from requests.exceptions import RequestException

logger = logging.getLogger(__name__)


USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

_HEADERS = {"User-Agent": USER_AGENT, "Accept": "text/html,application/pdf;q=0.9,*/*;q=0.8"}


def _is_valid_pdf_file(
        path: Path
)-> bool:
    """Basic validation that a file is a real PDF: magic header and non-trivial size."""
    try:
        if not path.exists() or path.stat().st_size < 1024:
            return False
        with open(path, "rb") as f:
            sig = f.read(5)
        return sig == b"%PDF-"
    except Exception:
        return False


def _try_http_download(
        pdf_url: str, 
        output_dir: Path, 
        timeout: int, 
        referer: str | None = None
) -> Path | None:
    
    """Attempt a direct HTTP download if the URL serves a PDF. Returns saved path or None."""
    logger.debug(f"Attempting direct HTTP download from: {pdf_url}")
    headers = {"User-Agent": USER_AGENT, "Accept": "application/pdf,*/*"}
    if referer:
        headers["Referer"] = referer
        logger.debug(f"Using referer: {referer}")
    try:
        with requests.get(pdf_url, headers=headers, stream=True, timeout=timeout, allow_redirects=True) as r:
            r.raise_for_status()
            content_type = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            if content_type != "application/pdf":
                logger.debug(f"Content-Type is not PDF: {content_type}")
                return None
            # filename from Content-Disposition or fallback to URL
            cd = r.headers.get("Content-Disposition", "")
            filename = None
            if "filename=" in cd:
                # naive parse; robust enough for common cases
                part = cd.split("filename=", 1)[1].strip().strip('"')
                filename = os.path.basename(part)
            if not filename:
                filename = derive_pdf_filename_from_url(pdf_url)
            if not filename.lower().endswith(".pdf"):
                filename += ".pdf"
            safe_name = sanitize_filename(filename)
            out_path = output_dir / safe_name
            logger.info(f"Downloading PDF to: {safe_name}")
            with open(out_path, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            # Validate written file
            if not _is_valid_pdf_file(out_path):
                logger.warning(f"Downloaded file is not a valid PDF: {out_path}")
                try:
                    out_path.unlink(missing_ok=True)
                except Exception:
                    pass
                return None
            logger.info(f"Successfully downloaded PDF via HTTP: {safe_name}")
            return out_path
    except RequestException as e:
        logger.debug(f"HTTP download failed: {e}")
        return None


def _fetch_html(
        url: str, 
        timeout: int
) -> tuple[str | None, str | None]:
    """Fetch URL and return (html, content_type). Returns (None, ct) if not text/html."""
    try:
        r = requests.get(url, headers=_HEADERS, timeout=timeout, allow_redirects=True)
        r.raise_for_status()
        ct = (r.headers.get("Content-Type") or "").split(";", 1)[0].strip().lower()
        if ct.startswith("text/html") or ct in ("text/xml", "application/xhtml+xml"):
            return r.text, ct
        return None, ct
    except RequestException:
        return None, None
    
# wait for a random time between min_sec and max_sec seconds
# This is useful to avoid being blocked by the website for making too many requests in a short
def random_wait(min_sec= 5, max_sec= 10) -> None:
    """Wait for a random time between min_sec and max_sec seconds."""
    wait_time = random.uniform(min_sec, max_sec)  # Generate a random float between min_sec and max_sec
    print(f"Waiting for {wait_time:.2f} seconds...")  # Print the wait time
    time.sleep(wait_time)  # Sleep for the generated wait time


def human_like_scroll(driver):
    """Scroll the page in a human-like manner."""
    # Scroll down to the bottom of the page in a human-like manner
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight/6);")
    random_wait(1, 6)

    # Randomly scroll to middle
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
    random_wait(1, 2)

    # scroll back a bit
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight/4);")
    random_wait(1,2)
    


def download_article_pdf(
    url: str, 
    output_dir: Path, 
    custom_filename: str | None, 
    timeout: int
) -> None:
    """
    Uses Selenium to navigate to an article page (PubMed, arXiv, IEEE, etc.), resolve the PDF link
    possibly across a few hops (e.g., PubMed -> Publisher), and download it. Prefers a direct HTTP
    download when possible to avoid headless browser temp filenames.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    download_path = str(output_dir.resolve())

    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_experimental_option(
        "prefs",
        {
            "download.default_directory": download_path,
            "download.prompt_for_download": False,
            "plugins.always_open_pdf_externally": True,  # Important for auto-download
        },
    )

    service = ChromeService(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        # 1. Navigate to the initial URL (article page or PDF link)
        logger.info(f"Navigating to: {url}")
        print(f"Navigating to: {url}")
        driver.get(url)
        WebDriverWait(driver, timeout).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
        logger.info("Page loaded successfully")

        # 2. Resolve a candidate PDF URL, possibly following external links for sites like PubMed
        resolved_url = url
        last_page_url = url  # potential referer for downstream requests
        html = driver.page_source
        candidate = None
        if not is_pdf_url(resolved_url):
            logger.debug("Extracting PDF link from page")
            candidate = pick_pdf_from_html(resolved_url, html)

        if candidate:
            logger.info(f"Found PDF candidate: {candidate}")
            resolved_url = ensure_pdf_suffix(candidate)
        else:
            logger.debug("No PDF link found on initial page")

        # Follow up to 4 hops to reach an actual PDF URL
        hops = 0
        visited = set()
        downloaded_file_path: Path | None = None
        while hops < 4:
            if resolved_url in visited:
                break
            visited.add(resolved_url)
            logger.info(f"Hop {hops + 1}/4: Resolving PDF from {resolved_url}")

            # Try direct HTTP download if the server already serves PDF (send referer if known)
            direct = _try_http_download(resolved_url, output_dir, timeout, referer=last_page_url)
            if direct is not None:
                downloaded_file_path = direct
                print(f"Successfully downloaded: {downloaded_file_path.name}")
                break

            # If the URL "looks" like a PDF but HTTP download failed (e.g., blocked), try browser-triggered
            if is_pdf_url(resolved_url):
                logger.info("URL appears to be PDF, navigating with browser")
                print(f"Attempting to download from: {resolved_url}")
                files_before = set(os.listdir(download_path))
                driver.get(resolved_url)
                logger.debug("Waiting for download to complete...")
                # Wait for download to appear
                start_time = time.time()
                while time.time() - start_time < timeout:
                    files_after = set(os.listdir(download_path))
                    new_files = files_after - files_before
                    candidate_path: Path | None = None
                    for file in new_files:
                        if not file.endswith(".crdownload"):
                            candidate_path = output_dir / file
                            break
                    if candidate_path and candidate_path.exists():
                        # Validate the downloaded file is a PDF; otherwise, try direct HTTP with referer
                        if _is_valid_pdf_file(candidate_path):
                            downloaded_file_path = candidate_path
                            break
                        else:
                            # remove invalid file and try direct HTTP again with referer
                            try:
                                candidate_path.unlink(missing_ok=True)
                            except Exception:
                                pass
                            direct2 = _try_http_download(resolved_url, output_dir, timeout, referer=last_page_url)
                            if direct2 is not None:
                                downloaded_file_path = direct2
                                break
                    time.sleep(1)
                if not downloaded_file_path:
                    # Could be an inline viewer; grab HTML and try to extract again
                    html2 = driver.page_source
                    nxt = pick_pdf_from_html(resolved_url, html2)
                    if nxt and nxt != resolved_url:
                        last_page_url = resolved_url
                        resolved_url = ensure_pdf_suffix(nxt)
                        hops += 1
                        continue
                    logger.error(f"Download timed out after {timeout} seconds")
                    raise RuntimeError(f"Download timed out after {timeout} seconds.")
                print(f"Successfully downloaded: {downloaded_file_path.name}")
                break

            # Not a PDF URL yet: fetch page and try to pick a better link
            logger.debug(f"Followingc link to: {resolved_url}")
            html2, ct = _fetch_html(resolved_url, timeout)
            next_url = None
            if ct and ct == "application/pdf":
                # Some servers send PDF without .pdf in path
                direct = _try_http_download(resolved_url, output_dir, timeout, referer=last_page_url)
                if direct is not None:
                    downloaded_file_path = direct
                    print(f"Successfully downloaded: {downloaded_file_path.name}")
                    break
            if html2:
                next_url = pick_pdf_from_html(resolved_url, html2)

            if not next_url:
                # As a last resort, load in the browser to execute minimal JS and re-parse
                driver.get(resolved_url)
                WebDriverWait(driver, timeout).until(
                    lambda d: d.execute_script("return document.readyState") == "complete"
                )
                html3 = driver.page_source
                next_url = pick_pdf_from_html(resolved_url, html3)

            if not next_url or next_url == resolved_url:
                logger.error("Could not find a PDF link on the page")
                raise RuntimeError("Could not find a PDF link on the page.")

            last_page_url = resolved_url
            resolved_url = ensure_pdf_suffix(next_url)
            hops += 1
        else:
            # Loop exhausted without breaking (no download)
            logger.error("Failed to resolve a PDF link after multiple hops")
            raise RuntimeError("Failed to resolve a PDF link after multiple hops.")

        # 5. Rename the file if a custom filename was provided
        if downloaded_file_path is None:
            raise RuntimeError("Download failed: no file was saved.")
        if custom_filename:
            sanitized = sanitize_filename(custom_filename)
            new_path = output_dir / (
                sanitized if sanitized.endswith(".pdf") else f"{sanitized}.pdf"
            )
            if downloaded_file_path.resolve() != new_path.resolve():
                downloaded_file_path.replace(new_path)
                print(f"Renamed to: {new_path.name}")

    finally:
        logger.debug("Closing browser")
        driver.quit()

        