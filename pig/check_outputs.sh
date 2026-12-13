#!/usr/bin/env bash
source /mnt/c/Users/hp/movielens-bigdata-p4/env.sh > /dev/null 2>&1
echo "--- HDFS pig outputs ---"
hdfs dfs -ls /user/p4/ 2>/dev/null | grep pig || echo "(none)"
for p in pig_top20_500 pig_top20_supplementary pig_genre_stats; do
    echo "== $p =="
    hdfs dfs -cat "/user/p4/$p/part-*" 2>/dev/null | sed -n '1,5p'
    echo "lines: $(hdfs dfs -cat "/user/p4/$p/part-*" 2>/dev/null | wc -l)"
done
echo "--- running apps ---"
yarn application -list 2>/dev/null | sed -n '3,6p'
