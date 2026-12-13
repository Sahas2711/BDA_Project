#!/usr/bin/env bash
# Hadoop Streaming (Python): rating-value histogram from ratings.csv.
set -eu
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
P4_ROOT="$(dirname "$SCRIPT_DIR")"
source "$P4_ROOT/env.sh" > /dev/null

STREAMING_JAR=$(ls /opt/hadoop-3.4.2/share/hadoop/tools/lib/hadoop-streaming-*.jar | head -1)
MAPPER="$SCRIPT_DIR/streaming/rating_mapper.py"
REDUCER="$SCRIPT_DIR/streaming/rating_reducer.py"
LOG_DIR="$P4_ROOT/outputs/execution_logs"
mkdir -p "$LOG_DIR"
LOG="$LOG_DIR/streaming_rating_hist.log"
OUT="/user/p4/streaming_rating_hist"

# chmod so Hadoop can ship them
chmod +x "$MAPPER" "$REDUCER"

hdfs dfs -rm -r -f "$OUT" >/dev/null 2>&1 || true

hadoop jar "$STREAMING_JAR" \
    -D mapreduce.job.reduces=1 \
    -mapper "/usr/bin/python3 rating_mapper.py" \
    -reducer "/usr/bin/python3 rating_reducer.py" \
    -file "$MAPPER" \
    -file "$REDUCER" \
    -input /user/p4/raw/ratings.csv \
    -output "$OUT" 2>&1 | tee "$LOG"

echo "=== P4_STREAMING / result ==="
hdfs dfs -cat "$OUT/part-00000" | tee /tmp/p4_rating_hist.txt
TOTAL=$(awk -F'\t' '{s+=$2} END {print s}' /tmp/p4_rating_hist.txt)
echo "=== total (must equal 100836): $TOTAL ==="
if [ "$TOTAL" = "100836" ]; then
    echo "P4_STREAMING_RESULT success=true total_ratings=$TOTAL histogram_values=$(wc -l < /tmp/p4_rating_hist.txt)"
else
    echo "P4_STREAMING_RESULT success=false total_ratings=$TOTAL"
    exit 1
fi
