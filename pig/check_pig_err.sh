#!/usr/bin/env bash
source /mnt/c/Users/hp/movielens-bigdata-p4/env.sh > /dev/null 2>&1
echo "=== userlogs apps ==="
ls /tmp/p4-yarn/userlogs/ 2>/dev/null
echo "=== failed task stderr ==="
for f in /tmp/p4-yarn/userlogs/application_1796283553351_0009/container_*/stderr; do
    echo "--- $f ---"
    grep -E 'ERROR|Exception|average|at org.apache.pig' "$f" | head -25
done
