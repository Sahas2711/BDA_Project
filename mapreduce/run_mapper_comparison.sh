#!/usr/bin/env bash
# Run MovieStats on default-block and small-block inputs; capture mapper counts.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
P4_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
source "$P4_ROOT/env.sh" > /dev/null

JAR="$P4_ROOT/mapreduce/java/build/movielens-mr.jar"
LOG_DIR="$P4_ROOT/outputs/execution_logs"
mkdir -p "$LOG_DIR"
OUT_ROOT="/user/p4/mr_stats"
LOG="$LOG_DIR/mapper_comparison.log"
JSON="$P4_ROOT/outputs/block_mapper_comparison.json"

: > "$LOG"

run_one() {
    local label="$1" input="$2" outdir="$3"
    echo "=== $label: input=$input ===" | tee -a "$LOG"
    hadoop jar "$JAR" p4.MovieStats "$input" "$outdir" 2>&1 | tee -a "$LOG"
    echo "" | tee -a "$LOG"
}

# clean previous outputs
hdfs dfs -rm -r -f "$OUT_ROOT" >/dev/null 2>&1 || true

run_one "default_block(128MB)" "/user/p4/default_block" "$OUT_ROOT/default"
run_one "small_block(1MB)"     "/user/p4/small_block"   "$OUT_ROOT/small"

# extract P4_STATS_RESULT lines
DEFAULT_LINE=$(grep '^P4_STATS_RESULT' "$LOG" | sed -n '1p')
SMALL_LINE=$(grep '^P4_STATS_RESULT' "$LOG" | sed -n '2p')

echo "DEFAULT: $DEFAULT_LINE"
echo "SMALL:   $SMALL_LINE"

if [[ -z "$DEFAULT_LINE" || -z "$SMALL_LINE" ]]; then
    echo "ERROR: P4_STATS_RESULT lines missing" >&2
    exit 1
fi

# parse maps= and elapsed_ms=
d_maps=$(echo "$DEFAULT_LINE" | grep -o 'maps=[0-9]*' | cut -d= -f2)
d_elapsed=$(echo "$DEFAULT_LINE" | grep -o 'elapsed_ms=[0-9]*' | cut -d= -f2)
s_maps=$(echo "$SMALL_LINE" | grep -o 'maps=[0-9]*' | cut -d= -f2)
s_elapsed=$(echo "$SMALL_LINE" | grep -o 'elapsed_ms=[0-9]*' | cut -d= -f2)

cat > "$JSON" <<EOF
{
  "default_block": {
    "block_size_bytes": 134217728,
    "block_size": "128MB",
    "hdfs_blocks": 1,
    "launched_maps": $d_maps,
    "elapsed_ms": $d_elapsed,
    "input": "/user/p4/default_block"
  },
  "small_block": {
    "block_size_bytes": 1048576,
    "block_size": "1MB",
    "hdfs_blocks": 3,
    "launched_maps": $s_maps,
    "elapsed_ms": $s_elapsed,
    "input": "/user/p4/small_block"
  },
  "note": "Same 2,483,723-byte ratings.csv; only dfs.blocksize at upload differed. maps should track HDFS block count."
}
EOF

echo "JSON written: $JSON"
cat "$JSON"
