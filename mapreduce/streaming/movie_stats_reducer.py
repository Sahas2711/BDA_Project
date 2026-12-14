#!/usr/bin/env python3
"""Hadoop Streaming reducer for MovieStats: aggregate per movie and join metadata."""
import csv
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

MOVIES_FILE = "movies.csv"


def load_movies(path):
    result = {}
    if not os.path.exists(path):
        return result
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        try:
            next(reader)
        except StopIteration:
            return result
        for row in reader:
            if len(row) < 3:
                continue
            try:
                mid = int(row[0].strip())
            except ValueError:
                continue
            result[str(mid)] = (row[1], row[2])
    return result


def csv_quote(value):
    if value is None:
        return ""
    value = str(value)
    if ("," in value) or ('"' in value) or ("\n" in value):
        return '"' + value.replace('"', '""') + '"'
    return value


movies = load_movies(MOVIES_FILE)

current = None
count = 0
total = 0.0


def flush():
    global current, count, total
    if current is None:
        return
    title, genres = movies.get(current, ("", ""))
    avg = (total / count) if count else 0.0
    avg_str = str(Decimal(str(avg)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))
    print("%s,%s,%s,%d,%.1f,%s" % (
        current, csv_quote(title), genres, count, total, avg_str))
    current = None
    count = 0
    total = 0.0


for line in sys.stdin:
    line = line.rstrip("\n")
    if not line:
        continue
    parts = line.split("\t", 1)
    if len(parts) != 2:
        continue
    key, val = parts
    if key != current:
        flush()
        current = key
        count = 0
        total = 0.0
    try:
        total += float(val)
        count += 1
    except ValueError:
        continue

flush()
