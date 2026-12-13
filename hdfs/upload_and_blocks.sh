#!/usr/bin/env bash
# HDFS lab: upload ratings.csv under default and small block sizes,
# inspect blocks, and record mapper comparison inputs.
set -u
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
P4_ROOT="$(dirname "$SCRIPT_DIR")"
source "$P4_ROOT/env.sh" > /dev/null

DATASET=/mnt/c/Users/hp/ml-latest-small
OUT="$P4_ROOT/outputs"
LOGS="$OUT/execution_logs"
mkdir -p "$OUT" "$LOGS"

SMALL_BLOCK=1048576   # 1 MiB

echo "===== 1. HDFS pre-checks =====" | tee "$LOGS/hdfs_fsck_log.txt"
hdfs dfsadmin -report 2>&1 | tee -a "$LOGS/hdfs_fsck_log.txt" | sed -n '1,14p'
echo "configured dfs.blocksize: $(hdfs getconf -confKey dfs.blocksize)" | tee -a "$LOGS/hdfs_fsck_log.txt"

echo "===== 2. Default block upload ====="
hdfs dfs -mkdir -p /user/p4/default_block /user/p4/small_block
hdfs dfs -put -f "$DATASET/ratings.csv" /user/p4/default_block/
hdfs dfs -ls -h /user/p4/default_block/ | tee -a "$LOGS/hdfs_fsck_log.txt"
echo "--- fsck default_block ---" | tee -a "$LOGS/hdfs_fsck_log.txt"
hdfs fsck /user/p4/default_block/ratings.csv -files -blocks -locations 2>&1 | tee -a "$LOGS/hdfs_fsck_log.txt"

echo "===== 3. Small block upload (${SMALL_BLOCK}B) ====="
hdfs dfs -Ddfs.blocksize=$SMALL_BLOCK -put -f "$DATASET/ratings.csv" /user/p4/small_block/
hdfs dfs -ls -h /user/p4/small_block/ | tee -a "$LOGS/hdfs_fsck_log.txt"
echo "--- fsck small_block ---" | tee -a "$LOGS/hdfs_fsck_log.txt"
hdfs fsck /user/p4/small_block/ratings.csv -files -blocks -locations 2>&1 | tee -a "$LOGS/hdfs_fsck_log.txt"

echo "===== 4. Counts ====="
FILE_SIZE=$(stat -c %s "$DATASET/ratings.csv")
DEFAULT_BS=$(hdfs getconf -confKey dfs.blocksize)
DEFAULT_BLOCKS=$(hdfs fsck /user/p4/default_block/ratings.csv -files -blocks 2>/dev/null | grep -c 'blk_[0-9]*_' || true)
SMALL_BLOCKS=$(hdfs fsck /user/p4/small_block/ratings.csv -files -blocks 2>/dev/null | grep -c 'blk_[0-9]*_' || true)
echo "file_size=$FILE_SIZE default_blocksize=$DEFAULT_BS default_blocks=$DEFAULT_BLOCKS small_blocks=$SMALL_BLOCKS"

echo "$FILE_SIZE $DEFAULT_BS $DEFAULT_BLOCKS $SMALL_BLOCKS" > "$LOGS/block_counts.txt"
echo "===== DONE ====="
