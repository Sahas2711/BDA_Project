import csv, json, os, heapq, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = '/mnt/c/Users/hp/ml-latest-small'
OUT = os.path.join(ROOT, 'outputs')

# per-movie liked counts (rating >= 4) and user sets
movie_user = collections.defaultdict(set)
user_movies = collections.defaultdict(set)
with open(DATA + '/ratings.csv', newline='') as f:
    for row in csv.DictReader(f):
        if float(row['rating']) >= 4.0:
            u = int(row['userId']); m = int(row['movieId'])
            movie_user[m].add(u)
            user_movies[u].add(m)

movies = {}
with open(DATA + '/movies.csv', newline='') as f:
    for row in csv.DictReader(f):
        movies[int(row['movieId'])] = row['title']

# top 50 pairs by co-occurrence
ppath = os.path.join(OUT, 'streaming_movie_pairs.csv')
top = []
with open(ppath) as f:
    for line in f:
        parts = line.strip().split(',')
        if len(parts) >= 3:
            c = int(parts[2])
            if len(top) < 50:
                heapq.heappush(top, (c, parts[0], parts[1]))
            elif c > top[0][0]:
                heapq.heapreplace(top, (c, parts[0], parts[1]))

N = len(user_movies)
recs = []
for (co, a, b) in sorted(top, reverse=True):
    ma, mb = int(a), int(b)
    ca = len(movie_user[ma]); cb = len(movie_user[mb])
    union = ca + cb - co
    jaccard = co / union if union else 0.0
    lift = (co * N) / (ca * cb) if ca and cb else 0.0
    recs.append({
        'movieA': ma, 'titleA': movies.get(ma, ''),
        'movieB': mb, 'titleB': movies.get(mb, ''),
        'co_count': co,
        'countA': ca, 'countB': cb,
        'jaccard': round(jaccard, 6),
        'lift': round(lift, 6),
        'confidence': round(co / ca if ca else 0.0, 6),
    })

with open(os.path.join(OUT, 'recommendations_index.json'), 'w') as f:
    json.dump({'num_users': N, 'recommendations': recs}, f, indent=2)
print('wrote recommendations_index.json', len(recs))