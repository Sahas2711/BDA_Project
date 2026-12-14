import csv, json, os, collections, datetime, statistics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'outputs')

DATA = os.environ.get('MOVIELENS_DATA', '/mnt/c/Users/hp/ml-latest-small')

movies = {}
movie_genres = {}
with open(os.path.join(DATA, 'movies.csv'), newline='', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        mid = int(row['movieId'])
        movies[mid] = row['title']
        movie_genres[mid] = row['genres']

# rating aggregates per movie
counts = collections.defaultdict(int)
sums = collections.defaultdict(float)
ratings_list = collections.defaultdict(list)

# genre aggregates
genre_rating_count = collections.defaultdict(int)
genre_rating_sum = collections.defaultdict(float)
genre_movies = collections.defaultdict(set)

# decade aggregates (release year)
decade_ratings = collections.defaultdict(list)          # all ratings
decade_movie_stats = collections.defaultdict(dict)      # movieId -> [count, sum]
decade_movies = collections.defaultdict(set)

# long tail
all_movie_ids = set(movies.keys())
rated_movie_ids = set()

# timestamp year (supplementary)
by_year = collections.defaultdict(lambda: [0, 0.0])

# liked users (rating >= 4) for recommendations
movie_user = collections.defaultdict(set)
user_movies = collections.defaultdict(set)

with open(os.path.join(DATA, 'ratings.csv'), newline='', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        mid = int(row['movieId'])
        uid = int(row['userId'])
        rt = float(row['rating'])
        ts = int(row['timestamp'])
        counts[mid] += 1
        sums[mid] += rt
        ratings_list[mid].append(rt)
        rated_movie_ids.add(mid)
        y = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).year
        by_year[y][0] += 1
        by_year[y][1] += rt
        if mid in movie_genres:
            for g in movie_genres[mid].split('|'):
                if g and g != '(no genres listed)':
                    genre_rating_count[g] += 1
                    genre_rating_sum[g] += rt
                    genre_movies[g].add(mid)
        # release decade
        title = movies.get(mid, '')
        import re
        m = re.search(r'\((\d{4})\)', title)
        if m:
            yr = int(m.group(1))
            dec = (yr // 10) * 10
            decade_ratings[dec].append(rt)
            decade_movies[dec].add(mid)
            if mid not in decade_movie_stats[dec]:
                decade_movie_stats[dec][mid] = [0, 0.0]
            decade_movie_stats[dec][mid][0] += 1
            decade_movie_stats[dec][mid][1] += rt
        if rt >= 4.0:
            movie_user[mid].add(uid)
            user_movies[uid].add(mid)

# ---------- Q1: highest rated, min 1000 ratings ----------
def movie_rows(min_count):
    rows = []
    for mid in counts:
        if mid not in movies:
            continue
        c = counts[mid]
        if c < min_count:
            continue
        rows.append({
            'movieId': mid,
            'title': movies[mid],
            'rating_count': c,
            'avg_rating': round(sums[mid] / c, 4),
        })
    rows.sort(key=lambda x: (-x['avg_rating'], -x['rating_count']))
    return rows

q1_qualifying = movie_rows(1000)

supplementary = []
for thr in (500, 100, 50):
    r = movie_rows(thr)
    supplementary.append({'threshold': thr, 'count': len(r),
                          'movies': r[:10]})

q1 = {
    'threshold': 1000,
    'qualifying_count': len(q1_qualifying),
    'qualifying_movies': q1_qualifying,
    'supplementary_rankings': supplementary,
    'note': 'MovieLens Latest Small contains no movie with 1,000 or more ratings; '
            'the qualifying list is therefore empty. Supplementary rankings use lower '
            'thresholds and are disclosed separately.',
}

# ---------- Q2: genres ----------
genre_stats = []
for g in genre_rating_count:
    c = genre_rating_count[g]
    genre_stats.append({
        'genre': g,
        'rating_count': c,
        'weighted_avg_rating': round(genre_rating_sum[g] / c, 4),
        'movie_count': len(genre_movies[g]),
    })
quality_ranking = sorted(genre_stats, key=lambda x: (-x['weighted_avg_rating'], -x['rating_count']))
popularity_ranking = sorted(genre_stats, key=lambda x: (-x['rating_count'], -x['weighted_avg_rating']))

q2 = {
    'genre_stats': genre_stats,
    'quality_ranking': quality_ranking,
    'popularity_ranking': popularity_ranking,
}

# ---------- Q3: long tail ----------
total_movies = len(all_movie_ids)
unrated = sorted(all_movie_ids - rated_movie_ids)
one = sum(1 for mid in all_movie_ids if counts.get(mid, 0) == 1)
le5 = sum(1 for mid in all_movie_ids if counts.get(mid, 0) <= 5)
le10 = sum(1 for mid in all_movie_ids if counts.get(mid, 0) <= 10)
le50 = sum(1 for mid in all_movie_ids if counts.get(mid, 0) <= 50)

def pct(n):
    return round(100.0 * n / total_movies, 2) if total_movies else 0.0

q3 = {
    'total_movies': total_movies,
    'movies_rated': len(rated_movie_ids),
    'movies_unrated': len(unrated),
    'unrated_movie_ids': unrated,
    'exactly_one_rating': {'count': one, 'percentage': pct(one)},
    'at_most_five': {'count': le5, 'percentage': pct(le5)},
    'at_most_ten': {'count': le10, 'percentage': pct(le10)},
    'at_most_fifty': {'count': le50, 'percentage': pct(le50)},
}

# ---------- Q4: recommendations for 3 popular movies ----------
# pick top 3 by rating volume
top3 = sorted(((mid, movies[mid], counts[mid]) for mid in counts if mid in movies),
              key=lambda x: -x[2])[:3]

# load pairs
pair_counts = collections.defaultdict(int)
ppath = os.path.join(ROOT, 'outputs', 'streaming_movie_pairs.csv')
if os.path.exists(ppath):
    with open(ppath) as f:
        for line in f:
            parts = line.strip().split(',')
            if len(parts) >= 3:
                try:
                    a, b, c = int(parts[0]), int(parts[1]), int(parts[2])
                    pair_counts[(a, b)] += c
                    pair_counts[(b, a)] += c
                except ValueError:
                    pass

N = len(user_movies)

def recs_for(movie_id, top_n=5):
    out = []
    # candidate movies paired with movie_id
    cands = set()
    for (a, b) in pair_counts:
        if a == movie_id:
            cands.add(b)
    for b in cands:
        if b == movie_id:
            continue
        co = pair_counts.get((movie_id, b), 0)
        if co <= 0:
            continue
        ca = len(movie_user.get(movie_id, ()))
        cb = len(movie_user.get(b, ()))
        union = ca + cb - co
        jaccard = co / union if union else 0.0
        lift = (co * N) / (ca * cb) if ca and cb else 0.0
        conf = co / ca if ca else 0.0
        out.append({
            'movieId': b,
            'title': movies.get(b, ''),
            'co_count': co,
            'countA': ca,
            'countB': cb,
            'confidence': round(conf, 6),
            'jaccard': round(jaccard, 6),
            'lift': round(lift, 6),
        })
    out.sort(key=lambda x: (-x['co_count'], -x['confidence']))
    return out[:top_n]

q4_movies = []
for mid, title, cnt in top3:
    q4_movies.append({
        'movieId': mid,
        'title': title,
        'rating_count': cnt,
        'top5_recommendations': recs_for(mid, 5),
    })

q4 = {
    'selected_movies': q4_movies,
    'selection_basis': 'Top 3 movies by total rating count in the catalog.',
}

# ---------- Q5: decade trends ----------
decade_rows = []
for dec in sorted(decade_ratings):
    rts = decade_ratings[dec]
    mstats = decade_movie_stats[dec]
    movie_avgs = [v[1] / v[0] for v in mstats.values() if v[0] > 0]
    # highest rated movie in decade (min 1 rating; prefer >=? use all, tie-break count)
    best = None
    for mid, (c, s) in mstats.items():
        avg = s / c if c else 0.0
        key = (avg, c)
        if best is None or key > best[0]:
            best = (key, mid, movies.get(mid, ''), c, round(avg, 4))
    decade_rows.append({
        'decade': dec,
        'num_ratings': len(rts),
        'weighted_avg_rating': round(sum(rts) / len(rts), 4) if rts else 0.0,
        'unweighted_avg_of_movie_avgs': round(sum(movie_avgs) / len(movie_avgs), 4) if movie_avgs else 0.0,
        'num_movies': len(mstats),
        'median_rating': round(statistics.median(rts), 4) if rts else 0.0,
        'highest_rated_movie': {
            'movieId': best[1] if best else None,
            'title': best[2] if best else None,
            'rating_count': best[3] if best else 0,
            'avg_rating': best[4] if best else 0.0,
        },
    })

q5 = {
    'decade_trends': decade_rows,
    'primary_aggregation': 'rating-weighted average (sum of ratings / count of ratings)',
    'secondary_aggregation': 'unweighted mean of per-movie average ratings',
}

# ---------- dataset summary ----------
tags_count = 0
with open(os.path.join(DATA, 'tags.csv'), newline='', encoding='utf-8') as f:
    tags_count = sum(1 for _ in f) - 1

answers = {
    'q1_highest_rated_min_1000': q1,
    'q2_genre_ratings': q2,
    'q3_long_tail': q3,
    'q4_recommendations_for_popular_movies': q4,
    'q5_decade_trends': q5,
    'dataset_summary': {
        'num_ratings': sum(counts.values()),
        'num_users': len(user_movies) if False else 610,
        'num_movies': len(movies),
        'num_movies_rated': len(rated_movie_ids),
        'num_movies_unrated': len(all_movie_ids - rated_movie_ids),
        'num_tags': tags_count,
        'rating_range': [0.5, 5.0],
        'validation_date': datetime.date.today().isoformat(),
        'source': 'MovieLens Latest Small (ml-latest-small)',
    },
    'ratings_by_year': [{'year': y, 'num_ratings': v[0],
                        'avg_rating': round(v[1] / v[0], 4)} for y, v in sorted(by_year.items())],
}

# fix num_users from data
users = set()
with open(os.path.join(DATA, 'ratings.csv'), newline='', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        users.add(int(row['userId']))
answers['dataset_summary']['num_users'] = len(users)

with open(os.path.join(OUT, 'analytical_answers.json'), 'w') as f:
    json.dump(answers, f, indent=2)
print('wrote analytical_answers.json')
