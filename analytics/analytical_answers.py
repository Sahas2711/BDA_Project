import csv, json, collections, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = '/mnt/c/Users/hp/ml-latest-small'
OUT = os.path.join(ROOT, 'outputs')

movies = {}
with open(DATA + '/movies.csv', newline='') as f:
    for row in csv.DictReader(f):
        movies[int(row['movieId'])] = {'title': row['title'], 'genres': row['genres']}

counts = collections.defaultdict(int)
sums = collections.defaultdict(float)
by_year = collections.defaultdict(lambda: [0, 0.0])
genre_rating = collections.defaultdict(lambda: [0, 0.0])
genre_movies = collections.defaultdict(set)

with open(DATA + '/ratings.csv', newline='') as f:
    for row in csv.DictReader(f):
        mid = int(row['movieId'])
        rt = float(row['rating'])
        yr = int(row['timestamp']) // (365*24*3600) + 1970
        # better: use datetime
        import datetime
        y = datetime.datetime.fromtimestamp(int(row['timestamp']), datetime.timezone.utc).year
        counts[mid] += 1
        sums[mid] += rt
        by_year[y][0] += 1
        by_year[y][1] += rt
        if mid in movies:
            for g in movies[mid]['genres'].split('|'):
                genre_rating[g][0] += 1
                genre_rating[g][1] += rt
                genre_movies[g].add(mid)

# top 10 by count
top_count = sorted(((mid, movies[mid]['title'], counts[mid], round(sums[mid]/counts[mid],4))
                    for mid in counts if mid in movies), key=lambda x: -x[2])[:10]

# top 10 by avg (min 50 ratings)
top_avg = sorted(((mid, movies[mid]['title'], counts[mid], round(sums[mid]/counts[mid],4))
                  for mid in counts if mid in movies and counts[mid] >= 50),
                 key=lambda x: (-x[3], -x[2]))[:10]

# genre stats
genre_stats = sorted(
    ({'genre': g, 'rating_count': v[0], 'avg_rating': round(v[1]/v[0],4),
      'movie_count': len(genre_movies[g])} for g, v in genre_rating.items()),
    key=lambda x: -x['avg_rating'])

# ratings by year
ratings_by_year = [{'year': y, 'num_ratings': v[0], 'avg_rating': round(v[1]/v[0],4)}
                   for y, v in sorted(by_year.items())]

answers = {
    'q1_top_10_movies_by_rating_count': top_count,
    'q2_top_10_movies_by_avg_rating_min50': top_avg,
    'q3_genre_stats': genre_stats,
    'q4_ratings_by_year': ratings_by_year,
    'q5_dataset_summary': {
        'num_ratings': sum(counts.values()),
        'num_users': 610,
        'num_movies': len(movies),
        'num_movies_rated': len(counts),
        'rating_range': [0.5, 5.0],
    }
}

# recommendations from pairs (top 10 by count)
pairs = []
ppath = os.path.join(ROOT, 'outputs', 'streaming_movie_pairs.csv')
if os.path.exists(ppath):
    import heapq
    top = []
    with open(ppath) as f:
        for line in f:
            parts = line.strip().split(',')
            if len(parts) >= 3:
                c = int(parts[2])
                if len(top) < 10:
                    heapq.heappush(top, (c, parts[0], parts[1]))
                elif c > top[0][0]:
                    heapq.heapreplace(top, (c, parts[0], parts[1]))
    pairs_sorted = [{'movieA': a, 'movieB': b, 'count': c} for (c, a, b) in sorted(top, reverse=True)]
    answers['q6_top_cooccurrence_pairs'] = pairs_sorted

with open(os.path.join(OUT, 'analytical_answers.json'), 'w') as f:
    json.dump(answers, f, indent=2)
print('wrote analytical_answers.json')