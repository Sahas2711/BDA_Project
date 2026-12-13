#!/usr/bin/env bash
# Run MoviePairs (2-stage co-occurrence) on default_block ratings.
set -eu
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
P4_ROOT="$(dirname "$SCRIPT_DIR")"
source "$P4_ROOT/env.sh" > /dev/null

JAR="$P4_ROOT/mapreduce/java/build/movielens-mr.jar"
LOG_DIR="$P4_ROOT/outputs/execution_logs"
mkdir -p "$LOG_DIR"
LOG="$LOG_DIR/movie_pairs.log"
OUT="/user/p4/mr_pairs"

hdfs dfs -rm -r -f "$OUT" >/dev/null 2>&1 || true
hdfs dfs -rm -r -f "${OUT}_stage1" >/dev/null 2>&1 || true

hadoop jar "$JAR" p4.MoviePairs /user/p4/default_block "$OUT" 2>&1 | tee "$LOG"

echo "=== P4_PAIRS lines ==="
grep '^P4_PAIRS' "$LOG"

echo "=== output preview ==="
hdfs dfs -cat "$OUT/part-r-00000" > /tmp/p4_pairs.txt
sort -t, -k3,3nr /tmp/p4_pairs.txt | sed -n '1,15p'
echo "=== total pairs ==="
wc -l < /tmp/p4_pairs.txt
