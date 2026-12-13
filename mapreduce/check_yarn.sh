#!/usr/bin/env bash
source /mnt/c/Users/hp/movielens-bigdata-p4/env.sh > /dev/null 2>&1
echo "=== node list ==="
yarn node -list 2>&1 | tail -6
echo "=== RM log tail ==="
tail -30 /opt/hadoop-3.4.2/logs/*resourcemanager*.log 2>/dev/null | tail -30
echo "=== NM log tail ==="
tail -30 /opt/hadoop-3.4.2/logs/*nodemanager*.log 2>/dev/null | tail -30
echo "=== daemons ==="
jps 2>/dev/null | grep -E 'NodeManager|ResourceManager'
