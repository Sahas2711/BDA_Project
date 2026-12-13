#!/usr/bin/env bash
set -eu
source /mnt/c/Users/hp/movielens-bigdata-p4/env.sh > /dev/null
for p in debug_j_nulls debug_grows_nulls; do
    hdfs dfs -rm -r -f "/user/p4/$p" >/dev/null 2>&1 || true
done
p4_pig -x mapreduce -f /mnt/c/Users/hp/movielens-bigdata-p4/pig/debug_nulls.pig 2>&1 | tail -25
echo "=== j rating nulls (groups) ==="
hdfs dfs -cat '/user/p4/debug_j_nulls/part-*' 2>/dev/null | head -5 || echo "(empty)"
echo "=== grows rating nulls (groups) ==="
hdfs dfs -cat '/user/p4/debug_grows_nulls/part-*' 2>/dev/null | head -20 || echo "(empty)"
