# Ontario College Enrolment Analytics — Sheridan Exposure & Cap-Shock Study

**Live Interactive Workbench:** https://probotisop.github.io/sheridan-enrolment-analytics/

An end-to-end AWS serverless analytics pipeline (**Amazon S3 → AWS Glue Data Catalog → Amazon Athena**), a one-page executive business case for Sheridan College's Vice-President, Enrolment Management, and an interactive static web workbench (`index.html`) deployed on GitHub Pages.

Built for **INFO50954: Applied Data Analytics with AI and Cloud Platforms 1** (Sheridan College, PDAVN).

## Business Question
> *Should Sheridan's Vice-President, Enrolment Management move part of the 2026-27 recruitment budget from international to domestic students, given how much of Sheridan's full-time enrolment now depends on international students?*

## Key Measured Findings (Amazon Athena · 624 rows · 24 Ontario colleges)
- **47.1% international share (Query 1):** Sheridan's international full-time fall share climbed from **13.3%** (2012-13) to **47.1%** (2024-25; 11,622 of 24,675 students), while domestic headcount fell from 14,832 to 13,053 (**−1,779**).
- **Outlier growth under the cap (Queries 2 & 3):** In 2024-25 (first fall under the Jan 2024 federal study-permit cap), **19 of 24** Ontario colleges lost international students (including Conestoga **−27.2%** and Seneca **−16.3%**). Sheridan gained **+676 (+6.2%)** and ranks **#14 of 24** on international share.
- **AI Claim Audit (Query 4 — Confirmed):** Sheridan posted the province's #1 largest *absolute* international gain (+676), ahead of Durham (+294) and Collège Boréal (+268), while ranking #3 by *percentage* gain.

## Interactive Web Workbench (`index.html`)
Publish directly via **GitHub Pages** (`Settings → Pages → Deploy from branch: main / root`):
1. **Executive Brief** — Full business case, interactive 13-year Sheridan share & stacked headcount chart with Jan 2024 cap marker.
2. **Sector & Quadrant Analysis** — Interactive 24-college Concentration vs. Cap-Shock quadrant scatter plot, head-to-head 13-year peer comparator with 12-year CAGRs, and sortable leaderboard with CSV export.
3. **Budget & Seat Simulator** — 3-year scenario forecast (explicitly labelled *Forecast*) with peer cap-shock presets, target share ceiling check, headcount parity, and tuition-weighted parity + CSV export.
4. **624-Row Data Explorer** — Live filter, sort, aggregate, and CSV export across the exact S3 dataset.
5. **AWS Pipeline, SQL & Audit** — Official full-color AWS SVG architecture diagram, Queries 0–4 with copyable SQL, result tables, privacy-redacted Athena console screenshots, and Appendices C & D.

## Architecture
![AWS Pipeline Architecture](assets/architecture.svg)

## Data Provenance & Governance
- **Dataset:** College Enrolment (headcount) 2024-25, Ontario Ministry of Colleges and Universities ([data.ontario.ca/dataset/college-enrolment](https://data.ontario.ca/dataset/college-enrolment))
- **Licence:** Open Government Licence – Ontario (downloaded 10 December 2026)
- **Scope:** "Status" sheet — 624 rows, aggregate counts only, zero personal information, three suppressed cells (`*`, <10) left blank.

## Repository Layout
| Path | Description |
|---|---|
| `index.html` | Self-contained GitHub Pages analytics workbench |
| `data/ontario_college_enrolment_status.csv` | Clean 624-row CSV uploaded to Amazon S3 |
| `sql/queries.sql` | Amazon Athena SQL (Check Query 0 + Queries 1–4) |
| `assets/architecture.svg` | Vector architecture diagram with official AWS SVG icons |
| `assets/icons/` | Official full-color AWS Architecture SVG icons |
| `assets/public_shots/` | Account-ID-redacted Athena console screenshots (GitHub-safe) |
| `build.py` | Reproducible Python script (DuckDB + Playwright) building `index.html` and the SLATE PDF |

## Reproducible Build
```bash
pip install duckdb pandas pillow playwright
python -m playwright install chromium
python build.py
```

## Privacy & Academic Integrity
Course briefs, raw unredacted AWS screenshots (`screenshots/`, `ss/`), and the unredacted submission PDF (`*.pdf`) are excluded via `.gitignore` so no AWS Account ID or course-only material is exposed publicly.
