#!/usr/bin/env bash
source /mnt/c/Users/hp/movielens-bigdata-p4/env.sh > /dev/null 2>&1
echo "--- daemons ---"
jps 2>/dev/null | grep -E 'NodeManager|ResourceManager|DataNode|NameNode' || echo "some daemons missing"
echo "--- apps (all states) ---"
timeout 20 yarn application -list -appStates ALL 2>/dev/null | sed -n '3,12p'
echo "--- node ---"
timeout 20 yarn node -list 2>/dev/null | tail -3
echo "--- ls /user/p4 ---"
timeout 20 hdfs dfs -ls /user/p4/ 2>&1 | sed -n '1,20p'
