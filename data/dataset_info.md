# Dataset Info — MovieLens Latest Small

**Source:** https://grouplens.org/datasets/movielens/  
**Archive:** `ml-latest-small.zip` (already extracted; never re-downloaded)  
**Windows path:** `C:\Users\hp\ml-latest-small`  
**WSL path:** `/mnt/c/Users/hp/ml-latest-small`

## Files

| File | Rows (incl. header) | Bytes | Schema |
|---|---:|---:|---|
| ratings.csv | 100,837 | 2,483,723 | userId,movieId,rating,timestamp |
| movies.csv | 9,743 | 494,431 | movieId,title,genres |
| tags.csv | 3,684 | 118,660 | userId,movieId,tag,timestamp |
| links.csv | 9,743 | 197,979 | movieId,imdbId,tmdbId |
| README.txt | — | 8.2 KB | documentation |

## Actual statistics (validated 2026-12-03)

| Metric | Value |
|---|---:|
| Rating records | 100,836 |
| Unique users | 610 |
| Unique movies (catalog) | 9,742 |
| Unique movies (rated) | 9,724 |
| Movies never rated | 18 |
| Rating range | 0.5 – 5.0 |
| Invalid rows | 0 |
| Duplicate movie IDs | 0 |
| `(no genres listed)` | 34 movies |
| Ratings referencing missing movies | 0 |

## Rules applied

- Original files preserved; never overwritten.
- Raw CSVs excluded from git (`.gitignore`).
- Headers skipped explicitly in every job.
- Pipe-separated genres split per genre; `(no genres listed)` handled as its own category.
- Timestamps are Unix seconds (validated parseable, range-checked).
- movieId/userId validated as integers; referential integrity checked.
