import os
import sys
import logging
from scraper.scraper import fetch_pages
from scraper.parser import parse_jobs
from pipeline.cleaner import clean
from pipeline.db import init_db, save_jobs

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

SEARCH_URL = "https://www.indeed.com/jobs?q=python+developer&l=Remote&sort=date"

def run_pipeline():
    os.makedirs("data", exist_ok=True)
    init_db()
    logger.info("=== Pipeline starting ===")
    pages = fetch_pages(SEARCH_URL, num_pages=5)
    logger.info(f"Fetched {len(pages)} pages")
    raw_jobs = []
    for html in pages:
        raw_jobs.extend(parse_jobs(html, SEARCH_URL))
    logger.info(f"Parsed {len(raw_jobs)} raw jobs")
    if not raw_jobs:
        logger.warning("No jobs parsed. Run seed_sample_data.py to test with sample data.")
        return
    clean_df = clean(raw_jobs)
    save_jobs(clean_df)
    logger.info("=== Pipeline complete ===")

if __name__ == "__main__":
    run_pipeline()
