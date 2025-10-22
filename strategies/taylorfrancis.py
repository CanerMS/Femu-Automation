"""Taylor & Francis strategy module.

This module registers strategies for `taylorfrancis.com` and `www.taylorfrancis.com`.
It tries a few techniques to extract a direct PDF URL:
- `citation_pdf_url` meta tag
- anchor tags with 'pdf' text or '/pdf/' in href
- links that contain '/doi/pdf' or '/doi/full-xml/' patterns

Note: some T&F content requires cookies or paywalls; the strategy will return
the best candidate it can find and the downloader will attempt HTTP or browser
download.

Special handling: Taylor & Francis uses Cloudflare bot protection, so we implement
human-like behavior (scrolling, mouse movements, delays) when Selenium is used.
"""

import time
import random
import logging
from typing import Optional, TYPE_CHECKING
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from .base import register_strategy
from .utils import normalize_pdf_href, ensure_pdf_suffix

if TYPE_CHECKING:
    from selenium.webdriver import Chrome

logger = logging.getLogger(__name__)

TF_HOSTS = ("taylorfrancis.com", "www.taylorfrancis.com")


@register_strategy("taylorfrancis.com")
@register_strategy("www.taylorfrancis.com")
def taylorfrancis_pdf_link(page_url: str, soup: BeautifulSoup) -> Optional[str]:
	"""Try to find a PDF link on Taylor & Francis article pages.

	Returns a fully qualified URL string or None.
	"""
	# 1) meta tag
	tag = soup.find("meta", attrs={"name": "citation_pdf_url", "content": True})
	if tag and tag.get("content"):
		return ensure_pdf_suffix(urljoin(page_url, tag["content"]))

	# 2) look for common PDF anchors
	for a in soup.select("a[href]"):
		href = a.get("href", "")
		txt = (a.get_text() or "").strip().lower()
		href_l = href.lower()

		if "/pdf/" in href_l or href_l.endswith(".pdf") or "doi/pdf" in href_l:
			return normalize_pdf_href(page_url, href)

		if "pdf" in txt and href:
			return normalize_pdf_href(page_url, href)

	# 3) as fallback, try links with /doi/full or 'Full Text' that may lead to PDF
	for a in soup.select("a[href]"):
		href = a.get("href", "")
		href_l = href.lower()
		if "/doi/full-xml/" in href_l or "/doi/full/" in href_l:
			# try to convert to pdf endpoint
			candidate = href_l.replace("/doi/full/", "/doi/pdf/")
			return normalize_pdf_href(page_url, candidate)

	return None


def simulate_human_behavior(driver: "Chrome", wait_for_cloudflare: bool = True) -> None:
	"""Simulate human-like behavior to bypass bot detection on Taylor & Francis.
	
	This function implements realistic browser interactions:
	- Random delays
	- Mouse movements
	- Scrolling patterns
	- Waiting for Cloudflare challenge
	
	Args:
		driver: Selenium WebDriver instance
		wait_for_cloudflare: Whether to wait for Cloudflare challenge to complete
	"""
	logger.info("Simulating human behavior for Taylor & Francis")
	
	try:
		# 1. Initial random delay (humans don't act instantly)
		initial_delay = random.uniform(1.5, 3.0)
		logger.debug(f"Initial delay: {initial_delay:.2f}s")
		time.sleep(initial_delay)
		
		# 2. Check for Cloudflare challenge page
		if wait_for_cloudflare:
			page_source = driver.page_source.lower()
			if "cloudflare" in page_source or "just a moment" in page_source:
				logger.info("Cloudflare challenge detected, waiting for completion...")
				
				# Wait for Cloudflare to complete (up to 15 seconds)
				max_wait = 15
				start_time = time.time()
				
				while time.time() - start_time < max_wait:
					time.sleep(1)
					current_source = driver.page_source.lower()
					
					# Check if challenge is complete
					if "cloudflare" not in current_source and "just a moment" not in current_source:
						logger.info("Cloudflare challenge completed")
						break
					
					if time.time() - start_time > max_wait:
						logger.warning("Cloudflare challenge timeout - proceeding anyway")
				
				# Extra delay after challenge
				time.sleep(random.uniform(1.0, 2.0))
		
		# 3. Simulate human scrolling behavior
		logger.debug("Simulating scroll behavior")
		_simulate_scroll(driver)
		
		# 4. Random mouse movements (move to random elements)
		logger.debug("Simulating mouse movements")
		_simulate_mouse_movements(driver)
		
		# 5. Final pause (humans read/scan the page)
		final_delay = random.uniform(0.8, 1.5)
		logger.debug(f"Final pause: {final_delay:.2f}s")
		time.sleep(final_delay)
		
		logger.info("Human behavior simulation complete")
		
	except Exception as e:
		logger.warning(f"Error during human behavior simulation: {e}")


