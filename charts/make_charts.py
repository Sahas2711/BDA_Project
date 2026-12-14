import csv, json, os, collections
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'charts')
os.makedirs(OUT, exist_ok=True)
DATA = '/mnt/c/Users/hp/ml-latest-small'

# Chart 1: top 10 movies by rating count
movies = {}
with open(DATA + '/movies.csv', newline='') as f:
    for row in csv.DictReader(f):
        movies[int(row['movieId'])] = row['title']
counts = collections.Counter()
with open(DATA + '/ratings.csv', newline='') as f:
    for row in csv.DictReader(f):
        counts[int(row['movieId'])] += 1
top = counts.most_common(10)
labels = [movies[m][:30] for m, _ in top]
vals = [c for _, c in top]
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(labels[::-1], vals[::-1], color='#4C78A8')
ax.set_xlabel('Number of ratings')
ax.set_title('Top 10 Movies by Rating Count')
plt.tight_layout()
fig.savefig(os.path.join(OUT, 'top10_movies.png'), dpi=300)
plt.close(fig)

# Chart 2: avg rating per genre
genre_sum = collections.defaultdict(float)
genre_cnt = collections.defaultdict(int)
with open(DATA + '/ratings.csv', newline='') as f:
    for row in csv.DictReader(f):
        mid = int(row['movieId'])
        # find genres
        pass
# load genres
movie_genres = {}
with open(DATA + '/movies.csv', newline='') as f:
    for row in csv.DictReader(f):
        movie_genres[int(row['movieId'])] = row['genres']
with open(DATA + '/ratings.csv', newline='') as f:
    for row in csv.DictReader(f):
        mid = int(row['movieId'])
        rt = float(row['rating'])
        for g in movie_genres.get(mid, '').split('|'):
            genre_sum[g] += rt
            genre_cnt[g] += 1
genres = sorted(genre_sum, key=lambda g: genre_sum[g]/genre_cnt[g], reverse=True)
gvals = [genre_sum[g]/genre_cnt[g] for g in genres]
fig, ax = plt.subplots(figsize=(10, 6))
ax.bar(genres, gvals, color='#F58518')
ax.set_ylabel('Average rating')
ax.set_title('Average Rating per Genre')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
fig.savefig(os.path.join(OUT, 'genre_ratings.png'), dpi=300)
plt.close(fig)

# Chart 3: ratings by year
by_year = collections.defaultdict(lambda: [0, 0.0])
import datetime
with open(DATA + '/ratings.csv', newline='') as f:
    for row in csv.DictReader(f):
        y = datetime.datetime.fromtimestamp(int(row['timestamp']), datetime.timezone.utc).year
        by_year[y][0] += 1
        by_year[y][1] += float(row['rating'])
years = sorted(by_year)
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(years, [by_year[y][0] for y in years], marker='o', color='#4C78A8')
ax.set_xlabel('Year')
ax.set_ylabel('Number of ratings')
ax.set_title('Ratings per Year')
plt.tight_layout()
fig.savefig(os.path.join(OUT, 'ratings_by_year.png'), dpi=300)
plt.close(fig)

# Chart 4: decade trends from hive output
dec_path = os.path.join(ROOT, 'outputs', 'hive_decade_trends.csv')
if os.path.exists(dec_path):
    decades=[]; nums=[]; avgs=[]
    with open(dec_path, newline='') as f:
        for row in csv.DictReader(f):
            if row['decade'] in (None, '', 'NULL', 'null'):
                continue
            decades.append(int(row['decade']))
            nums.append(int(row['num_ratings']))
            avgs.append(float(row['avg_rating']))
    fig, ax1 = plt.subplots(figsize=(10, 6))
    ax1.bar(decades, nums, width=8, color='#4C78A8', alpha=0.7, label='num_ratings')
    ax1.set_xlabel('Decade'); ax1.set_ylabel('Number of ratings')
    ax2 = ax1.twinx()
    ax2.plot(decades, avgs, color='#F58518', marker='o', label='avg_rating')
    ax2.set_ylabel('Average rating')
    ax1.set_title('Decade Trends')
    plt.tight_layout()
    fig.savefig(os.path.join(OUT, 'decade_trends.png'), dpi=300)
    plt.close(fig)

print('charts done')