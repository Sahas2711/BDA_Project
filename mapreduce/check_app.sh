#!/usr/bin/env bash
source /mnt/c/Users/hp/movielens-bigdata-p4/env.sh > /dev/null 2>&1
echo "=== apps ==="
yarn application -list 2>&1 | tail -5
echo "=== node ==="
yarn node -list -all 2>&1 | tail -4
echo "=== RM log tail ==="
tail -20 /opt/hadoop-3.4.2/logs/hadoop-sahas-resourcemanager-Sahas.log
echo "=== NM log tail ==="
tail -25 /opt/hadoop-3.4.2/logs/hadoop-sahas-nodemanager-Sahas.log
echo "=== userlogs ==="
ls -la /tmp/p4-yarn/userlogs/ 2>/dev/null | tail -10
