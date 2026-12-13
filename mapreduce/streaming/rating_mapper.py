#!/usr/bin/env python3
"""Hadoop Streaming mapper: emit (rating, 1) for each valid rating row."""
import sys

for line in sys.stdin:
    line = line.rstrip("\n")
    if not line or line.startswith("userId,"):
        continue
    parts = line.split(",", 4)
    if len(parts) < 4:
        continue
    try:
        rating = float(parts[2])
        uid = int(parts[0])
        mid = int(parts[1])
    except ValueError:
        continue
    if uid <= 0 or mid <= 0 or not (0.5 <= rating <= 5.0):
        continue
    # normalize to one decimal so 4.0 and 4 both map to "4.0"
    print("%.1f\t1" % rating)
