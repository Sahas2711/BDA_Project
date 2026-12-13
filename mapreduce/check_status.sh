#!/usr/bin/env bash
source /mnt/c/Users/hp/movielens-bigdata-p4/env.sh > /dev/null 2>&1
echo "=== applications ==="
yarn application -list 2>&1 | tail -8
echo "=== recent jobs ==="
mapred job -list 2>&1 | tail -8
