import os
import random
import sqlite3
from datetime import datetime, timezone, timedelta

DB_PATH = "data/jobs.db"
COMPANIES = ["Google","Meta","Amazon","Microsoft","Apple","Stripe","Shopify","Netflix","Uber","Airbnb","Twilio","Datadog","Cloudflare","Palantir","Snowflake","Databricks","GitLab","Vercel","Supabase","DigitalOcean"]
TITLES = ["Senior Python Developer","Python Backend Engineer","Staff Software Engineer","Data Engineer","ML Engineer","Platform Engineer","Site Reliability Engineer","DevOps Engineer","Full Stack Engineer","API Engineer","Cloud Engineer","Analytics Engineer"]
LOCATIONS = ["Remote","New York, NY","San Francisco, CA","Seattle, WA","Austin, TX","Boston, MA","Chicago, IL","Atlanta, GA","Denver, CO","Remote (US)","Hybrid - NYC","Hybrid - SF"]
SALARY_RANGES = [(80000,110000),(100000,130000),(120000,160000),(140000,180000),(150000,200000),(160000,220000),(90000,120000),(110000,145000),(130000,170000),(170000,230000),None]

def seed(n=500):
    os.makedirs("data", exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                location TEXT,
                salary_raw TEXT,
                salary_min REAL,
                salary_max REAL,
                salary_mid REAL,
                scraped_at TEXT NOT NULL
            )
        """)
        conn.commit()
        inserted = 0
        for i in range(n):
            company  = random.choice(COMPANIES)
            title    = random.choice(TITLES)
            location = random.choice(LOCATIONS)
            sal      = random.choice(SALARY_RANGES)
            days_ago = random.randint(0, 30)
            scraped  = (datetime.now(timezone.utc) - timedelta(days=days_ago)).isoformat()
            sal_min  = sal[0] if sal else None
            sal_max  = sal[1] if sal else None
            sal_mid  = (sal_min + sal_max) / 2 if sal else None
            sal_raw  = f"${sal_min:,} - ${sal_max:,} a year" if sal else None
            try:
                conn.execute("""
                    INSERT OR IGNORE INTO jobs
                    (url, title, company, location, salary_raw, salary_min, salary_max, salary_mid, scraped_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (f"https://indeed.com/job/{company.lower().replace(' ','-')}-{i}",
                      title, company, location, sal_raw, sal_min, sal_max, sal_mid, scraped))
                inserted += 1
            except Exception as e:
                print(f"Skipped: {e}")
        conn.commit()
        total = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
    print(f"Seeded {inserted} jobs ({total} total)")
    print("Now run: python -m pipeline.reporter")

if __name__ == "__main__":
    seed(500)
