````markdown
# PDF Downloader

A powerful utility to resolve and download article PDFs from various academic publishers (IEEE, PubMed/PMC, arXiv, Nature, and more). Supports both **single downloads** and **batch processing** with concurrent downloads.

## Features
- ✅ Strategy-based PDF link extraction for common academic sites
- ✅ Direct HTTP download when the server serves `application/pdf`
- ✅ Headless Chrome fallback for click-through/download flows
- ✅ **Batch processing**: Download multiple PDFs from a file with concurrency control
- ✅ **Progress tracking**: Real-time progress bars and detailed reports
- ✅ **Rate limiting**: Respectful delays to avoid overwhelming servers
- ✅ **Flexible input formats**: Support for .txt, .csv, and .json URL lists
- ✅ Command-line interface with extensive options
- ✅ Minimal test suite (pytest) covering core functionality

## Requirements
- Python 3.10+ (uses modern type hints)
- Google Chrome installed (for Selenium headless mode)

## Setup
```zsh
# from the repo root
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running tests
```zsh
pytest -v
```

## Usage

### Single Download

Download a single PDF from an article page:

```zsh
# Basic: download to ./downloads
python main.py "https://ieeexplore.ieee.org/document/1234567"

# Custom output directory
python main.py "https://arxiv.org/abs/2509.18545" -o ./my-papers

# Custom filename and longer timeout
python main.py "https://pubmed.ncbi.nlm.nih.gov/12345678/" \
  -o ./downloads \
  --filename "my-paper.pdf" \
  --timeout 90
```

### Batch Download

Download multiple PDFs concurrently from a file:

```zsh
# Basic batch download (uses 3 workers by default)
python main.py --batch-file urls.txt

# Specify number of concurrent downloads
python main.py --batch-file urls.txt --workers 5

# Custom output directory
python main.py --batch-file papers.csv -o ./research-papers --workers 4

# Stop on first error (default is to continue)
python main.py --batch-file urls.json --stop-on-error

# Quiet mode (minimal output)
python main.py --batch-file urls.txt -q

# Verbose mode (detailed logging)
python main.py --batch-file urls.txt -v
```

### Input File Formats

#### Plain Text (.txt)
One URL per line. Lines starting with `#` are treated as comments.

```text
# My research papers
https://ieeexplore.ieee.org/document/8826541
https://arxiv.org/abs/2510.00090
https://www.nature.com/articles/s41598-025-18805-1

# Add more URLs below
https://pubmed.ncbi.nlm.nih.gov/12345678/
```

#### CSV (.csv)
Requires a column named `url` (or uses the first column):

```csv
url,title,year
https://ieeexplore.ieee.org/document/8826541,Paper 1,2024
https://arxiv.org/abs/2510.00090,Paper 2,2024
```

#### JSON (.json)
Supports multiple formats:

**Array of URLs:**
```json
[
  "https://ieeexplore.ieee.org/document/8826541",
  "https://arxiv.org/abs/2510.00090"
]
```

**Array of objects with 'url' field:**
```json
[
  {"url": "https://ieeexplore.ieee.org/document/8826541", "title": "Paper 1"},
  {"url": "https://arxiv.org/abs/2510.00090", "title": "Paper 2"}
]
```

**Object with 'urls' array:**
```json
{
  "urls": [
    "https://ieeexplore.ieee.org/document/8826541",
    "https://arxiv.org/abs/2510.00090"
  ]
}
```

### CLI Options

#### Single Download Options
- `url`: Article page URL or direct PDF URL
- `-o, --output`: Output directory (default: `./downloads`)
- `--filename`: Custom output filename (e.g., `my_article.pdf`)
- `--timeout`: Timeout in seconds per download (default: 30)

#### Batch Download Options
- `--batch-file`: File containing URLs to download (supports .txt, .csv, .json)
- `--workers`: Number of concurrent downloads (default: 3, max: 10)
- `--continue-on-error`: Continue even if some downloads fail (default: true)
- `--stop-on-error`: Stop batch download on first error

#### General Options
- `-v, --verbose`: Enable verbose logging (DEBUG level)
- `-q, --quiet`: Minimal output - only errors and final summary

### Batch Processing Example

Create a file `papers.txt`:
```text
https://ieeexplore.ieee.org/document/8826541
https://arxiv.org/abs/2510.00090
https://www.nature.com/articles/s41598-025-18805-1
```

Run batch download:
```zsh
python main.py --batch-file papers.txt --workers 3
```

