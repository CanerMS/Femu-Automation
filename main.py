# file: main.py
# Replace local helpers and picker with imports.

import argparse
import logging
from pathlib import Path
from strategies.downloader import download_article_pdf
from strategies.base import site_label_from_url
from strategies.batch_downloader import download_from_url_list
from strategies.utils import read_urls_from_file, filter_valid_urls
from strategies.settings import DEFAULT_MAX_WORKERS, DEFAULT_TIMEOUT

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Download academic article PDFs using a browser. Supports single and batch downloads.",
        epilog="Examples:\n"
               "  Single: python main.py 'https://ieeexplore.ieee.org/document/1234567'\n"
               "  Batch:  python main.py --batch-file urls.txt --workers 5\n",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    # Single download arguments
    parser.add_argument(
        "url",
        nargs="?",
        help="Article page URL or direct PDF URL (not needed if using --batch-file)"
    )
    parser.add_argument(
        "-o", "--output",
        default="./downloads",
        help="Output directory (default: ./downloads)"
    )
    parser.add_argument(
        "--filename",
        default=None,
        help="Custom output file name for single download (e.g., my_article.pdf)"
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT,
        help=f"Timeout in seconds per download (default: {DEFAULT_TIMEOUT})"
    )
    
    # Batch download arguments
    parser.add_argument(
        "--batch-file",
        type=Path,
        help="File containing URLs to download (supports .txt, .csv, .json)"
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=DEFAULT_MAX_WORKERS,
        help=f"Number of concurrent downloads for batch mode (default: {DEFAULT_MAX_WORKERS})"
    )
    parser.add_argument(
        "--continue-on-error",
        action="store_true",
        default=True,
        help="Continue batch download even if some downloads fail (default: true)"
    )
    parser.add_argument(
        "--stop-on-error",
        action="store_true",
        help="Stop batch download on first error (overrides --continue-on-error)"
    )
    
    # General options
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Minimal output (only errors and final summary)"
    )
    
    args = parser.parse_args()
    
    # Configure logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    elif args.quiet:
        logging.getLogger().setLevel(logging.ERROR)
    
    # Validate arguments
    if not args.batch_file and not args.url:
        parser.error("Either provide a URL or use --batch-file for batch download")
    
    if args.batch_file and args.url:
        parser.error("Cannot use both URL and --batch-file. Choose one.")
    
    output_dir = Path(args.output).expanduser()
    
    try:
        # Batch mode
        if args.batch_file:
            logger.info(f"Batch mode: reading URLs from {args.batch_file}")
            
            # Read URLs from file
            try:
                urls = read_urls_from_file(args.batch_file)
            except Exception as e:
                logger.error(f"Failed to read URLs from file: {e}")
                return 1
            
            if not urls:
                logger.error("No URLs found in the batch file")
                return 1
            
            # Validate URLs
            valid_urls, invalid_urls = filter_valid_urls(urls)
            
            if invalid_urls:
                logger.warning(f"Found {len(invalid_urls)} invalid URLs (will skip):")
                for url in invalid_urls[:5]:  # Show first 5
                    logger.warning(f"  - {url}")
                if len(invalid_urls) > 5:
                    logger.warning(f"  ... and {len(invalid_urls) - 5} more")
            
            if not valid_urls:
                logger.error("No valid URLs to download")
                return 1
            
            logger.info(f"Starting batch download of {len(valid_urls)} PDFs")
            
            # Determine continue_on_error
            continue_on_error = not args.stop_on_error
            
            # Execute batch download
            report = download_from_url_list(
                urls=valid_urls,
                output_dir=output_dir,
                max_workers=args.workers,
                timeout=args.timeout,
                continue_on_error=continue_on_error,
                show_progress=not args.quiet
            )
            
            # Print report
            if not args.quiet:
                print(report)
            
            # Return non-zero if any downloads failed
            return 0 if report.failed == 0 else 1
        
        # Single download mode
        else:
            page_url = args.url
            site_label = site_label_from_url(page_url)
            
            if not args.quiet:
                logger.info(f"Detected site: {site_label}")
                logger.info(f"Downloading: {page_url}")
            
            download_article_pdf(args.url, output_dir, args.filename, args.timeout)
            
            if not args.quiet:
                print("\n✓ Download completed successfully")
            
            return 0
            
    except KeyboardInterrupt:
        logger.warning("\nDownload interrupted by user")
        return 130 
    except Exception as e:
        logger.error(f"An error occurred: {e}", exc_info=args.verbose)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())