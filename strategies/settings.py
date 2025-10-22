# file: strategies/settings.py
# Centralized configuration for the PDF downloader

import os
from pathlib import Path

# User Agent
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

# HTTP Headers
DEFAULT_HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "text/html,application/pdf;q=0.9,*/*;q=0.8"
}

# Timeouts (in seconds)
DEFAULT_TIMEOUT = 30
HTTP_REQUEST_TIMEOUT = 30
DOWNLOAD_WAIT_TIMEOUT = 60

# Download settings
MIN_VALID_PDF_SIZE = 1024  # bytes
PDF_CHUNK_SIZE = 8192  # bytes for streaming downloads
MAX_REDIRECT_HOPS = 4  # maximum number of page hops to follow

# Batch processing settings
DEFAULT_MAX_WORKERS = 3  # concurrent downloads
MAX_WORKERS_LIMIT = 10  # safety limit
DEFAULT_BATCH_OUTPUT_DIR = Path("./downloads")

# Selenium settings
SELENIUM_WINDOW_SIZE = "1920,1080"
SELENIUM_HEADLESS = True

# Retry settings
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds
RETRY_BACKOFF_FACTOR = 2  # exponential backoff multiplier

# File validation
PDF_MAGIC_BYTES = b"%PDF-"

# Logging
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
DEFAULT_LOG_LEVEL = "INFO"

# Output formatting
ENABLE_COLORS = True  # for terminal output
PROGRESS_BAR_WIDTH = 50

# Rate limiting (to be respectful to publishers)
RATE_LIMIT_DELAY = 1.0  # seconds between requests to same domain
ENABLE_RATE_LIMITING = True

# Environment variable overrides
def get_config_value(key: str, default):
    """Get config value from environment variable or use default."""
    env_key = f"PDF_DOWNLOADER_{key.upper()}"
    env_value = os.environ.get(env_key)
    if env_value is not None:
        # Convert to appropriate type
        if isinstance(default, bool):
            return env_value.lower() in ('true', '1', 'yes')
        elif isinstance(default, int):
            return int(env_value)
        elif isinstance(default, float):
            return float(env_value)
        elif isinstance(default, Path):
            return Path(env_value)
        return env_value
    return default

# Apply environment overrides
DEFAULT_TIMEOUT = get_config_value("timeout", DEFAULT_TIMEOUT)
DEFAULT_MAX_WORKERS = get_config_value("max_workers", DEFAULT_MAX_WORKERS)
ENABLE_RATE_LIMITING = get_config_value("rate_limiting", ENABLE_RATE_LIMITING)