def _simulate_scroll(driver: "Chrome") -> None:
	"""Simulate natural scrolling patterns."""
	try:
		# Get page height
		page_height = driver.execute_script("return document.body.scrollHeight")
		viewport_height = driver.execute_script("return window.innerHeight")
		
		# Scroll down in chunks (like reading)
		scroll_positions = [0]
		current_pos = 0
		
		while current_pos < page_height:
			# Random scroll distance (200-500px)
			scroll_distance = random.randint(200, 500)
			current_pos += scroll_distance
			scroll_positions.append(min(current_pos, page_height))
		
		# Perform scrolling with delays
		for pos in scroll_positions[1:]:
			driver.execute_script(f"window.scrollTo({{top: {pos}, behavior: 'smooth'}});")
			time.sleep(random.uniform(0.3, 0.8))
		
		# Scroll back to top
		time.sleep(random.uniform(0.5, 1.0))
		driver.execute_script("window.scrollTo({top: 0, behavior: 'smooth'});")
		time.sleep(random.uniform(0.3, 0.6))
		
	except Exception as e:
		logger.debug(f"Scroll simulation error: {e}")


def _simulate_mouse_movements(driver: "Chrome") -> None:
	"""Simulate mouse movements by hovering over random elements."""
	try:
		from selenium.webdriver.common.action_chains import ActionChains
		
		actions = ActionChains(driver)
		
		# Find some visible elements to hover over
		elements = driver.find_elements("css selector", "a, button, h1, h2, p")
		
		if elements:
			# Pick 2-3 random elements
			sample_size = min(random.randint(2, 3), len(elements))
			selected = random.sample(elements, sample_size)
			
			for element in selected:
				try:
					# Move to element with a small delay
					actions.move_to_element(element).perform()
					time.sleep(random.uniform(0.2, 0.5))
				except Exception:
					# Element might not be interactable, skip
					continue
	
	except Exception as e:
		logger.debug(f"Mouse movement simulation error: {e}")


def handle_taylorfrancis_with_browser(driver: "Chrome", url: str, timeout: int = 30) -> Optional[str]:
	"""Special handler for Taylor & Francis that uses human-like behavior.
	
	This function should be called from the downloader when a T&F URL is detected.
	It navigates to the page with human-like behavior and extracts the PDF link.
	
	Args:
		driver: Selenium WebDriver instance
		url: Taylor & Francis article URL
		timeout: Maximum time to wait for page load
		
	Returns:
		PDF URL if found, None otherwise
	"""
	from selenium.webdriver.support.ui import WebDriverWait
	from selenium.webdriver.support import expected_conditions as EC
	from selenium.common.exceptions import TimeoutException
	
	logger.info(f"Taylor & Francis handler: {url}")
	
	try:
		# Navigate to page
		driver.get(url)
		
		# Wait for initial page load
		try:
			WebDriverWait(driver, timeout).until(
				lambda d: d.execute_script("return document.readyState") == "complete"
			)
		except TimeoutException:
			logger.warning("Page load timeout, proceeding anyway")
		
		# Apply human-like behavior
		simulate_human_behavior(driver, wait_for_cloudflare=True)
		
		# Now try to extract PDF link
		page_source = driver.page_source
		soup = BeautifulSoup(page_source, "html.parser")
		
		pdf_url = taylorfrancis_pdf_link(url, soup)
		
		if pdf_url:
			logger.info(f"Found PDF link: {pdf_url}")
			return pdf_url
		
		# Try clicking on "View PDF" button if exists
		try:
			pdf_button = driver.find_element("css selector", "a[href*='pdf'], button:contains('PDF')")
			if pdf_button:
				logger.info("Found PDF button, clicking...")
				pdf_button.click()
				time.sleep(random.uniform(1.0, 2.0))
				
				# Check new URL or page for PDF
				new_url = driver.current_url
				if new_url != url and "/pdf/" in new_url:
					return new_url
		except Exception as e:
			logger.debug(f"No PDF button found or click failed: {e}")
		
		logger.warning("Could not extract PDF link after human simulation")
		return None
		
	except Exception as e:
		logger.error(f"Error in Taylor & Francis handler: {e}")
		return None
