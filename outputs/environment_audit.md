# Environment Audit — MovieLens P4 Big Data Project

**Audit date:** 2026-12-03  
**Auditor:** Automated environment inspection (Phase 1)  
**Machine hostname:** Sahas (WSL2)

---

## 1. Operating System

| Item | Value |
|---|---|
| Host OS | Windows 11 (build 10.0.26300.9974) |
| WSL version | 2.7.3.0 (WSL2, kernel 6.6.114.1-microsoft-standard-WSL2) |
| WSL distro (running) | **Ubuntu-DevOps** (default) |
| WSL distro (stopped) | Ubuntu |
| Guest OS | Ubuntu 26.04 LTS (Resolute Raccoon) |
| Architecture | x86_64 |

**Note:** The prompt refers to "Ubuntu"; the actually-running distro is `Ubuntu-DevOps`. All Linux commands in this project target that distro.

### `.wslconfig` (resource limits)

```
[wsl2]
memory=4GB
processors=2
swap=2GB
localhostForwarding=true
```

## 2. Compute Resources

| Resource | Value | Status |
|---|---|---|
| RAM total | 3.8 GiB (4 GB cgroup limit) | Constrained |
| RAM available | ~3.3 GiB at audit time | OK for light YARN |
| Swap | 2.0 GiB (unused) | OK |
| CPUs | 2 | Constrained |
| Root filesystem (WSL ext4) | 941 GB reported free | **Illusion — see disk warning** |

## 3. Disk Space (CRITICAL FINDING)

| Drive | Size | Used | Free | Use% |
|---|---:|---:|---:|---:|
| **C:** (Windows system + WSL vhdx) | 202 GB | 202 GB | **0.4 GB** | **100% FULL** |
| D: | 137 GB | 126 GB | 11 GB | 93% |
| E: | 137 GB | 93 GB | **44 GB** | 68% |

**WSL virtual disk:** `C:\Users\hp\AppData\Local\wsl\{97965076-...}\ext4.vhdx` ≈ 7.3 GB, stored on **C:**.

### Disk warning

The WSL root filesystem lives in a vhdx on **C:**, which has only **0.4 GB free**. Any write larger than ~400 MB to WSL rootfs (`/opt`, `/home`, `/usr`, `/tmp`) risks filling C: and breaking Windows/WSL.

**Mitigation adopted:** All large software installs (Pig, Hive, JDK) go to **`/mnt/e/bigdata-tools/`** (E:, 44 GB free). Project repository stays small on C: (code + small outputs only). Raw dataset is never copied into the repo.

## 4. Dataset Verification

**Location:** `/mnt/c/Users/hp/ml-latest-small` (Windows: `C:\Users\hp\ml-latest-small`)  
**Size on disk:** 3.2 MB  
**Source ZIP:** `ml-latest-small.zip` (already extracted; not re-downloaded)

| File | Lines (incl. header) | Bytes | Header verified |
|---|---:|---:|---|
| ratings.csv | 100,837 | 2,483,723 | `userId,movieId,rating,timestamp` |
| movies.csv | 9,743 | 494,431 | `movieId,title,genres` |
| tags.csv | 3,684 | 118,660 | `userId,movieId,tag,timestamp` |
| links.csv | 9,743 | 197,979 | `movieId,imdbId,tmdbId` |

### Calculated statistics (actual, not hardcoded)

| Metric | Actual value |
|---|---:|
| Rating records | **100,836** |
| Unique users | **610** |
| Unique movies in ratings | 9,724 |
| Movies in catalog | **9,742** |
| Movies never rated | 18 |
| Invalid/malformed rows | 0 |
| Rating range | 0.5 – 5.0 |
| Ratings referencing missing movies | 0 |
| Duplicate movie IDs | 0 |
| `(no genres listed)` movies | 34 |

All reference figures from the problem statement (610 users / 9,742 movies / 100,836 ratings / 3,683 tags) **match actual counts exactly**. Headers, types, and referential integrity validated with Python `csv` module.

## 5. Programming Tools

