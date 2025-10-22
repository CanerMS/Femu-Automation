# file: strategies/batch_downloader.py
# Batch processing support for downloading multiple PDFs concurrently

from __future__ import annotations
import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, List, Callable
from urllib.parse import urlparse

try:
    from tqdm import tqdm
    TQDM_AVAILABLE = True
except ImportError:
    TQDM_AVAILABLE = False

from strategies.downloader import download_article_pdf
from strategies.settings import (
    DEFAULT_MAX_WORKERS,
    MAX_WORKERS_LIMIT,
    RATE_LIMIT_DELAY,
    ENABLE_RATE_LIMITING
)

logger = logging.getLogger(__name__)


@dataclass
class DownloadTask:
    """Represents a single download task."""
    url: str
    output_dir: Path
    custom_filename: Optional[str] = None
    timeout: int = 30
    
    def __post_init__(self):
        """Validate the task."""
        if not self.url:
            raise ValueError("URL cannot be empty")
        if not isinstance(self.output_dir, Path):
            self.output_dir = Path(self.output_dir)


@dataclass
class DownloadResult:
    """Result of a download attempt."""
    url: str
    success: bool
    output_path: Optional[Path] = None
    error: Optional[str] = None
    duration: float = 0.0
    custom_filename: Optional[str] = None


@dataclass
class BatchDownloadReport:
    """Summary report for batch download operation."""
    total: int = 0
    successful: int = 0
    failed: int = 0
    skipped: int = 0
    total_duration: float = 0.0
    results: List[DownloadResult] = field(default_factory=list)
    
    def add_result(self, result: DownloadResult):
        """Add a download result to the report."""
        self.results.append(result)
        self.total += 1
        if result.success:
            self.successful += 1
        else:
            self.failed += 1
        self.total_duration += result.duration
    
    def success_rate(self) -> float:
        """Calculate success rate as percentage."""
        if self.total == 0:
            return 0.0
        return (self.successful / self.total) * 100
    
    def __str__(self) -> str:
        """String representation of the report."""
        lines = [
            "\n" + "="*60,
            "BATCH DOWNLOAD REPORT",
            "="*60,
            f"Total tasks:      {self.total}",
            f"Successful:       {self.successful}",
            f"Failed:           {self.failed}",
            f"Skipped:          {self.skipped}",
            f"Success rate:     {self.success_rate():.1f}%",
            f"Total duration:   {self.total_duration:.2f}s",
            f"Average per task: {self.total_duration/self.total:.2f}s" if self.total > 0 else "Average per task: N/A",
            "="*60,
        ]
        
        if self.failed > 0:
            lines.append("\nFailed downloads:")
            for result in self.results:
                if not result.success:
                    lines.append(f"  - {result.url}")
                    lines.append(f"    Error: {result.error}")
        
        return "\n".join(lines)


class RateLimiter:
    """Simple rate limiter to avoid overwhelming servers."""
    
    def __init__(self, delay: float = RATE_LIMIT_DELAY):
        self.delay = delay
        self.last_request_time: dict[str, float] = {}
    
    def wait_if_needed(self, url: str):
        """Wait if necessary to respect rate limit for the domain."""
        if not ENABLE_RATE_LIMITING:
            return
        
        domain = urlparse(url).netloc
        last_time = self.last_request_time.get(domain, 0)
        elapsed = time.time() - last_time
        
        if elapsed < self.delay:
            sleep_time = self.delay - elapsed
            logger.debug(f"Rate limiting: sleeping {sleep_time:.2f}s for {domain}")
            time.sleep(sleep_time)
        
        self.last_request_time[domain] = time.time()


