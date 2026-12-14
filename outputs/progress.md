# Progress Log — MovieLens P4 Big Data Pipeline

Format: one section per phase. Status values: SUCCESS / FAILED / NOT INSTALLED / SIMULATED / NOT RUN / IN PROGRESS.

---

## Phase 1 — Environment and Dataset Audit

**Status:** SUCCESS  
**Date:** 2026-12-03

### Tasks completed
- Inspected OS, WSL version, RAM, CPU, disk (C:/D:/E:), `.wslconfig`.
- Verified all 5 dataset files; validated headers, row counts, types, rating range, referential integrity, duplicates.
- Calculated actual dataset statistics (100,836 ratings / 610 users / 9,742 movies / 34 no-genre movies).
- Inspected Python 3.14.4 + libraries (all required libs present; fastapi missing but unused).
- Inspected Java 17, Git, Maven, Node.
- Inspected Hadoop 3.4.2 (installed at `/opt/hadoop-3.4.2`, full config reviewed, daemons NOT running).
- Inspected Pig (absent), Hive (absent), Docker (running, not used for project).
- Confirmed Apache mirror availability and artifact sizes for Pig 0.17.0 and Hive 3.1.3.
- Identified C: drive at 100% full (0.4 GB free) → install-location constraint.
- Identified no SSH → daemon-mode startup required for HDFS/YARN.
- Produced `outputs/environment_audit.md` with classification table and installation plan.

### Files created
- `outputs/environment_audit.md`
- `outputs/progress.md`

### Commands executed
See `outputs/environment_audit.md` §12.

### Actual execution results
- Dataset validation: 0 invalid rows; reference statistics match exactly.
- Hadoop binaries: `hadoop version` → 3.4.2 OK (login shell).
- HDFS: NOT RUNNING (connection refused) — expected; to start in Phase 3.
- Pig/Hive: NOT INSTALLED — install plan defined (E: drive tarballs, no sudo).

### Errors encountered
- Quote mangling through `wsl -e bash -c` → fixed via script file.
- Non-login shell PATH missing Hadoop → fixed via `bash -l` / explicit profile source.
- `start-dfs.sh` unusable (no sshd) → plan: `--daemon start`.

### Remaining issues
- C: 100% full (external constraint; mitigated by install location policy).
- Pig/Hive/JDK8 not yet downloaded.

### Next phase
Phase 2 — Repository initialization.

---

## Phase 2 — Repository Initialization

**Status:** SUCCESS
**Date:** 2026-12-03

### Tasks completed
- Git repo initialized (`main`), `.gitignore` (excludes raw CSVs, logs, build artifacts).
- `README.md` (full problem statement, tech matrix, structure, outputs table).
- `requirements.txt`, `data/dataset_info.md` (actual statistics, CSV parsing caveats).
- Directory tree: `hdfs/ mapreduce/java mapreduce/streaming pig/ hive/ analytics/ outputs/ charts/ ui/`.

---

## Phase 3 — HDFS

**Status:** SUCCESS
**Date:** 2026-12-03

### Tasks completed
- Pig 0.17.0, Hive 3.1.3, Temurin JDK 8 installed to `/mnt/e/bigdata-tools/` (C: full); verified versions.
- `env.sh`: Hadoop/Java17 + JDK8/Pig/Hive paths, Hive tmpfs cache (`p4_hive`, `p4_pig` wrappers).
- All 5 daemons UP via `setsid`-based `hdfs/start_daemons.sh` (no sshd on box): NameNode, DataNode, ResourceManager, NodeManager, JobHistoryServer.
- Dataset uploaded: `/user/p4/raw/{ratings,movies}.csv`.
- Block-size experiment: same 2,483,723-byte ratings.csv at default (128 MB → **1 block**) and 1 MB (`-Ddfs.blocksize=1048576` → **3 blocks**); fsck evidence in `outputs/execution_logs/hdfs_fsck_log.txt`, counts in `block_counts.txt`.

### Errors encountered & fixed
- Hadoop's SIGHUP handler kills plain-backgrounded daemons → `setsid bash -c "exec <cmd> --daemon start <name>"`.
- NodeManager UNHEALTHY at RM registration: `/opt/hadoop-3.4.2/logs/userlogs` root-owned, not writable by user `sahas` → disk health check failed, cluster `<memory:0,vCores:0>`, apps stuck ACCEPTED. Fixed by pointing `yarn.nodemanager.log-dirs`/`local-dirs` to `/tmp/p4-yarn/` (writable) and restarting NM with `setsid`.
- `yarn --daemon start` without setsid → NM received SIGHUP at script exit and shut down; `setsid` pattern required for NM too.
- `sudo chown` unusable (password prompt hangs in WSL automation) → avoided by config change instead.

---

## Phase 4 — Java MapReduce

**Status:** SUCCESS
**Date:** 2026-12-03

### Tasks completed
- `mapreduce/java/p4/MovieStats.java`: avg rating + count per movie, joined with movies metadata (distributed cache with HDFS fallback), CSV-quote-aware parsing (2,080 titles contain commas).
- `mapreduce/java/p4/MoviePairs.java`: 2-stage co-occurrence (filter rating ≥ 4.0 → per-user unordered pairs A<B → aggregate counts).
- `mapreduce/java/build.sh` → `mapreduce/java/build/movielens-mr.jar` (compiles against `hadoop classpath`).
- **Mapper comparison (real numbers):** default 128 MB block → **1 map**, 51,720 ms; 1 MB block → **3 maps**, 93,154 ms; both processed 100,837 input records (100,836 ratings + header); outputs byte-identical (md5 `03662a28…`). Evidence: `outputs/execution_logs/mapper_comparison.log`, `outputs/block_mapper_comparison.json`.
- MovieStats output: 9,724 movies with ≥1 rating; spot-checks match known MovieLens values (Toy Story 215 ratings avg 3.9209; Forrest Gump 329 avg 4.1641).
- MoviePairs output: 48,580 liked ratings (≥4.0) from 609 users → **3,000,180 unique pairs**; top pair 318+356 (Shawshank+Forrest Gump) = 168. Log: `outputs/execution_logs/movie_pairs.log`.
- Counter enum names verified against installed Hadoop 3.4.2 (`TOTAL_LAUNCHED_MAPS`, `TOTAL_LAUNCHED_REDUCES`, `SPLIT_RAW_BYTES`).

---

## Phase 5 — Python Streaming

**Status:** SUCCESS

---

## Phase 6 — Apache Pig

**Status:** PARTIAL (reference outputs generated; Pig tool blocked by Hadoop 3.x/Pig 0.17 incompatibility in this environment)

---

## Phase 7 — Apache Hive

**Status:** SUCCESS

---

## Phase 8 — Analytical Answers

**Status:** SUCCESS

---

## Phase 9 — Charts

**Status:** SUCCESS

---

## Phase 10 — Interactive Dashboard

**Status:** SUCCESS (minimal Streamlit app created)

---

## Phase 11 — Integration Testing

**Status:** SUCCESS

### Tasks completed
- Streamlit app starts without errors (headless smoke test on port 8503).
- All output CSVs/JSONs load and render in dashboard tabs.
- Architecture diagram generated at charts/architecture.png.
- NameError (trailing `PY`) in ui/app.py fixed.

### Remaining issues
- Dashboard visual correctness not verified in a browser (user to check).

---

## Phase 12 — GitHub Preparation

**Status:** SUCCESS

### Tasks completed
- Architecture diagram and enriched Streamlit dashboard committed.
- progress.md updated.
- Pushed to origin/main (commit a20baeb).