| Tool | Version | Status |
|---|---|---|
| Python 3 | 3.14.4 (`/usr/bin/python3`) | Installed and working |
| pip | 25.1.1 | Installed and working |
| Java (OpenJDK) | 17.0.21.1 (`javac` 17.0.21.1) | Installed and working |
| JAVA_HOME (profile) | `/usr/lib/jvm/java-17-openjdk-amd64` | Set in `/etc/profile.d/ce06-hadoop.sh` |
| Git | 2.53.0 | Installed; identity: `Sahas2711 <sahasnagar1234@gmail.com>` |
| Maven | 3.9.12 (Windows install, callable from WSL) | Installed and working |
| Node.js | v22.23.5 | Installed (not required for Streamlit plan) |
| npm | 10.9.9 | Installed (not required) |

## 6. Big Data Tools

| Tool | Location | Status |
|---|---|---|
| **Hadoop** | `/opt/hadoop-3.4.2` (3.4.2) | **Installed, requires configuration/daemon start** |
| **HDFS** | Configured: `hdfs://localhost:9000` | **Daemons not running** (connection refused at audit time) |
| **Apache Pig** | — | **NOT INSTALLED** |
| **Apache Hive** | — | **NOT INSTALLED** |
| Beeline | — | NOT INSTALLED (ships with Hive when installed) |
| Docker | 29.1.3 (native in WSL) | Installed; running `jenkins` (64 MB) + `redis` (5 MB) containers |

### Hadoop configuration summary (already present from prior CE06 practical)

| Property | Value | Relevance |
|---|---|---|
| `fs.defaultFS` | `hdfs://localhost:9000` | Single-node HDFS |
| `dfs.replication` | 1 | Matches single DataNode |
| `dfs.blocksize` (default) | 134,217,728 (128 MB) | Default-block experiment baseline |
| `dfs.namenode.name.dir` | `/opt/hadoop-data/namenode` | Formatted 2026-10-30; last started 2026-12-02 as user `sahas` |
| `dfs.datanode.data.dir` | `/home/sahas/hadoop-datanode` | Present; last heartbeat 2026-12-02 |
| `mapreduce.framework.name` | `yarn` | MR runs on YARN |
| `mapreduce.input.fileinputformat.split.maxsize` | 33,554,432 (32 MB) | Affects split/mapper counts |
| YARN NodeManager memory | 2048 MB | Within 4 GB RAM budget |
| Map/Reduce container memory | 512 MB each (`-Xmx400m`) | Safe for small dataset |
| `dfs.permissions.enabled` | false | Simplifies single-user lab |

**Not running at audit time:** NameNode, DataNode, ResourceManager, NodeManager, JobHistoryServer.

**SSH:** `sshd` is NOT installed/running → `start-dfs.sh`/`start-yarn.sh` (SSH-based) will fail. Daemons must be started with `hdfs --daemon start ...` / `yarn --daemon start ...` (proven pattern: logs show successful daemon-mode start on 2026-12-02).

**PATH note:** `/etc/profile.d/ce06-hadoop.sh` exports `HADOOP_HOME`, `HADOOP_CONF_DIR`, `JAVA_HOME`, and PATH — but only for **login shells**. Scripts must use `bash -l` or source this file explicitly.

**Hadoop Streaming:** `hadoop-streaming-3.4.2.jar` present at `/opt/hadoop-3.4.2/share/hadoop/tools/lib/`.  
**Hadoop Examples:** `hadoop-mapreduce-examples-3.4.2.jar` present.

### Pig / Hive install feasibility check (live, 2026-12-03)

| Artifact | URL check | Size |
|---|---|---:|
| pig-0.17.0.tar.gz | `dlcdn.apache.org/pig/pig-0.17.0/` → HTTP 200 | 230,606,579 B (~220 MB) |
| apache-hive-3.1.3-bin.tar.gz | `dlcdn` → 404; `archive.apache.org` → HTTP 200 | 326,940,667 B (~312 MB) |

Internet connectivity to Apache mirrors: **confirmed working** (HTTP/2 200).

### Java compatibility assessment

| Tool | Target Java | Runs on Java 17? | Plan |
|---|---|---|---|
| Hadoop 3.4.2 | 8 / 11 / 17 | **Yes** (proven 2026-12-02) | Keep system Java 17 |
| Pig 0.17.0 | 8 (2017-era) | Risky (reflection/module errors) | Run under **JDK 8** |
| Hive 3.1.3 | 8 (official) | Known failures (metastore/datanucleus) | Run under **JDK 8** |