class BatchDownloader:
    """Handles batch downloading of multiple PDFs with concurrency control."""
    
    def __init__(
        self,
        max_workers: int = DEFAULT_MAX_WORKERS,
        continue_on_error: bool = True,
        progress_callback: Optional[Callable[[str, str], None]] = None
    ):
        """
        Initialize batch downloader.
        
        Args:
            max_workers: Maximum number of concurrent downloads
            continue_on_error: Whether to continue if a download fails
            progress_callback: Optional callback(url, status) for progress updates
        """
        self.max_workers = min(max_workers, MAX_WORKERS_LIMIT)
        self.continue_on_error = continue_on_error
        self.progress_callback = progress_callback
        self.rate_limiter = RateLimiter()
        
        logger.info(f"BatchDownloader initialized with {self.max_workers} workers")
    
    def download_single(self, task: DownloadTask) -> DownloadResult:
        """
        Download a single PDF.
        
        Args:
            task: The download task to execute
            
        Returns:
            DownloadResult with success/failure information
        """
        start_time = time.time()
        
        try:
            # Rate limiting
            self.rate_limiter.wait_if_needed(task.url)
            
            # Progress callback
            if self.progress_callback:
                self.progress_callback(task.url, "starting")
            
            logger.info(f"Downloading: {task.url}")
            
            # Perform the download
            download_article_pdf(
                url=task.url,
                output_dir=task.output_dir,
                custom_filename=task.custom_filename,
                timeout=task.timeout
            )
            
            # Determine output path (approximation - actual file might have different name)
            output_path = task.output_dir / (task.custom_filename or "downloaded.pdf")
            
            duration = time.time() - start_time
            
            if self.progress_callback:
                self.progress_callback(task.url, "completed")
            
            logger.info(f"Successfully downloaded: {task.url} ({duration:.2f}s)")
            
            return DownloadResult(
                url=task.url,
                success=True,
                output_path=output_path,
                duration=duration,
                custom_filename=task.custom_filename
            )
            
        except Exception as e:
            duration = time.time() - start_time
            error_msg = str(e)
            
            if self.progress_callback:
                self.progress_callback(task.url, "failed")
            
            logger.error(f"Failed to download {task.url}: {error_msg}")
            
            return DownloadResult(
                url=task.url,
                success=False,
                error=error_msg,
                duration=duration,
                custom_filename=task.custom_filename
            )
    
    def download_batch(
        self,
        tasks: List[DownloadTask],
        show_progress: bool = True
    ) -> BatchDownloadReport:
        """
        Download multiple PDFs concurrently.
        
        Args:
            tasks: List of download tasks
            show_progress: Whether to show progress information
            
        Returns:
            BatchDownloadReport with summary and individual results
        """
        report = BatchDownloadReport()
        
        if not tasks:
            logger.warning("No tasks to download")
            return report
        
        logger.info(f"Starting batch download of {len(tasks)} PDFs with {self.max_workers} workers")
        
        start_time = time.time()
        
        # Setup progress bar if tqdm is available and show_progress is True
        progress_bar = None
        if show_progress and TQDM_AVAILABLE:
            progress_bar = tqdm(
                total=len(tasks),
                desc="Downloading PDFs",
                unit="file",
                ncols=100,
                bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]'
            )
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_task = {
                executor.submit(self.download_single, task): task
                for task in tasks
            }
            
            # Process completed downloads
            completed = 0
            for future in as_completed(future_to_task):
                task = future_to_task[future]
                completed += 1
                
                try:
                    result = future.result()
                    report.add_result(result)
                    
                    # Update progress bar or print status
                    if progress_bar:
                        status_symbol = "✓" if result.success else "✗"
                        progress_bar.set_postfix_str(f"{status_symbol} {task.url[:50]}...")
                        progress_bar.update(1)
                    elif show_progress:
                        status = "✓" if result.success else "✗"
                        print(f"[{completed}/{len(tasks)}] {status} {task.url}")
                    
                    # Stop if not continuing on error
                    if not self.continue_on_error and not result.success:
                        logger.error("Stopping batch download due to error")
                        # Cancel remaining tasks
                        for f in future_to_task:
                            f.cancel()
                        break
                        
                except Exception as e:
                    # This shouldn't happen as exceptions are caught in download_single
                    logger.error(f"Unexpected error processing task: {e}")
                    report.add_result(DownloadResult(
                        url=task.url,
                        success=False,
                        error=f"Unexpected error: {e}",
                        duration=0.0
                    ))
                    if progress_bar:
                        progress_bar.update(1)
        
        # Close progress bar
        if progress_bar:
            progress_bar.close()
        
        report.total_duration = time.time() - start_time
        
        logger.info(f"Batch download completed: {report.successful}/{report.total} successful")
        
        return report


def download_from_url_list(
    urls: List[str],
    output_dir: Path,
    max_workers: int = DEFAULT_MAX_WORKERS,
    timeout: int = 30,
    continue_on_error: bool = True,
    show_progress: bool = True
) -> BatchDownloadReport:
    """
    Convenience function to download PDFs from a list of URLs.
    
    Args:
        urls: List of article URLs
        output_dir: Directory to save PDFs
        max_workers: Number of concurrent downloads
        timeout: Timeout per download in seconds
        continue_on_error: Whether to continue if a download fails
        show_progress: Whether to show progress
        
    Returns:
        BatchDownloadReport with results
    """
    # Create tasks
    tasks = [
        DownloadTask(
            url=url.strip(),
            output_dir=output_dir,
            timeout=timeout
        )
        for url in urls if url.strip()
    ]
    
    # Create downloader and execute
    downloader = BatchDownloader(
        max_workers=max_workers,
        continue_on_error=continue_on_error
    )
    
    return downloader.download_batch(tasks, show_progress=show_progress)
