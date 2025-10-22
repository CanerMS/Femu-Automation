# Logging Guide

## Overview

The PDF downloader now includes comprehensive logging throughout the download process. This provides detailed feedback about what's happening during downloads, making it easier to debug issues and understand the flow.

## Logging Levels Added

### INFO Level

User-facing progress and success messages:

- ✅ "Navigating to: {url}"
- ✅ "Page loaded successfully"
- ✅ "Found PDF candidate: {url}"
- ✅ "Hop X/4: Resolving PDF from {url}"
- ✅ "URL appears to be PDF, navigating with browser"
- ✅ "Browser download succeeded"
- ✅ "Successfully downloaded PDF via HTTP"
- ✅ "Successfully downloaded: {filename}"
- ✅ "Server returned PDF content type"
- ✅ "Extracted PDF link from HTML"
- ✅ "Found PDF link after JavaScript execution"
- ✅ "Renaming file to custom filename"
- ✅ "Renamed to: {filename}"
- ✅ "Downloading PDF to: {filename}"

### DEBUG Level
Technical details for troubleshooting:
- 🔍 "Attempting direct HTTP download from: {url}"
- 🔍 "Using referer: {url}"
- 🔍 "Content-Type is not PDF: {type}"
- 🔍 "Extracting PDF link from page"
- 🔍 "No PDF link found on initial page"
- 🔍 "Already visited URL: {url}"
- 🔍 "Waiting for download to complete..."
- 🔍 "Download timeout, checking for inline PDF viewer"
- 🔍 "Fetching HTML to extract PDF link"
- 🔍 "No PDF link found, navigating with browser to execute JavaScript"
- 🔍 "Following link to: {url}"
- 🔍 "Closing browser"

### WARNING Level
Recoverable issues:
- ⚠️ "Downloaded file is not a valid PDF: {path}"
- ⚠️ "Downloaded file is invalid, retrying with HTTP"

### ERROR Level
Critical failures:
- ❌ "Download timed out after {timeout} seconds"
- ❌ "Could not find a PDF link on the page"
- ❌ "Failed to resolve a PDF link after multiple hops"
- ❌ "Download failed: no file was saved"
- ❌ "HTTP download failed: {error}"

## Usage Examples

### Normal Output (INFO Level - Default)

```bash
python main.py "https://arxiv.org/abs/2510.00090"
```

Output:
```
2024-10-06 10:30:15 - strategies.downloader - INFO - Navigating to: https://arxiv.org/abs/2510.00090
Navigating to: https://arxiv.org/abs/2510.00090
2024-10-06 10:30:16 - strategies.downloader - INFO - Page loaded successfully
2024-10-06 10:30:16 - strategies.downloader - INFO - Found PDF candidate: https://arxiv.org/pdf/2510.00090
2024-10-06 10:30:16 - strategies.downloader - INFO - Hop 1/4: Resolving PDF from https://arxiv.org/pdf/2510.00090.pdf
2024-10-06 10:30:16 - strategies.downloader - INFO - Downloading PDF to: 2510.00090v1.pdf
2024-10-06 10:30:18 - strategies.downloader - INFO - Successfully downloaded PDF via HTTP: 2510.00090v1.pdf
2024-10-06 10:30:18 - strategies.downloader - INFO - Successfully downloaded: 2510.00090v1.pdf
Successfully downloaded: 2510.00090v1.pdf

✓ Download completed successfully
```

### Verbose Output (DEBUG Level)

```bash
python main.py "https://arxiv.org/abs/2510.00090" -v
```

Output:
```
2024-10-06 10:30:15 - strategies.downloader - INFO - Navigating to: https://arxiv.org/abs/2510.00090
Navigating to: https://arxiv.org/abs/2510.00090
2024-10-06 10:30:16 - strategies.downloader - INFO - Page loaded successfully
2024-10-06 10:30:16 - strategies.downloader - DEBUG - Extracting PDF link from page
2024-10-06 10:30:16 - strategies.downloader - INFO - Found PDF candidate: https://arxiv.org/pdf/2510.00090
2024-10-06 10:30:16 - strategies.downloader - INFO - Hop 1/4: Resolving PDF from https://arxiv.org/pdf/2510.00090.pdf
2024-10-06 10:30:16 - strategies.downloader - DEBUG - Attempting direct HTTP download from: https://arxiv.org/pdf/2510.00090.pdf
2024-10-06 10:30:16 - strategies.downloader - INFO - Downloading PDF to: 2510.00090v1.pdf
2024-10-06 10:30:18 - strategies.downloader - INFO - Successfully downloaded PDF via HTTP: 2510.00090v1.pdf
2024-10-06 10:30:18 - strategies.downloader - INFO - Successfully downloaded: 2510.00090v1.pdf
Successfully downloaded: 2510.00090v1.pdf
2024-10-06 10:30:18 - strategies.downloader - DEBUG - Closing browser

✓ Download completed successfully
```

