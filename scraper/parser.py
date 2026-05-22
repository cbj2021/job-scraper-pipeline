import logging
from bs4 import BeautifulSoup
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

def parse_jobs(html, source_url):
    soup = BeautifulSoup(html, "html.parser")
    job_cards = soup.select("div.job_seen_beacon")
    jobs = []
    for card in job_cards:
        try:
            title_el    = card.select_one("h2.jobTitle span")
            company_el  = card.select_one("span.companyName")
            location_el = card.select_one("div.companyLocation")
            salary_el   = card.select_one("div.salary-snippet-container")
            link_el     = card.select_one("h2.jobTitle a")
            job = {
                "title":      title_el.get_text(strip=True) if title_el else None,
                "company":    company_el.get_text(strip=True) if company_el else None,
                "location":   location_el.get_text(strip=True) if location_el else None,
                "salary_raw": salary_el.get_text(strip=True) if salary_el else None,
                "url":        "https://indeed.com" + link_el["href"] if link_el else None,
                "scraped_at": datetime.now(timezone.utc).isoformat(),
                "source":     source_url,
            }
            if job["title"] and job["company"]:
                jobs.append(job)
        except Exception as e:
            logger.warning(f"Failed to parse card: {e}")
            continue
    logger.info(f"Parsed {len(jobs)} jobs from page")
    return jobs
