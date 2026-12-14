#!/usr/bin/env bash
# Hadoop Streaming (Python): rating histogram, MovieStats, and MoviePairs.
set -eu
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
P4_ROOT="$(dirname "$SCRIPT_DIR")"
source "$P4_ROOT/env.sh" > /dev/null

STREAMING_JAR=$(ls /opt/hadoop-3.4.2/share/hadoop/tools/lib/hadoop-streaming-*.jar | head -1)
S="$SCRIPT_DIR/streaming"
LOG_DIR="$P4_ROOT/outputs/execution_logs"
mkdir -p "$LOG_DIR"
chmod +x "$S"/*.py

MOVIES_CSV="/mnt/c/Users/hp/ml-latest-small/movies.csv"

# ---------- 1. Rating histogram ----------
LOG="$LOG_DIR/streaming_rating_hist.log"
OUT="/user/p4/streaming_rating_hist"
hdfs dfs -rm -r -f "$OUT" >/dev/null 2>&1 || true
hadoop jar "$STREAMING_JAR" \
    -D mapreduce.job.reduces=1 \
    -mapper "/usr/bin/python3 rating_mapper.py" \
    -reducer "/usr/bin/python3 rating_reducer.py" \
    -file "$S/rating_mapper.py" \
    -file "$S/rating_reducer.py" \
    -input /user/p4/default_block \
    -output "$OUT" 2>&1 | tee "$LOG"
hdfs dfs -cat "$OUT/part-00000" > /tmp/p4_rating_hist.txt
TOTAL=$(awk -F'\t' '{s+=$2} END {print s}' /tmp/p4_rating_hist.txt)
echo "P4_STREAMING_HIST total_ratings=$TOTAL"
test "$TOTAL" = "100836"

# ---------- 2. MovieStats ----------
LOG="$LOG_DIR/streaming_movie_stats.log"
OUT="/user/p4/streaming_movie_stats"
hdfs dfs -rm -r -f "$OUT" >/dev/null 2>&1 || true
hadoop jar "$STREAMING_JAR" \
    -D mapreduce.job.reduces=1 \
    -mapper "/usr/bin/python3 movie_stats_mapper.py" \
    -reducer "/usr/bin/python3 movie_stats_reducer.py" \
    -file "$S/movie_stats_mapper.py" \
    -file "$S/movie_stats_reducer.py" \
    -file "$MOVIES_CSV" \
    -input /user/p4/default_block \
    -output "$OUT" 2>&1 | tee "$LOG"
hdfs dfs -getmerge "$OUT" "$P4_ROOT/outputs/streaming_movie_stats.csv"
sed -i "s/\t$//" "$P4_ROOT/outputs/streaming_movie_stats.csv"

# ---------- 3. MoviePairs ----------
# stage 1
LOG="$LOG_DIR/streaming_movie_pairs.log"
STAGE1="/user/p4/streaming_pairs_stage1"
PAIRS="/user/p4/streaming_movie_pairs"
hdfs dfs -rm -r -f "$STAGE1" "$PAIRS" >/dev/null 2>&1 || true
hadoop jar "$STREAMING_JAR" \
    -D mapreduce.job.reduces=1 \
    -mapper "/usr/bin/python3 movie_pairs_stage1_mapper.py" \
    -reducer "/usr/bin/python3 movie_pairs_stage1_reducer.py" \
    -file "$S/movie_pairs_stage1_mapper.py" \
    -file "$S/movie_pairs_stage1_reducer.py" \
    -input /user/p4/default_block \
    -output "$STAGE1" 2>&1 | tee -a "$LOG"
# stage 2
hadoop jar "$STREAMING_JAR" \
    -D mapreduce.job.reduces=1 \
    -mapper "/usr/bin/python3 movie_pairs_stage2_mapper.py" \
    -reducer "/usr/bin/python3 movie_pairs_stage2_reducer.py" \
    -file "$S/movie_pairs_stage2_mapper.py" \
    -file "$S/movie_pairs_stage2_reducer.py" \
    -input "$STAGE1" \
    -output "$PAIRS" 2>&1 | tee -a "$LOG"
hdfs dfs -getmerge "$PAIRS" "$P4_ROOT/outputs/streaming_movie_pairs.csv"
sed -i "s/\t$//" "$P4_ROOT/outputs/streaming_movie_pairs.csv"

echo "=== streaming outputs ==="
wc -l "$P4_ROOT/outputs/streaming_movie_stats.csv" "$P4_ROOT/outputs/streaming_movie_pairs.csv"
echo "P4_STREAMING_RESULT success=true"