### Quiet Output (ERROR Level Only)

```bash
python main.py "https://arxiv.org/abs/2510.00090" -q
```

Output (only if errors occur):
```
2024-10-06 10:30:20 - strategies.downloader - ERROR - Download timed out after 30 seconds
```

### Batch Processing with Logging

```bash
python main.py --batch-file urls.txt -v
```

Output:
```
2024-10-06 10:30:15 - __main__ - INFO - Batch mode: reading URLs from urls.txt
2024-10-06 10:30:15 - __main__ - INFO - Starting batch download of 3 PDFs
2024-10-06 10:30:15 - strategies.batch_downloader - INFO - BatchDownloader initialized with 3 workers
2024-10-06 10:30:15 - strategies.batch_downloader - INFO - Starting batch download of 3 PDFs with 3 workers
2024-10-06 10:30:15 - strategies.batch_downloader - INFO - Downloading: https://arxiv.org/abs/2510.00090
2024-10-06 10:30:15 - strategies.downloader - INFO - Navigating to: https://arxiv.org/abs/2510.00090
...
```

## Key Features

### 1. **Navigation Tracking**
Every navigation step is logged with INFO level:
- Initial page load
- Following PDF links
- Browser-based downloads
- JavaScript execution

### 2. **Progress Through Hops**
See which hop (1-4) the downloader is on:
```
INFO - Hop 1/4: Resolving PDF from https://...
INFO - Hop 2/4: Resolving PDF from https://...
```

### 3. **Download Method Visibility**
Know which download method succeeded:
- "Successfully downloaded PDF via HTTP" (direct download)
- "Browser download succeeded" (Selenium-based)

### 4. **Error Context**
Errors include context about what failed:
```
ERROR - Could not find a PDF link on the page
ERROR - Download timed out after 30 seconds
ERROR - Failed to resolve a PDF link after multiple hops
```

### 5. **Debug Details**
With `-v` flag, see technical details:
- HTTP request/response info
- Content-Type validation
- Referer headers
- File validation results

## Log Configuration

The logging is configured in `main.py`:

```python
# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
```

### Adjusting Log Levels

**Via CLI:**
```bash
# Verbose (DEBUG)
python main.py "url" -v

# Quiet (ERROR only)
python main.py "url" -q

# Default (INFO)
python main.py "url"
```

**Via Environment Variable:**
```bash
export PDF_DOWNLOADER_LOG_LEVEL=DEBUG
python main.py "url"
```

**Programmatically:**
```python
import logging
logging.getLogger('strategies.downloader').setLevel(logging.DEBUG)
```

## Troubleshooting with Logs

### Issue: Download Not Starting
Look for:
```
INFO - Navigating to: {url}
INFO - Page loaded successfully
```

If missing, check network connectivity or Chrome installation.

### Issue: PDF Link Not Found
Look for:
```
DEBUG - Extracting PDF link from page
DEBUG - No PDF link found on initial page
```

May indicate the site structure changed or requires authentication.

### Issue: Download Timing Out
Look for:
```
DEBUG - Waiting for download to complete...
ERROR - Download timed out after 30 seconds
```

Increase timeout with `--timeout 120`.

### Issue: Invalid PDF Downloaded
Look for:
```
WARNING - Downloaded file is not a valid PDF
WARNING - Downloaded file is invalid, retrying with HTTP
```

Site may be serving error pages instead of PDFs.

### Issue: Multiple Hops Not Working
Look for:
```
INFO - Hop 1/4: Resolving PDF from {url1}
INFO - Hop 2/4: Resolving PDF from {url2}
DEBUG - Following link to: {url3}
```

Shows the navigation path through redirects.

## Best Practices

1. **Use verbose mode (`-v`) when debugging**
   - See all technical details
   - Understand the download flow
   - Identify where failures occur

2. **Use quiet mode (`-q`) for production**
   - Minimal output
   - Only errors shown
   - Better for automation

3. **Check logs for patterns**
   - If same site always fails, may need custom strategy
   - If timeouts common, increase timeout value

4. **Save logs for batch processing**
   ```bash
   python main.py --batch-file urls.txt -v 2>&1 | tee download.log
   ```

5. **Filter logs by component**
   ```bash
   python main.py "url" -v 2>&1 | grep "downloader"
   ```

## Log File Output (Optional)

To save logs to a file, you can redirect output:

```bash
# Save both stdout and stderr
python main.py --batch-file urls.txt -v > download.log 2>&1

# Or use tee to see and save
python main.py --batch-file urls.txt -v 2>&1 | tee download.log
```

## Summary

The logging system provides:
- ✅ Real-time progress feedback
- ✅ Detailed debugging information
- ✅ Error context for troubleshooting
- ✅ Configurable verbosity levels
- ✅ Integration with batch processing
- ✅ Clean, timestamped messages
- ✅ Component identification (strategy name)

This makes it much easier to understand what's happening during downloads and debug issues when they occur!
