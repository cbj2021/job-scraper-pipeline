import os
import sqlite3
import logging
import pandas as pd

logger = logging.getLogger(__name__)
DB_PATH = os.environ.get("DB_PATH", "data/jobs.db")

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                url         TEXT UNIQUE NOT NULL,
                title       TEXT NOT NULL,
                company     TEXT NOT NULL,
                location    TEXT,
                salary_raw  TEXT,
                salary_min  REAL,
                salary_max  REAL,
                salary_mid  REAL,
                scraped_at  TEXT NOT NULL
            )
        """)
        conn.commit()
    logger.info(f"Database ready at {DB_PATH}")

def save_jobs(df):
    with sqlite3.connect(DB_PATH) as conn:
        before = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        for _, row in df.iterrows():
            try:
                conn.execute("""
                    INSERT OR IGNORE INTO jobs
                    (url, title, company, location, salary_raw,
                     salary_min, salary_max, salary_mid, scraped_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    row.get("url"), row.get("title"), row.get("company"),
                    row.get("location"), row.get("salary_raw"),
                    row.get("salary_min"), row.get("salary_max"),
                    row.get("salary_mid"), str(row.get("scraped_at"))
                ))
            except Exception as e:
                logger.warning(f"Skipped row: {e}")
        conn.commit()
        after = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        new_rows = after - before
        logger.info(f"Saved {new_rows} new jobs ({after} total in DB)")
        return new_rows

def load_all_jobs():
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql("SELECT * FROM jobs", conn)