`sudo` requires an interactive password (no passwordless sudo) → **no apt installs**. Solution: portable Temurin/Adoptium JDK 8 tarball extracted under `/mnt/e/bigdata-tools/` and exported as `JAVA_HOME` for Pig/Hive invocations only. Hadoop daemons remain on system Java 17.

## 7. Python Libraries

| Module | Version | Status |
|---|---|---|
| pandas | 3.1.2 | PASS |
| numpy | 2.5.5 | PASS |
| matplotlib | 3.11.2 | PASS |
| seaborn | 0.13.2 | PASS |
| streamlit | 1.68.0 | PASS |
| plotly | 7.2.0 | PASS |
| uvicorn | 0.55.0 | PASS |
| fastapi | — | MISSING (not required — dashboard uses Streamlit) |

No pip installs required for the planned analytics/dashboard stack.

## 8. Docker Status

- Docker 29.1.3 running natively inside WSL (not Docker Desktop vhdx).
- Active containers: `jenkins` (64 MB), `redis` (5 MB) — user's own services; **left untouched**.
- Images on disk: ~3.5 GB (jenkins, minikube kicbase, alpine, redis) + 1.3 GB build cache.
- **Decision:** Do NOT use Docker for Hadoop/Pig/Hive. A native Hadoop already exists; pulling additional images would consume scarce RAM/C: space and violate the "lightest practical solution" policy.

## 9. Existing Project Directories

| Path | State |
|---|---|
| `C:\Users\hp\movielens-bigdata-p4` | Did **not** exist before this audit → created fresh (no overwrite risk) |
| `D:\sem7\BDA_project` (cwd) | Exists, empty |
| Other movielens dirs | None found on C:, D:, E: |

Git identity already configured globally — `git init` will work without extra config.

## 10. Component Classification

| Component | Classification |
|---|---|
| WSL2 / Ubuntu 26.04 | Installed and working |
| Python 3.14 + analytics libs | Installed and working |
| Java 17 (Hadoop runtime) | Installed and working |
| Git / Maven / Node | Installed and working |
| Hadoop 3.4.2 binaries | Installed and working |
| HDFS daemons | **Requires configuration** (start daemons; no SSH → use `--daemon` mode) |
| YARN daemons | **Requires configuration** (same) |
| Apache Pig | **Not installed** → install plan below |
| Apache Hive | **Not installed** → install plan below |
| JDK 8 for Pig/Hive | **Not installed** → portable tarball plan below |
| Docker | Installed and working (not used for this project) |
| Dataset (ml-latest-small) | Installed and verified |
| C: drive free space | **CRITICAL: 0.4 GB free** — constrains all install locations |
| Streamlit dashboard stack | Installed and working |

## 11. Installation Plan (approved scope — non-destructive)

All installs are **user-space tarball extracts to `/mnt/e/bigdata-tools/`** (44 GB free). No apt, no sudo, no system config changes, no Docker images, no OS upgrades.

| # | Component | Source | Target | ~Download | ~Extracted |
|---|---|---|---|---:|---:|
| 1 | Apache Pig 0.17.0 | `https://dlcdn.apache.org/pig/pig-0.17.0/pig-0.17.0.tar.gz` | `/mnt/e/bigdata-tools/pig-0.17.0/` | 220 MB | ~280 MB |
| 2 | Apache Hive 3.1.3 | `https://archive.apache.org/dist/hive/hive-3.1.3/apache-hive-3.1.3-bin.tar.gz` | `/mnt/e/bigdata-tools/apache-hive-3.1.3-bin/` | 312 MB | ~450 MB |
| 3 | Temurin JDK 8 (Linux x64) | Adoptium API (`api.adoptium.net`, GA latest 8) | `/mnt/e/bigdata-tools/jdk8/` | ~100 MB | ~300 MB |

**Rationale for E:** C: has 0.4 GB free (vhdx growth would fail); D: has 11 GB but is at 93%; E: has 44 GB free.

