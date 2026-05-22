import re
import logging
import pandas as pd

logger = logging.getLogger(__name__)

def parse_salary(raw):
    if not raw:
        return None, None
    numbers = re.findall(r"[\d,]+", raw)
    amounts = [float(n.replace(",", "")) for n in numbers]
    amounts = [a * 2080 if a < 200 else a for a in amounts]
    if len(amounts) >= 2:
        return min(amounts), max(amounts)
    elif len(amounts) == 1:
        return amounts[0], amounts[0]
    return None, None

def clean(raw_jobs):
    df = pd.DataFrame(raw_jobs)
    initial_count = len(df)
    df = df.dropna(subset=["title", "company", "url"])
    df = df.drop_duplicates(subset=["url"])
    str_cols = df.select_dtypes(include="object").columns
    df[str_cols] = df[str_cols].apply(lambda c: c.str.strip())
    df["title"] = df["title"].str.title()
    df[["salary_min", "salary_max"]] = df["salary_raw"].apply(
        lambda x: pd.Series(parse_salary(x))
    )
    df["salary_mid"] = (df["salary_min"] + df["salary_max"]) / 2
    df["scraped_at"] = pd.to_datetime(df["scraped_at"], utc=True)
    dropped = initial_count - len(df)
    logger.info(f"Cleaned: {len(df)} rows kept, {dropped} dropped")
    return df
