#!/usr/bin/env python3
"""Hadoop Streaming mapper for MovieStats: emit (movieId, rating)."""
import sys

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
    if uid <= 0 or mid <= 0 or rating < 0.5 or rating > 5.0:
        continue
    print("%d\t%.1f" % (mid, rating))
