#!/usr/bin/env python3
"""Hadoop Streaming stage-2 reducer: sum counts per pair."""
import sys

current = None
total = 0


def flush():
    global current, total
    if current is None:
        return
    print("%s,%d" % (current, total))
    current = None
    total = 0


for line in sys.stdin:
    line = line.rstrip("\n")
    if not line:
        continue
    parts = line.split("\t", 1)
    if len(parts) != 2:
        continue
    key, val = parts
    if key != current and current is not None:
        flush()
    current = key
    try:
        total += int(val)
    except ValueError:
        continue

flush()
