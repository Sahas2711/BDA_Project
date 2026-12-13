#!/usr/bin/env bash
set -eu
source /mnt/c/Users/hp/movielens-bigdata-p4/env.sh > /dev/null

echo "=== stats output head ==="
hdfs dfs -cat '/user/p4/mr_stats/default/part-r-00000' > /tmp/p4_stats_default.txt
sed -n '1,8p' /tmp/p4_stats_default.txt
echo "=== line count ==="
wc -l < /tmp/p4_stats_default.txt

echo "=== compare default vs small ==="
hdfs dfs -cat '/user/p4/mr_stats/small/part-r-00000' > /tmp/p4_stats_small.txt
d=$(md5sum /tmp/p4_stats_default.txt | cut -d' ' -f1)
s=$(md5sum /tmp/p4_stats_small.txt | cut -d' ' -f1)
echo "default_md5=$d"
echo "small_md5=$s"
if [ "$d" = "$s" ]; then echo "IDENTICAL: OK"; else echo "MISMATCH!"; exit 1; fi

echo "=== sanity: movieId 356 (Shawshank), 296 (Fight Club) ==="
grep -E '^(356|296),' /tmp/p4_stats_default.txt
