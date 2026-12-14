# Live Application Audit — MovieLens BDA Streamlit

**Audit date:** 2026-12-14
**Live URL:** https://bdaproject-ijeprbpg6z6nsvpdujtkos.streamlit.app/
**Auditor:** Buffy (coding agent)

## Method

Browser automation was not available in this environment (no Chrome/Playwright installed).
The live application could not be visually inspected. All pages below are marked NOT VERIFIED
for the live deployment. Local reproduction via `streamlit run ui/app.py` is the fallback.

## Pages

| Page | Live status | Notes |
|---|---|---|
| Dashboard Overview | NOT VERIFIED | Could not open live URL. |
| System Architecture | NOT VERIFIED | |
| Data Processing | NOT VERIFIED | |
| HDFS & MapReduce | NOT VERIFIED | |
| Movie Explorer | NOT VERIFIED | New page (to be added). |
| Recommendation Explorer | NOT VERIFIED | New page (to be added). |
| Genre Analytics | NOT VERIFIED | New page (to be added). |
| Long-tail Analytics | NOT VERIFIED | New page (to be added). |
| Decade Analytics | NOT VERIFIED | New page (to be added). |
| Apache Pig | NOT VERIFIED | |
| Apache Hive | NOT VERIFIED | |
| Visualization Gallery | NOT VERIFIED | |
| Output Explorer | NOT VERIFIED | |
| Execution Modes & Pipeline Monitor | NOT VERIFIED | |

## Blocker

No browser/Playwright available in the WSL environment; Streamlit Cloud visual verification
remains blocked. Local AppTest confirms all pages render without exceptions.

## Local reproduction

```
cd /mnt/c/Users/hp/movielens-bigdata-p4
streamlit run ui/app.py
```
EOF