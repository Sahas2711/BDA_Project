#!/usr/bin/env bash
# Run Hive scripts and export result tables to outputs/*.csv.
set -eu
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
P4_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
source "$P4_ROOT/env.sh" > /dev/null

# Hive 3.1.3 needs JDK 8 and a Hadoop conf that does not force Java 17.
export HADOOP_CONF_DIR=/tmp/p4-hadoop-hive-conf
if [ ! -d "$HADOOP_CONF_DIR" ]; then
    cp -r /opt/hadoop-3.4.2/etc/hadoop "$HADOOP_CONF_DIR"
    sed -i "s#export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64#export JAVA_HOME=/mnt/e/bigdata-tools/jdk8#" "$HADOOP_CONF_DIR/hadoop-env.sh"
fi

# Ensure Hive has the commons-collections jar required by the metastore.
if [ ! -f /tmp/p4-hive/lib/commons-collections-3.2.2.jar ]; then
    if [ ! -f /tmp/commons-collections-3.2.2.jar ]; then
        curl -sL -o /tmp/commons-collections-3.2.2.jar https://repo1.maven.org/maven2/commons-collections/commons-collections/3.2.2/commons-collections-3.2.2.jar || true
    fi
    cp /tmp/commons-collections-3.2.2.jar /tmp/p4-hive/lib/ 2>/dev/null || true
fi

# Hive local-mode jobs need more heap than the 256 MB default.
export HADOOP_HEAPSIZE=2048
# Do not put JVM flags in HIVE_OPTS; Hive passes HIVE_OPTS as CLI args.
export HIVE_OPTS="${HIVE_OPTS:-}"

LOG_DIR="$P4_ROOT/outputs/execution_logs"
mkdir -p "$LOG_DIR" "$P4_ROOT/outputs"
LOG="$LOG_DIR/hive_run.log"
: > "$LOG"

run_hql() {
    local f="$1"
    echo "[hive] running $f" | tee -a "$LOG"
    p4_hive -f "$SCRIPT_DIR/$f" 2>&1 | tee -a "$LOG"
}

run_hql 01_create_database.hql
run_hql 02_staging_tables.hql
run_hql 03_partition_ratings_by_year.hql
run_hql 04_top_movie_per_decade.hql
run_hql 05_decade_trends.hql
run_hql 06_validation_queries.hql

# Export partition summary
p4_hive -e "SET hive.exec.mode.local.auto=true; SET mapreduce.framework.name=local; USE movielens; SELECT rating_year, COUNT(*), AVG(rating) FROM ratings_partitioned GROUP BY rating_year ORDER BY rating_year;" 2>/dev/null > /tmp/p4_hive_partition.tsv
python3 - "$P4_ROOT" <<'PY'
import csv, sys
root = sys.argv[1]
with open('/tmp/p4_hive_partition.tsv') as f, open(root + '/outputs/hive_partition_summary.csv', 'w', newline='') as g:
    w = csv.writer(g)
    w.writerow(['rating_year', 'num_ratings', 'avg_rating'])
    for line in f:
        line = line.rstrip('\n')
        if not line.strip():
            continue
        w.writerow(line.split('\t'))
PY

# Export top movie per decade
p4_hive -e "SET hive.exec.mode.local.auto=true; SET mapreduce.framework.name=local; USE movielens; SELECT decade, movieId, title, release_year, num_ratings, avg_rating FROM hive_top_movie_per_decade ORDER BY decade;" 2>/dev/null > /tmp/p4_hive_top.tsv
python3 - "$P4_ROOT" <<'PY'
import csv, sys
root = sys.argv[1]
with open('/tmp/p4_hive_top.tsv') as f, open(root + '/outputs/hive_top_movie_per_decade.csv', 'w', newline='') as g:
    w = csv.writer(g)
    w.writerow(['decade', 'movieId', 'title', 'release_year', 'num_ratings', 'avg_rating'])
    for line in f:
        line = line.rstrip('\n')
        if not line.strip():
            continue
        w.writerow(line.split('\t'))
PY

# Export decade trends
p4_hive -e "SET hive.exec.mode.local.auto=true; SET mapreduce.framework.name=local; USE movielens; SELECT decade, num_ratings, avg_rating, num_movies FROM hive_decade_trends ORDER BY decade;" 2>/dev/null > /tmp/p4_hive_decade.tsv
python3 - "$P4_ROOT" <<'PY'
import csv, sys
root = sys.argv[1]
with open('/tmp/p4_hive_decade.tsv') as f, open(root + '/outputs/hive_decade_trends.csv', 'w', newline='') as g:
    w = csv.writer(g)
    w.writerow(['decade', 'num_ratings', 'avg_rating', 'num_movies'])
    for line in f:
        line = line.rstrip('\n')
        if not line.strip():
            continue
        w.writerow(line.split('\t'))
PY

echo "[hive] outputs written"
wc -l "$P4_ROOT/outputs/hive_partition_summary.csv" "$P4_ROOT/outputs/hive_top_movie_per_decade.csv" "$P4_ROOT/outputs/hive_decade_trends.csv"
echo "P4_HIVE_RESULT success=true"
