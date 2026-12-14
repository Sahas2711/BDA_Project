#!/usr/bin/env python3
"""Hadoop Streaming stage-1 reducer: per-user distinct movies -> unordered pairs."""
import sys

current_user = None
movies = set()


def flush():
    global current_user, movies
    if current_user is None:
        return
    distinct = sorted(movies)
    for i in range(len(distinct)):
        for j in range(i + 1, len(distinct)):
            print("%d,%d\t1" % (distinct[i], distinct[j]))
    current_user = None
    movies = set()


for line in sys.stdin:
    line = line.rstrip("\n")
    if not line:
        continue
    parts = line.split("\t", 1)
    if len(parts) != 2:
        continue
    user, movie = parts
    try:
        user_i = int(user)
        movie_i = int(movie)
    except ValueError:
        continue
    if user_i != current_user and current_user is not None:
        flush()
    current_user = user_i
    movies.add(movie_i)

flush()
