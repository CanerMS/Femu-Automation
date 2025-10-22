"""
Tests for batch downloading functionality.
"""
import unittest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from strategies.batch_downloader import (
    DownloadTask,
    DownloadResult,
    BatchDownloadReport,
    BatchDownloader,
    RateLimiter,
    download_from_url_list
)


class TestDownloadTask(unittest.TestCase):
    def test_create_task(self):
        task = DownloadTask(
            url="https://example.com/paper.pdf",
            output_dir=Path("/tmp/downloads")
        )
        self.assertEqual(task.url, "https://example.com/paper.pdf")
        self.assertEqual(task.output_dir, Path("/tmp/downloads"))
        self.assertIsNone(task.custom_filename)
        self.assertEqual(task.timeout, 30)
    
    def test_empty_url_raises_error(self):
        with self.assertRaises(ValueError):
            DownloadTask(url="", output_dir=Path("/tmp"))


class TestDownloadResult(unittest.TestCase):
    def test_successful_result(self):
        result = DownloadResult(
            url="https://example.com/paper.pdf",
            success=True,
            output_path=Path("/tmp/paper.pdf"),
            duration=5.2
        )
        self.assertTrue(result.success)
        self.assertIsNone(result.error)
        self.assertEqual(result.duration, 5.2)
    
    def test_failed_result(self):
        result = DownloadResult(
            url="https://example.com/paper.pdf",
            success=False,
            error="Connection timeout",
            duration=30.0
        )
        self.assertFalse(result.success)
        self.assertEqual(result.error, "Connection timeout")


class TestBatchDownloadReport(unittest.TestCase):
    def test_empty_report(self):
        report = BatchDownloadReport()
        self.assertEqual(report.total, 0)
        self.assertEqual(report.successful, 0)
        self.assertEqual(report.failed, 0)
        self.assertEqual(report.success_rate(), 0.0)
    
    def test_add_results(self):
        report = BatchDownloadReport()
        
        # Add successful result
        report.add_result(DownloadResult(
            url="https://example.com/1.pdf",
            success=True,
            duration=2.0
        ))
        
        # Add failed result
        report.add_result(DownloadResult(
            url="https://example.com/2.pdf",
            success=False,
            error="Not found",
            duration=1.0
        ))
        
        self.assertEqual(report.total, 2)
        self.assertEqual(report.successful, 1)
        self.assertEqual(report.failed, 1)
        self.assertEqual(report.success_rate(), 50.0)
        self.assertEqual(report.total_duration, 3.0)
    
    def test_report_string_representation(self):
        report = BatchDownloadReport()
        report.add_result(DownloadResult(
            url="https://example.com/1.pdf",
            success=True,
            duration=1.0
        ))
        report.add_result(DownloadResult(
            url="https://example.com/2.pdf",
            success=False,
            error="Error",
            duration=1.0
        ))
        
        report_str = str(report)
        self.assertIn("BATCH DOWNLOAD REPORT", report_str)
        self.assertIn("Total tasks:      2", report_str)
        self.assertIn("Successful:       1", report_str)
        self.assertIn("Failed:           1", report_str)


class TestRateLimiter(unittest.TestCase):
    def test_rate_limiter_initialization(self):
        limiter = RateLimiter(delay=1.0)
        self.assertEqual(limiter.delay, 1.0)
    
    @patch('time.time')
    @patch('time.sleep')
    def test_rate_limiting_enforced(self, mock_sleep, mock_time):
        mock_time.side_effect = [0, 0.5]  # Second request comes 0.5s after first
        
        limiter = RateLimiter(delay=1.0)
        
        # First request - no waiting
        limiter.wait_if_needed("https://example.com/1")
        mock_sleep.assert_not_called()
        
        # Second request to same domain - should wait
        limiter.wait_if_needed("https://example.com/2")
        mock_sleep.assert_called_once()
        # Should sleep for remaining 0.5 seconds
        self.assertAlmostEqual(mock_sleep.call_args[0][0], 0.5, places=1)


class TestBatchDownloader(unittest.TestCase):
    @patch('strategies.batch_downloader.download_article_pdf')
    def test_download_single_success(self, mock_download):
        """Test successful single download."""
        mock_download.return_value = None
        
        downloader = BatchDownloader(max_workers=1)
        task = DownloadTask(
            url="https://example.com/paper.pdf",
            output_dir=Path("/tmp/downloads")
        )
        
        result = downloader.download_single(task)
        
        self.assertTrue(result.success)
        self.assertIsNone(result.error)
        self.assertGreater(result.duration, 0)
        mock_download.assert_called_once()
    
    @patch('strategies.batch_downloader.download_article_pdf')
    def test_download_single_failure(self, mock_download):
        """Test failed single download."""
        mock_download.side_effect = Exception("Download failed")
        
        downloader = BatchDownloader(max_workers=1)
        task = DownloadTask(
            url="https://example.com/paper.pdf",
            output_dir=Path("/tmp/downloads")
        )
        
        result = downloader.download_single(task)
        
        self.assertFalse(result.success)
        self.assertIsNotNone(result.error)
        self.assertIn("Download failed", result.error)
    
    @patch('strategies.batch_downloader.download_article_pdf')
    def test_batch_download(self, mock_download):
        """Test batch download with multiple tasks."""
        mock_download.return_value = None
        
        downloader = BatchDownloader(max_workers=2)
        tasks = [
            DownloadTask(url=f"https://example.com/{i}.pdf", output_dir=Path("/tmp"))
            for i in range(3)
        ]
        
        report = downloader.download_batch(tasks, show_progress=False)
        
        self.assertEqual(report.total, 3)
        self.assertEqual(report.successful, 3)
        self.assertEqual(report.failed, 0)
        self.assertEqual(mock_download.call_count, 3)


class TestURLFileReading(unittest.TestCase):
    """Tests for URL file reading utilities."""
    
    @patch('pathlib.Path.exists')
    def test_file_not_found(self, mock_exists):
        """Test handling of non-existent file."""
        from strategies.utils import read_urls_from_file
        
        mock_exists.return_value = False
        
        with self.assertRaises(FileNotFoundError):
            read_urls_from_file(Path("nonexistent.txt"))


class TestConvenienceFunction(unittest.TestCase):
    @patch('strategies.batch_downloader.BatchDownloader')
    def test_download_from_url_list(self, mock_downloader_class):
        """Test the convenience function."""
        mock_downloader = Mock()
        mock_downloader.download_batch.return_value = BatchDownloadReport()
        mock_downloader_class.return_value = mock_downloader
        
        urls = ["https://example.com/1.pdf", "https://example.com/2.pdf"]
        output_dir = Path("/tmp/downloads")
        
        report = download_from_url_list(
            urls=urls,
            output_dir=output_dir,
            max_workers=3,
            timeout=30
        )
        
        # Verify downloader was created with correct settings
        mock_downloader_class.assert_called_once_with(
            max_workers=3,
            continue_on_error=True
        )
        
        # Verify download_batch was called
        mock_downloader.download_batch.assert_called_once()
        call_args = mock_downloader.download_batch.call_args
        tasks = call_args[0][0]
        
        # Verify tasks were created correctly
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0].url, "https://example.com/1.pdf")
        self.assertEqual(tasks[1].url, "https://example.com/2.pdf")


if __name__ == "__main__":
    unittest.main()