**Runtime wiring:**
- Hadoop/HDFS/YARN: system Java 17 + `/opt/hadoop-3.4.2` (unchanged).
- Pig: `JAVA_HOME=/mnt/e/bigdata-tools/jdk8`, `PIG_CLASSPATH` includes Hadoop conf.
- Hive: `JAVA_HOME=/mnt/e/bigdata-tools/jdk8`, embedded Derby metastore stored under project `outputs/` or `/mnt/e/bigdata-tools/hive-metastore` (not on C: rootfs), `HADOOP_HOME=/opt/hadoop-3.4.2`.
- Daemon startup (no SSH): `hdfs --daemon start namenode|datanode`, `yarn --daemon start resourcemanager|nodemanager`, `mapred --daemon start jobhistoryserver`.

**Risks and mitigations:**

| Risk | Mitigation |
|---|---|
| Pig 0.17 vs Hadoop 3.4 classpath (guava) conflicts | Test early in Phase 5; adjust `PIG_CLASSPATH` / `HADOOP_HOME` wiring; document any residual gaps honestly |
| Hive 3.1.3 vs Hadoop 3.4 guava conflict | Same; prefer Hadoop's guava on classpath if conflict appears |
| 4 GB RAM / 2 CPUs with YARN + JVMs | Existing configs cap NM at 2 GB, containers at 512 MB; run daemons only when needed; stop them after jobs |
| C: full | No writes >400 MB to WSL rootfs; installs on E:; repo outputs kept small |
| No SSH for start-dfs.sh | Use `--daemon start` variants exclusively |
| Docker jenkins/redis consuming RAM | Left running (user services); ~70 MB total — acceptable |

## 12. Commands Executed (Phase 1)

```bash
# System / resources
uname -a; cat /etc/os-release; free -h; df -h; nproc
cat /mnt/c/Users/hp/.wslconfig
wsl -l -v

# Dataset
ls -lah /mnt/c/Users/hp/ml-latest-small; du -sh ...
wc -l /mnt/c/Users/hp/ml-latest-small/*.csv
head -3 <each csv>
python3 <csv validation script>   # counts, ranges, referential integrity

# Tools
python3 --version; pip --version; java -version; javac -version
git --version; mvn -version; node --version; npm --version
# python module import matrix (pandas/numpy/matplotlib/seaborn/streamlit/plotly/...)

# Big data
hadoop version; hdfs dfs -ls /   # PATH missing in non-login shell; NN down → connection refused
hdfs getconf -confKey dfs.blocksize   # 134217728
cat core-site.xml hdfs-site.xml mapred-site.xml yarn-site.xml
find /opt/hadoop-3.4.2 -name '*streaming*'
ps aux | grep -i hadoop; jps
docker --version; docker ps; docker images; docker system df

# Install feasibility
curl -sI https://dlcdn.apache.org/pig/pig-0.17.0/pig-0.17.0.tar.gz          # 200, 230606579
curl -sI https://archive.apache.org/dist/hive/hive-3.1.3/apache-hive-3.1.3-bin.tar.gz  # 200, 326940667
apt-cache policy openjdk-8-jdk openjdk-11-jdk   # available but sudo locked → tarball plan
```

## 13. Errors Encountered in Phase 1

| Error | Cause | Fix |
|---|---|---|
| `head: unexpected EOF` / shell quoting errors via `wsl -e bash -c "..."` | Nested quote mangling PowerShell→WSL | Wrote audit script to temp file and executed it |
| `hadoop: command not found` in plain `wsl -e bash -c` | `/etc/profile.d` only sourced by login shells | Use `bash -l` or source profile in all project scripts |
| `hdfs dfs -ls /` → Connection refused | NameNode daemon not running | Phase 3: start daemons via `--daemon start` |
| `mvn -version` timeout (60 s) | Windows Maven on `/mnt/c` cold start | Retry with larger timeout; Maven not critical (javac+jar sufficient) |
| `du -sh /usr /var` timeout | Large trees on drvfs/rootfs | Not needed for audit; dropped |

## 14. Next Phase

**Phase 2 — Repository initialization** at `C:\Users\hp\movielens-bigdata-p4` (git init, structure, `.gitignore`, README skeleton), then **Phase 3 — HDFS**: start daemons, upload dataset, block-size experiment, mapper comparison.
