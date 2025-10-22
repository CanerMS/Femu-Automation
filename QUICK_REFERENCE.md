# Batch Processing Quick Reference

## Basic Usage

### Single Download
```bash
python main.py "https://arxiv.org/abs/2510.00090"
```

### Batch Download
```bash
python main.py --batch-file urls.txt
```

## Common Commands

```bash
# Basic batch (3 workers, default timeout)
python main.py --batch-file urls.txt

# More workers for faster downloads
python main.py --batch-file urls.txt --workers 5

# Custom output directory
python main.py --batch-file urls.txt -o ./papers

# Stop on first error
python main.py --batch-file urls.txt --stop-on-error

# Verbose logging
python main.py --batch-file urls.txt -v

# Quiet mode
python main.py --batch-file urls.txt -q

# Longer timeout for slow sites
python main.py --batch-file urls.txt --timeout 120
```

## File Formats

### Text File (urls.txt)
```
https://example.com/paper1.pdf
https://example.com/paper2.pdf
# Comments supported
https://example.com/paper3.pdf
```

### CSV File (urls.csv)
```csv
url,title
https://example.com/paper1.pdf,Paper 1
https://example.com/paper2.pdf,Paper 2
```

### JSON File (urls.json)
```json
{
  "urls": [
    "https://example.com/paper1.pdf",
    "https://example.com/paper2.pdf"
  ]
}
```

## Options Reference

| Option | Description | Default |
|--------|-------------|---------|
| `--batch-file FILE` | Input file with URLs | - |
| `--workers N` | Concurrent downloads (1-10) | 3 |
| `--timeout N` | Timeout per download (seconds) | 30 |
| `--continue-on-error` | Continue despite failures | true |
| `--stop-on-error` | Stop on first error | false |
| `-o, --output DIR` | Output directory | ./downloads |
| `-v, --verbose` | Debug logging | false |
| `-q, --quiet` | Minimal output | false |

## Environment Variables

```bash
export PDF_DOWNLOADER_TIMEOUT=60
export PDF_DOWNLOADER_MAX_WORKERS=5
export PDF_DOWNLOADER_RATE_LIMITING=true
```

## Tips

- **Optimal workers**: 3-5 for best balance
- **Rate limiting**: Enabled by default (1s per domain)
- **Progress bar**: Requires tqdm (auto-installed)
- **Error handling**: Continue by default, use --stop-on-error to abort

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Chrome not found | Install Google Chrome |
| Downloads slow | Increase workers: `--workers 5` |
| Timeout errors | Increase timeout: `--timeout 120` |
| Getting blocked | Reduce workers: `--workers 1` |
| Want details | Use verbose: `-v` |

## Example Workflow

1. Create URL file
2. Test with 1 worker: `python main.py --batch-file urls.txt --workers 1`
3. Scale up: `python main.py --batch-file urls.txt --workers 5`
4. Check report for failed downloads
5. Re-run failed URLs if needed

## Quick Test

```bash
# Use included example
python main.py --batch-file example_urls.txt --workers 2
```

---

For more details, see README.md or QUICKSTART.md
