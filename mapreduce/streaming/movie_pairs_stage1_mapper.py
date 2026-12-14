#!/usr/bin/env python3
"""Hadoop Streaming stage-1 mapper for MoviePairs: liked ratings -> (user, movie)."""
import sys

MIN_RATING = 4.0

for line in sys.stdin:
    line = line.rstrip("\n")
    if not line or line.startswith("userId,"):
        continue
    parts = line.split(",", 4)
    if len(parts) < 4:
        continue
    try:
        uid = int(parts[0].strip())
        mid = int(parts[1].strip())
        rating = float(parts[2].strip())
    except ValueError:
        continue
    if uid <= 0 or mid <= 0:
        continue
    if rating >= MIN_RATING:
        print("%d\t%d" % (uid, mid))