Output:
```
2024-10-06 10:30:15 - __main__ - INFO - Batch mode: reading URLs from papers.txt
2024-10-06 10:30:15 - __main__ - INFO - Starting batch download of 3 PDFs
Downloading PDFs: 100%|████████████| 3/3 [00:45<00:00, 15.2s/file]
[1/3] ✓ https://ieeexplore.ieee.org/document/8826541
[2/3] ✓ https://arxiv.org/abs/2510.00090
[3/3] ✓ https://www.nature.com/articles/s41598-025-18805-1

============================================================
BATCH DOWNLOAD REPORT
============================================================
Total tasks:      3
Successful:       3
Failed:           0
Skipped:          0
Success rate:     100.0%
Total duration:   45.67s
Average per task: 15.22s
============================================================
```

## Configuration

You can customize behavior using environment variables:

```zsh
export PDF_DOWNLOADER_TIMEOUT=60
export PDF_DOWNLOADER_MAX_WORKERS=5
export PDF_DOWNLOADER_RATE_LIMITING=true

python main.py --batch-file urls.txt
```

Available environment variables:
- `PDF_DOWNLOADER_TIMEOUT`: Default timeout in seconds
- `PDF_DOWNLOADER_MAX_WORKERS`: Default concurrent workers
- `PDF_DOWNLOADER_RATE_LIMITING`: Enable/disable rate limiting (true/false)

## Troubleshooting

### Chrome not found
Ensure Google Chrome is installed in the default location for your OS. WebDriver Manager will install a compatible chromedriver automatically.

### SSL/certificate issues
Your environment may block outbound connections. Try on a network with open access.

### Sites requiring login/paywall
Not supported. This tool only works with publicly accessible PDFs.

### Download timeouts
Increase timeout with `--timeout` option:
```zsh
python main.py "https://example.com/paper" --timeout 120
```

### Rate limiting
If you're being blocked by a publisher, try:
- Reducing the number of workers: `--workers 1`
- Adding delays between requests (enabled by default)
- Using a VPN or different network

## Project Structure
```
.
├── main.py                 # CLI entry point
├── strategies/
│   ├── __init__.py
│   ├── base.py            # Strategy registry and orchestration
│   ├── downloader.py      # Core download logic
│   ├── batch_downloader.py # Batch processing with concurrency
│   ├── settings.py        # Configuration settings
│   ├── utils.py           # Helper functions
│   ├── arxiv.py           # arXiv-specific strategies
│   ├── ieee.py            # IEEE-specific strategies
│   ├── nature.py          # Nature-specific strategies
│   ├── pmc.py             # PMC-specific strategies
│   ├── pubmed.py          # PubMed-specific strategies
│   └── generic.py         # Generic PDF extraction
├── tests/
│   ├── test_ieee.py       # IEEE tests
│   └── test_batch.py      # Batch processing tests
├── downloads/             # Default output directory
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Advanced Usage

### Custom Download Logic

You can use the batch downloader programmatically:

```python
from pathlib import Path
from strategies.batch_downloader import BatchDownloader, DownloadTask

# Create tasks
tasks = [
    DownloadTask(
        url="https://arxiv.org/abs/2510.00090",
        output_dir=Path("./papers"),
        custom_filename="paper1.pdf",
        timeout=60
    ),
    DownloadTask(
        url="https://ieeexplore.ieee.org/document/8826541",
        output_dir=Path("./papers"),
        timeout=60
    )
]

# Create downloader with 5 workers
downloader = BatchDownloader(max_workers=5, continue_on_error=True)

# Execute batch download
report = downloader.download_batch(tasks, show_progress=True)

# Print results
print(report)
print(f"Success rate: {report.success_rate():.1f}%")
```

### Adding Custom Site Strategies

To add support for a new academic publisher:

1. Create a new file in `strategies/` (e.g., `springer.py`)
2. Use the `@register_strategy` decorator:

```python
from typing import Optional
from bs4 import BeautifulSoup
from .base import register_strategy

@register_strategy("link.springer.com")
def springer_pdf_link(page_url: str, soup: BeautifulSoup) -> Optional[str]:
    # Your extraction logic here
    tag = soup.find("meta", attrs={"name": "citation_pdf_url"})
    if tag and tag.get("content"):
        return urljoin(page_url, tag["content"])
    return None
```

3. Import your strategy in `strategies/base.py`

## Performance Tips

- Use 3-5 workers for optimal performance (balance between speed and respect)
- Enable progress bars with tqdm for better feedback
- Use verbose mode (`-v`) to debug issues
- Rate limiting is enabled by default to be respectful to publishers

## Notes
- The downloader uses a realistic User-Agent and tries to be polite with minimal requests
- Some publishers throttle or block automated downloads; use responsibly
- Always respect publisher terms of service and copyright

## License
This is an educational tool. Always respect copyright and terms of service of academic publishers.

````

