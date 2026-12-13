#!/usr/bin/env bash
source /mnt/c/Users/hp/movielens-bigdata-p4/env.sh > /dev/null 2>&1
echo "=== node states (all) ==="
yarn node -list -all 2>&1 | tail -6
echo "=== RM log: unhealthy reasons ==="
grep -E 'UNHEALTHY|unhealthy|Health|health' /opt/hadoop-3.4.2/logs/hadoop-sahas-resourcemanager-Sahas.log | tail -20
echo "=== NM log: health ==="
grep -iE 'unhealthy|health|disk' /opt/hadoop-3.4.2/logs/hadoop-sahas-nodemanager-Sahas.log | tail -20
echo "=== yarn-site health props ==="
grep -A1 -E 'disk|health' /opt/hadoop-3.4.2/etc/hadoop/yarn-site.xml | grep -v '^--$' | head -30
