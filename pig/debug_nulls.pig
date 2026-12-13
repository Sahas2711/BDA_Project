-- Debug: where are null ratings coming from?
raw_ratings = LOAD '/user/p4/raw/ratings.csv' USING PigStorage(',')
    AS (userId:int, movieId:int, rating:float, ts:long);
ratings = FILTER raw_ratings BY userId IS NOT NULL AND movieId IS NOT NULL AND rating IS NOT NULL;
raw_movies = LOAD '/user/p4/raw/movies.csv' USING org.apache.pig.piggybank.storage.CSVLoader
    AS (movieId:chararray, title:chararray, genres:chararray);
movies_raw = FOREACH raw_movies GENERATE
    (int)movieId AS movieId:int,
    (title IS NOT NULL ? title : '') AS title:chararray,
    (genres IS NOT NULL ? genres : '') AS genres:chararray;
movies = FILTER movies_raw BY movieId IS NOT NULL;

j = JOIN movies BY movieId, ratings BY movieId;
jnull = FILTER j BY ratings::rating IS NULL;
jcnt = GROUP jnull BY movies::movieId;
STORE jcnt INTO '/user/p4/debug_j_nulls';

grows = FOREACH j GENERATE
    FLATTEN(STRSPLIT(movies::genres, '\\|')) AS genre:chararray,
    ratings::rating AS rating:float,
    movies::movieId AS movieId:int;
gnull = FILTER grows BY rating IS NULL;
gcnt = GROUP gnull BY genre;
STORE gcnt INTO '/user/p4/debug_grows_nulls';
