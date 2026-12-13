#!/usr/bin/env bash
source /mnt/c/Users/hp/movielens-bigdata-p4/env.sh > /dev/null 2>&1
echo "=== log dir ==="
ls -la /opt/hadoop-3.4.2/logs/ 2>/dev/null
echo "=== newest logs ==="
for f in $(ls -t /opt/hadoop-3.4.2/logs/*.log 2>/dev/null | head -4); do
    echo "--- $f ---"
    tail -25 "$f"
done
