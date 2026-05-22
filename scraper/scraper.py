import time
import logging
import requests
from typing import Optional

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml",
}

def fetch_page(url, retries=3, delay=2.0):
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, headers=HEADERS, timeout=15)
            response.raise_for_status()
            time.sleep(delay)
            return response.text
        except requests.exceptions.HTTPError as e:
            if response.status_code == 429:
                wait = delay * (2 ** attempt)
                logger.warning(f"Rate limited. Waiting {wait}s...")
                time.sleep(wait)
            else:
                logger.error(f"HTTP error on attempt {attempt}: {e}")
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed on attempt {attempt}: {e}")
    logger.error(f"All {retries} attempts failed for {url}")
    return None

def fetch_pages(base_url, num_pages=5):
    pages = []
    for page in range(1, num_pages + 1):
        url = f"{base_url}&start={(page-1)*25}"
        logger.info(f"Fetching page {page}/{num_pages}: {url}")
        html = fetch_page(url)
        if html:
            pages.append(html)
    return pages
