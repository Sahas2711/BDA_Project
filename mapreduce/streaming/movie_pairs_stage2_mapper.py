#!/usr/bin/env python3
"""Hadoop Streaming stage-2 mapper: pass through (pair, count)."""
import sys

for line in sys.stdin:
    line = line.rstrip("\n")
    if not line:
        continue
    tab = line.rfind("\t")
    if tab < 0:
        continue
    key = line[:tab]
    val = line[tab + 1:]
    try:
        int(val)
    except ValueError:
        continue
    print("%s\t%s" % (key, val))
