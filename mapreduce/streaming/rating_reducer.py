#!/usr/bin/env python3
"""Hadoop Streaming reducer: sum counts per rating value -> (rating, count)."""
import sys

current = None
count = 0

for line in sys.stdin:
    line = line.rstrip("\n")
    if not line:
        continue
    key, _, val = line.partition("\t")
    if key != current:
        if current is not None:
            print("%s\t%d" % (current, count))
        current = key
        count = 0
    try:
        count += int(val)
    except ValueError:
        continue

if current is not None:
    print("%s\t%d" % (current, count))
