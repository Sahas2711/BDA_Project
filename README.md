# MovieLens P4 — Big Data Analytics & Recommendation System

End-semester project implementing HDFS, MapReduce, Apache Pig, Apache Hive, analytical questions, charts, and an interactive Streamlit dashboard on the MovieLens Latest Small dataset.

## Problem Statement

A streaming service wants popular movies and "people who liked this also liked" lists. The pipeline must:

1. **HDFS** — upload dataset, compare block sizes and mapper counts.
2. **MapReduce** — (a) average rating + count per movie; (b) co-occurrence pairs of movies rated ≥ 4 per user.
3. **Pig** — join ratings/movies, top 20 movies with ≥ 500 ratings, average rating per genre.
4. **Hive** — partition by rating year (`from_unixtime`), top-rated movie per decade (window functions).
5. **Charts** — visualize analytical results.
5. Answer five examination questions from actual data.

## Dataset

- **Source:** https://grouplens.org/datasets/movielens/ (MovieLens Latest Small, `ml-latest-small.zip`)
- **Local path (Windows):** `C:\Users\hp\ml-latest-small`
- **Local path (WSL):** `/mnt/c/Users/hp/ml-latest-small`
- **Statistics (actual):** 100,836 ratings · 610 users · 9,742 movies · 3,683 tags
- Raw CSVs are **never** committed to this repository (see `.gitignore`).

## Technologies

| Layer | Technology | Execution mode |
|---|---|---|
| Storage | Hadoop 3.4.2 HDFS (single-node) | Real (local daemons) |
| Batch | Java MapReduce on YARN | Real |
| Batch | Hadoop Streaming (Python 3) | Real |
| ETL | Apache Pig 0.17.0 | Real |
| Warehouse | Apache Hive 3.1.3 (embedded Derby) | Real |
| Analytics | Python 3.14 (pandas, numpy) | Local reference validation |
| Charts | matplotlib / plotly (300 DPI PNG) | Local |
| Dashboard | Streamlit + Plotly | Local |

## Environment Prerequisites

- Windows 11 + WSL2 (Ubuntu 26.04, 4 GB RAM / 2 CPU)
- Hadoop 3.4.2 at `/opt/hadoop-3.4.2` (Java 17)
- Pig 0.17.0, Hive 3.1.3, Temurin JDK 8 at `/mnt/e/bigdata-tools/` (see `outputs/environment_audit.md`)
- Python 3.14 with pandas, numpy, matplotlib, seaborn, streamlit, plotly
- No SSH (daemons started with `hdfs --daemon start ...`)

## Repository Structure

```
movielens-bigdata-p4/
├── README.md
├── .gitignore
├── requirements.txt
├── run_all.sh              # full pipeline (WSL)
├── run_all.ps1             # Windows entry point
├── data/dataset_info.md
├── hdfs/                   # block-size experiments + mapper comparison
├── mapreduce/
│   ├── java/               # MovieStats.java, MoviePairs.java, build.sh
│   └── streaming/          # Python mappers/reducers
├── pig/top20_and_genres.pig
├── hive/*.hql              # staging, partitions, decade windows
├── analytics/              # pipeline, recommendations, charts
├── outputs/                # results, logs, analytical_answers.json
├── charts/                 # 6 publication PNGs (300 DPI)
└── ui/app.py               # Streamlit dashboard
```

## Execution

```bash
# Full pipeline (from WSL)
bash /mnt/c/Users/hp/movielens-bigdata-p4/run_all.sh

# Or individual phases — see run_all.sh for phase selectors
bash run_all.sh env|dataset|hdfs|mr|streaming|pig|hive|analytics|charts|validate
```

Dashboard:

```bash
streamlit run ui/app.py     # http://localhost:8501
```

## Outputs

| File | Content |
|---|---|
| `outputs/mr_movie_stats.csv` | movieId, title, genres, count, sum, avg |
| `outputs/mr_movie_pairs.csv` | movieA, movieB, co-occurrence count |
| `outputs/recommendations_index.json` | confidence, Jaccard, lift per pair |
| `outputs/pig_top20_500.csv` | official ≥500-rating threshold result |
| `outputs/pig_top20_supplementary.csv` | clearly-labeled supplementary ranking |
| `outputs/pig_genre_stats.csv` | per-genre avg/count/movies |
| `outputs/hive_partition_summary.csv` | rating-year partition stats |
| `outputs/hive_top_movie_per_decade.csv` | window-function winners |
| `outputs/analytical_answers.json` | all five exam answers |
| `outputs/block_mapper_comparison.json` | block size vs mapper counts |

## Known Limitations

- MovieLens Small has no movie with ≥1,000 ratings; official thresholds are reported as zero and supplementary analyses are clearly labeled.
- Single-node HDFS (replication=1); mapper counts are small because `ratings.csv` is ~2.4 MB.
- Pig/Hive run under JDK 8 (Java 17 incompatible); Hadoop runs under Java 17.
- C: drive is nearly full — large artifacts live on E:.

## Execution Mode Disclosure

Every component's mode (REAL / SIMULATED / NOT INSTALLED / NOT RUN) is tracked in `outputs/progress.md`. No simulated result is ever presented as a distributed execution.
