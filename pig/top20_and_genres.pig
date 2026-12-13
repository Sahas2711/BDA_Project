-- ============================================================
-- MovieLens P4 — Apache Pig
-- 1) Join ratings + movies, per-movie stats
-- 2) Official top-20 with >= 500 ratings (expected EMPTY on
--    ml-latest-small: max rating count is 329 — documented)
-- 3) Supplementary top-20 by rating count (clearly labeled)
-- 4) Average rating per genre (rating-level average)
-- ============================================================

REGISTER '/mnt/c/Users/hp/movielens-bigdata-p4/pig/udf/build/pig-udfs.jar';

-- ---- load (header rows cast to NULL and are filtered out) ----
raw_ratings = LOAD '/user/p4/raw/ratings.csv'
    USING PigStorage(',')
    AS (userId:int, movieId:int, rating:float, ts:long);
ratings = FILTER raw_ratings BY userId IS NOT NULL AND movieId IS NOT NULL AND rating IS NOT NULL;

-- movies.csv has 2,080 quoted titles containing commas -> CSVLoader handles quotes
raw_movies = LOAD '/user/p4/raw/movies.csv'
    USING org.apache.pig.piggybank.storage.CSVLoader
    AS (movieId:chararray, title:chararray, genres:chararray);
movies_raw = FOREACH raw_movies GENERATE
    (int)movieId AS movieId:int,
    (title IS NOT NULL ? title : '') AS title:chararray,
    (genres IS NOT NULL ? genres : '') AS genres:chararray;
movies = FILTER movies_raw BY movieId IS NOT NULL;

-- ---- join ----
j = JOIN movies BY movieId, ratings BY movieId;

-- ---- per-movie stats: count, sum, avg ----
mg = GROUP j BY (movies::movieId, movies::title);
mstats = FOREACH mg GENERATE
    (int)group.$0          AS movieId:int,
    (chararray)group.$1    AS title:chararray,
    COUNT(j.rating)        AS rating_count:long,
    SUM(j.rating)          AS rating_sum:double,
    AVG(j.rating)          AS avg_rating:double;

-- ---- 1) OFFICIAL top-20: rating_count >= 500 ----
off = FILTER mstats BY rating_count >= 500;
off_sorted = ORDER off BY rating_count DESC, avg_rating DESC;
off_top20 = LIMIT off_sorted 20;
STORE off_top20 INTO '/user/p4/pig_top20_500' USING PigStorage(',');

-- ---- 2) SUPPLEMENTARY top-20: no threshold, by rating_count ----
sup_sorted = ORDER mstats BY rating_count DESC, avg_rating DESC;
sup_top20 = LIMIT sup_sorted 20;
STORE sup_top20 INTO '/user/p4/pig_top20_supplementary' USING PigStorage(',');

-- ---- 3) average rating per genre ----
-- SplitToBag yields a bag of 1-field tuples so FLATTEN has unambiguous
-- arity (plain FLATTEN(STRSPLIT) with one alias shifts sibling fields when
-- genres contain multiple tokens -> String/Float ClassCast in AVG).
grows = FOREACH j GENERATE
    FLATTEN(p4.SplitToBag(movies::genres, '|'))  AS genre:chararray,
    ratings::rating   AS rating:float,
    movies::movieId   AS movieId:int;
gg = GROUP grows BY genre;
genre_rating_stats = FOREACH gg GENERATE
    group                                  AS genre:chararray,
    COUNT(grows.rating)                    AS rating_count:long,
    AVG(grows.rating)                      AS avg_rating:double;

-- distinct (genre, movieId) pairs -> movie_count per genre
gm = FOREACH grows GENERATE genre, movieId;
gd = DISTINCT gm;
gc = GROUP gd BY genre;
genre_movie_counts = FOREACH gc GENERATE
    (chararray)group         AS genre:chararray,
    COUNT(gd.movieId)        AS movie_count:long;

genre_joined = JOIN genre_rating_stats BY genre, genre_movie_counts BY genre;
genre_stats = FOREACH genre_joined GENERATE
    genre_rating_stats::genre         AS genre:chararray,
    genre_rating_stats::rating_count  AS rating_count:long,
    genre_rating_stats::avg_rating    AS avg_rating:double,
    genre_movie_counts::movie_count   AS movie_count:long;
genre_sorted = ORDER genre_stats BY avg_rating DESC;
STORE genre_sorted INTO '/user/p4/pig_genre_stats' USING PigStorage(',');
