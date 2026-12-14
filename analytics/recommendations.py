import csv, json, os, collections, heapq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'outputs')

DATA = os.environ.get('MOVIELENS_DATA', '/mnt/c/Users/hp/ml-latest-small')

movie_user = collections.defaultdict(set)
user_movies = collections.defaultdict(set)
with open(os.path.join(DATA, 'ratings.csv'), newline='', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        if float(row['rating']) >= 4.0:
            u = int(row['userId']); m = int(row['movieId'])
            movie_user[m].add(u)
            user_movies[u].add(m)

movies = {}
with open(os.path.join(DATA, 'movies.csv'), newline='', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        movies[int(row['movieId'])] = row['title']

ppath = os.path.join(ROOT, 'outputs', 'streaming_movie_pairs.csv')
if not os.path.exists(ppath):
    ppath = os.path.join(ROOT, 'outputs', 'mr_movie_pairs.csv')

# Heaps (min-heap on -co) keep top-10 co-occurrences per movie without storing all candidates.
TOP_N = 10
heaps = collections.defaultdict(list)

with open(ppath) as f:
    for line in f:
        parts = line.strip().split(',')
        if len(parts) < 3:
            continue
        try:
            a = int(parts[0]); b = int(parts[1]); co = int(parts[2])
        except ValueError:
            continue
        if a == b or co <= 0:
            continue
        ca = len(movie_user.get(a, ()))
        cb = len(movie_user.get(b, ()))
        if ca == 0 or cb == 0:
            continue
        # push to both sides, keep heap size TOP_N
        heapq.heappush(heaps[a], (co, b))
        if len(heaps[a]) > TOP_N:
            heapq.heappop(heaps[a])
        heapq.heappush(heaps[b], (co, a))
        if len(heaps[b]) > TOP_N:
            heapq.heappop(heaps[b])

N = len(user_movies)

rec_index = {}
for mid, hp in heaps.items():
    ca_mid = len(movie_user.get(mid, ()))
    # sort heap descending by co
    items = sorted(hp, reverse=True)  # (-co, other) -> most negative first? reverse gives largest -co? let's handle carefully
    # heap stores (-co, other); we want highest co first
    ordered = sorted(hp, reverse=True)  # highest co first
    seen = set()
    deduped = []
    for co, other in ordered:
        if other in seen or other == mid:
            continue
        seen.add(other)
        cb = len(movie_user.get(other, ()))
        if ca_mid == 0 or cb == 0:
            continue
        union = ca_mid + cb - co
        jaccard = co / union if union else 0.0
        lift = (co * N) / (ca_mid * cb) if ca_mid and cb else 0.0
        conf = co / ca_mid
        deduped.append({
            'movieId': other,
            'title': movies.get(other, ''),
            'co_count': co,
            'countA': ca_mid,
            'countB': cb,
            'confidence': round(conf, 6),
            'jaccard': round(jaccard, 6),
            'lift': round(lift, 6),
        })
        if len(deduped) >= TOP_N:
            break
    if deduped:
        rec_index[str(mid)] = deduped

# validation: no self recommendations
for mid, lst in rec_index.items():
    for r in lst:
        assert int(mid) != r['movieId'], f"self rec in {mid}"

out = {
    'num_users': N,
    'num_movies_with_recommendations': len(rec_index),
    'top_n': TOP_N,
    'recommendations': rec_index,
}

with open(os.path.join(OUT, 'recommendations_index.json'), 'w') as f:
    json.dump(out, f)
print('wrote recommendations_index.json', len(rec_index), 'movies')
