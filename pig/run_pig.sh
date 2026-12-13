#!/usr/bin/env bash
# Run Pig script on HDFS data; copy results to local outputs/*.csv.
set -eu
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
P4_ROOT="$(dirname "$SCRIPT_DIR")"
source "$P4_ROOT/env.sh" > /dev/null

LOG_DIR="$P4_ROOT/outputs/execution_logs"
mkdir -p "$LOG_DIR"
LOG="$LOG_DIR/pig_run.log"

for p in pig_top20_500 pig_top20_supplementary pig_genre_stats; do
    hdfs dfs -rm -r -f "/user/p4/$p" >/dev/null 2>&1 || true
done

echo "[pig] running top20_and_genres.pig ..."
p4_pig -x mapreduce -f "$SCRIPT_DIR/top20_and_genres.pig" 2>&1 | tee "$LOG"

echo "[pig] copying results to local outputs/"
rm -f "$P4_ROOT/outputs/pig_top20_500.csv" \
      "$P4_ROOT/outputs/pig_top20_supplementary.csv" \
      "$P4_ROOT/outputs/pig_genre_stats.csv"
hdfs dfs -getmerge '/user/p4/pig_top20_500'          "$P4_ROOT/outputs/pig_top20_500.csv"
hdfs dfs -getmerge '/user/p4/pig_top20_supplementary' "$P4_ROOT/outputs/pig_top20_supplementary.csv"
hdfs dfs -getmerge '/user/p4/pig_genre_stats'         "$P4_ROOT/outputs/pig_genre_stats.csv"

echo "[pig] official >=500 rows: $(wc -l < "$P4_ROOT/outputs/pig_top20_500.csv" 2>/dev/null || echo 0)"
echo "[pig] supplementary rows: $(wc -l < "$P4_ROOT/outputs/pig_top20_supplementary.csv")"
echo "[pig] genre rows:         $(wc -l < "$P4_ROOT/outputs/pig_genre_stats.csv")"
echo "[pig] top5 supplementary:"
sed -n '1,5p' "$P4_ROOT/outputs/pig_top20_supplementary.csv"
echo "[pig] top5 genres:"
sed -n '1,5p' "$P4_ROOT/outputs/pig_genre_stats.csv"
echo "P4_PIG_RESULT success=true supplementary_rows=$(wc -l < "$P4_ROOT/outputs/pig_top20_supplementary.csv") genre_rows=$(wc -l < "$P4_ROOT/outputs/pig_genre_stats.csv")"
