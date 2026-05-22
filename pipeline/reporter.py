import os
import logging
from datetime import datetime, timezone
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

try:
    from pipeline.db import load_all_jobs
except ModuleNotFoundError:
    from db import load_all_jobs

logger = logging.getLogger(__name__)
REPORTS_DIR = "reports"
PALETTE = px.colors.qualitative.Pastel

def _dark_layout(fig, title):
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color="#e2e8f0"), x=0.02),
        paper_bgcolor="#0d1a12", plot_bgcolor="#0d1a12",
        font=dict(color="#94a3b8", size=12),
        margin=dict(l=60, r=30, t=60, b=60),
    )
    fig.update_xaxes(gridcolor="#1a3020", linecolor="#1a3020")
    fig.update_yaxes(gridcolor="#1a3020", linecolor="#1a3020")
    return fig

def generate_dashboard(df):
    os.makedirs(REPORTS_DIR, exist_ok=True)
    total = len(df)
    companies = df["company"].nunique()
    median_sal = df["salary_mid"].median()
    with_salary = df["salary_mid"].notna().sum()
    locations = df["location"].nunique()
    date_str = datetime.now(timezone.utc).strftime("%B %d, %Y")
    median_str = f"${median_sal:,.0f}" if pd.notna(median_sal) else "N/A"

    def fig_html(fig):
        return fig.to_html(full_html=False, include_plotlyjs=False, config={"displayModeBar": False})

    # Chart 1 - Top companies
    counts = df["company"].value_counts().head(15).sort_values()
    f1 = go.Figure(go.Bar(
        x=counts.values, y=counts.index, orientation="h",
        marker=dict(color=counts.values, colorscale=[[0,"#0d3020"],[1,"#34d399"]], line=dict(width=0)),
        text=counts.values, textposition="outside", textfont=dict(color="#e2e8f0"),
    ))
    _dark_layout(f1, "Top 15 Hiring Companies")
    f1.update_layout(height=420, margin=dict(l=160,r=20,t=50,b=40))
    c1 = fig_html(f1)

    # Chart 2 - Salary distribution
    sal = df["salary_mid"].dropna()
    if not sal.empty:
        f2 = go.Figure(go.Histogram(x=sal, nbinsx=25, marker=dict(color="#34d399", opacity=0.8, line=dict(width=0))))
        f2.add_vline(x=sal.median(), line_dash="dash", line_color="#fbbf24", line_width=2,
                     annotation_text=f"Median ${sal.median():,.0f}", annotation_font_color="#fbbf24", annotation_position="top right")
        _dark_layout(f2, "Salary Distribution")
        f2.update_layout(height=380, margin=dict(l=60,r=20,t=50,b=50), xaxis=dict(tickprefix="$", tickformat=",.0f"))
        c2 = fig_html(f2)
    else:
        c2 = "<p style='color:#64748b;padding:40px'>No salary data available.</p>"

    # Chart 3 - Locations
    loc_counts = df["location"].dropna().value_counts().head(15).sort_values()
    f3 = go.Figure(go.Bar(
        x=loc_counts.values, y=loc_counts.index, orientation="h",
        marker=dict(color=[PALETTE[i % len(PALETTE)] for i in range(len(loc_counts))], line=dict(width=0)),
        text=loc_counts.values, textposition="outside", textfont=dict(color="#e2e8f0"),
    ))
    _dark_layout(f3, "Top Locations")
    f3.update_layout(height=420, margin=dict(l=160,r=20,t=50,b=40))
    c3 = fig_html(f3)

    # Chart 4 - Keywords
    STOPWORDS = {"and","or","the","a","an","in","of","for","to","with","at","by","from","on","is","as","be","ii","iii","i","its","&","-","/"}
    words = df["title"].dropna().str.lower().str.split().explode().str.strip("(),.")
    kw_counts = words[~words.isin(STOPWORDS)].value_counts().head(20).sort_values()
    f4 = go.Figure(go.Bar(
        x=kw_counts.values, y=kw_counts.index, orientation="h",
        marker=dict(color=kw_counts.values, colorscale=[[0,"#0d2060"],[1,"#818cf8"]], line=dict(width=0)),
        text=kw_counts.values, textposition="outside", textfont=dict(color="#e2e8f0"),
    ))
    _dark_layout(f4, "Top Title Keywords")
    f4.update_layout(height=480, margin=dict(l=160,r=20,t=50,b=40))
    c4 = fig_html(f4)

    # Chart 5 - Jobs per day
    df2 = df.copy()
    df2["date"] = pd.to_datetime(df2["scraped_at"]).dt.date
    daily = df2.groupby("date").size().reset_index(name="count")
    f5 = go.Figure()
    f5.add_trace(go.Scatter(
        x=daily["date"], y=daily["count"], mode="lines+markers",
        line=dict(color="#34d399", width=2.5),
        marker=dict(color="#34d399", size=7),
        fill="tozeroy", fillcolor="rgba(52,211,153,0.08)",
    ))
    _dark_layout(f5, "Jobs Collected Per Day")
    f5.update_layout(height=320, margin=dict(l=60,r=20,t=50,b=50))
    c5 = fig_html(f5)

    # Chart 6 - Salary by location
    sal_df = df[df["salary_mid"].notna() & df["location"].notna()].copy()
    if not sal_df.empty:
        top_locs = sal_df["location"].value_counts().head(8).index
        sal_df = sal_df[sal_df["location"].isin(top_locs)]
        f6 = go.Figure()
        for i, loc in enumerate(top_locs):
            sub = sal_df[sal_df["location"] == loc]["salary_mid"]
            f6.add_trace(go.Box(y=sub, name=loc, marker_color=PALETTE[i % len(PALETTE)], boxmean=True))
        _dark_layout(f6, "Salary by Location")
        f6.update_layout(height=400, margin=dict(l=70,r=20,t=50,b=80),
                         yaxis=dict(tickprefix="$", tickformat=",.0f"), showlegend=False,
                         xaxis=dict(tickangle=-30))
        c6 = fig_html(f6)
    else:
        c6 = "<p style='color:#64748b;padding:40px'>No salary and location data.</p>"

    html = f"""<!DOCTYPE html><html lang="en"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Job Market Dashboard</title>
<script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#070d0a;color:#e2e8f0;font-family:sans-serif}}
.header{{background:linear-gradient(135deg,#070d0a,#0d1a12);border-bottom:1px solid #1a3020;padding:28px 36px 24px}}
.badge{{display:inline-block;background:rgba(52,211,153,0.1);border:1px solid rgba(52,211,153,0.3);border-radius:20px;padding:3px 12px;font-size:11px;font-weight:600;color:#34d399;text-transform:uppercase;letter-spacing:.08em;margin-bottom:10px}}
h1{{font-size:26px;font-weight:800}}h1 span{{color:#34d399}}
.subtitle{{font-size:13px;color:#64748b;margin-top:6px}}
.date{{font-size:11px;color:#64748b;margin-top:8px}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;padding:20px 36px}}
.stat{{background:#0d1a12;border:1px solid #1a3020;border-radius:10px;padding:16px}}
.sv{{font-size:24px;font-weight:800;color:#34d399}}
.sl{{font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:.08em;margin-top:4px}}
.section{{padding:0 36px 28px}}
.section-title{{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:#64748b;margin-bottom:12px;padding-bottom:8px;border-bottom:1px solid #1a3020}}
.chart-card{{background:#0d1a12;border:1px solid #1a3020;border-radius:12px;padding:8px;margin-bottom:16px;overflow:hidden}}
.two-col{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:16px}}
footer{{text-align:center;padding:20px;font-size:11px;color:#64748b;border-top:1px solid #1a3020}}
@media(max-width:700px){{.two-col{{grid-template-columns:1fr}}.stats{{grid-template-columns:1fr 1fr}}}}
</style></head><body>
<div class="header">
  <div class="badge">📊 Live Dashboard</div>
  <h1>Job Market <span>Analytics</span></h1>
  <p class="subtitle">Python Developer roles · Scraped from public job boards</p>
  <p class="date">Updated {date_str}</p>
</div>
<div class="stats">
  <div class="stat"><div class="sv">{total:,}</div><div class="sl">Total Jobs</div></div>
  <div class="stat"><div class="sv">{companies:,}</div><div class="sl">Companies</div></div>
  <div class="stat"><div class="sv">{median_str}</div><div class="sl">Median Salary</div></div>
  <div class="stat"><div class="sv">{with_salary:,}</div><div class="sl">With Salary</div></div>
  <div class="stat"><div class="sv">{locations:,}</div><div class="sl">Locations</div></div>
</div>
<div class="section"><div class="section-title">📈 Collection Trend</div><div class="chart-card">{c5}</div></div>
<div class="section"><div class="section-title">🏢 Companies & Locations</div><div class="two-col"><div class="chart-card">{c1}</div><div class="chart-card">{c3}</div></div></div>
<div class="section"><div class="section-title">💰 Salary Analysis</div><div class="two-col"><div class="chart-card">{c2}</div><div class="chart-card">{c6}</div></div></div>
<div class="section"><div class="section-title">🔤 Title Keywords</div><div class="chart-card">{c4}</div></div>
<footer>Job Scraper Pipeline · Python · pandas · Plotly · SQLite</footer>
</body></html>"""

    path = os.path.join(REPORTS_DIR, "dashboard.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    logger.info(f"Dashboard saved -> {path}")
    return path

def export_csv(df):
    os.makedirs(REPORTS_DIR, exist_ok=True)
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    path = os.path.join(REPORTS_DIR, f"jobs_{date_str}.csv")
    df.to_csv(path, index=False)
    logger.info(f"CSV exported -> {path}")
    return path

def run_reports():
    df = load_all_jobs()
    if df.empty:
        logger.warning("No jobs in database. Run seed_sample_data.py first.")
        return
    logger.info(f"Generating reports for {len(df):,} jobs...")
    export_csv(df)
    generate_dashboard(df)
    print("Done! Open reports\\dashboard.html in your browser.")

if __name__ == "__main__":
    import logging as _logging
    _logging.basicConfig(level=_logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s")
    run_reports()
