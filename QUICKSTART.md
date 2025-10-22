# Quick Start Guide: Batch Processing

This guide will help you quickly get started with batch downloading PDFs.

## 1. Installation

```bash
# Clone the repository (if you haven't already)
cd /Users/canercam/Desktop/FEMU-Projects/Femu-Automation

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On macOS/Linux
# .venv\Scripts\activate   # On Windows

# Install dependencies
pip install -r requirements.txt
```

## 2. Quick Test (Single Download)

```bash
# Test with a single PDF
python main.py "https://arxiv.org/abs/2510.00090" -o ./downloads
```

## 3. Batch Download Examples

### Example 1: Using a text file

```bash
# Use the provided example file
python main.py --batch-file example_urls.txt --workers 3
```

### Example 2: Using a CSV file

```bash
# Download from CSV with custom output directory
python main.py --batch-file example_urls.csv -o ./research-papers --workers 2
```

### Example 3: Using a JSON file

```bash
# Download from JSON configuration
python main.py --batch-file example_urls.json --workers 3 -v
```

## 4. Create Your Own URL List

### Option A: Plain Text File

Create a file `my_papers.txt`:
```text
https://ieeexplore.ieee.org/document/1234567
https://arxiv.org/abs/2401.00001
https://www.nature.com/articles/s41586-024-00001-1
```

Then run:
```bash
python main.py --batch-file my_papers.txt --workers 5
```

### Option B: CSV File

Create `my_papers.csv`:
```csv
url,notes
https://ieeexplore.ieee.org/document/1234567,Important paper
https://arxiv.org/abs/2401.00001,Reference work
```

Then run:
```bash
python main.py --batch-file my_papers.csv -o ./downloads
```

### Option C: JSON File

Create `my_papers.json`:
```json
{
  "urls": [
    "https://ieeexplore.ieee.org/document/1234567",
    "https://arxiv.org/abs/2401.00001"
  ]
}
```

Then run:
```bash
python main.py --batch-file my_papers.json --workers 3
```

## 5. Understanding the Options

```bash
# Basic batch download
python main.py --batch-file urls.txt

# Control concurrency (1-10 workers)
python main.py --batch-file urls.txt --workers 5

# Custom output directory
python main.py --batch-file urls.txt -o ./my-papers

# Stop on first error (default is to continue)
python main.py --batch-file urls.txt --stop-on-error

# Quiet mode (less output)
python main.py --batch-file urls.txt -q

# Verbose mode (detailed logging)
python main.py --batch-file urls.txt -v

# Increase timeout for slow downloads
python main.py --batch-file urls.txt --timeout 120
```

## 6. Understanding the Output

After running a batch download, you'll see:

```
2024-10-06 10:30:15 - __main__ - INFO - Batch mode: reading URLs from urls.txt
2024-10-06 10:30:15 - __main__ - INFO - Starting batch download of 3 PDFs
Downloading PDFs: 100%|████████████| 3/3 [00:45<00:00, 15.2s/file]
[1/3] ✓ https://ieeexplore.ieee.org/document/8826541
[2/3] ✓ https://arxiv.org/abs/2510.00090
[3/3] ✗ https://example.com/blocked.pdf

============================================================
BATCH DOWNLOAD REPORT
============================================================
Total tasks:      3
Successful:       2
Failed:           1
Skipped:          0
Success rate:     66.7%
Total duration:   45.67s
Average per task: 15.22s
============================================================

Failed downloads:
  - https://example.com/blocked.pdf
    Error: Connection timeout
```

### Symbols:
- `✓` = Success
- `✗` = Failed

## 7. Troubleshooting

### Problem: "Chrome not found"
**Solution**: Install Google Chrome browser

### Problem: Downloads are slow
**Solution**: 
- Check your internet connection
- Increase workers: `--workers 5`
- Increase timeout: `--timeout 120`

### Problem: Some downloads fail
**Solution**:
- Use verbose mode to see details: `-v`
- Check if the URLs are correct
- Some sites may require authentication (not supported)

### Problem: Getting blocked by publishers
**Solution**:
- Reduce workers to 1-2: `--workers 1`
- Add delays between requests (enabled by default)
- Try again later

## 8. Performance Tips

- **Optimal workers**: 3-5 for best balance
- **Maximum workers**: 10 (enforced limit)
- **Rate limiting**: Enabled by default (respectful to publishers)
- **Progress bar**: Requires `tqdm` (included in requirements.txt)

## 9. Advanced: Environment Variables

```bash
# Set default timeout
export PDF_DOWNLOADER_TIMEOUT=60

# Set default workers
export PDF_DOWNLOADER_MAX_WORKERS=5

# Disable rate limiting (not recommended)
export PDF_DOWNLOADER_RATE_LIMITING=false

python main.py --batch-file urls.txt
```

## 10. Running Tests

```bash
# Run all tests
pytest -v

# Run only batch tests
pytest tests/test_batch.py -v

# Run with coverage
pytest --cov=strategies tests/
```

## Need Help?

- Check the main README.md for detailed documentation
- Review the example files: `example_urls.txt`, `example_urls.csv`, `example_urls.json`
- Run with `-v` (verbose) flag to see detailed logging

## Happy Downloading! 🎉
