SET hive.exec.mode.local.auto=true;
SET hive.exec.mode.local.auto.inputbytes.max=268435456;
SET mapreduce.framework.name=local;
USE movielens;

SELECT 'ratings_staging_count' AS metric, COUNT(*) AS value FROM ratings_staging
UNION ALL
SELECT 'movies_staging_count', COUNT(*) FROM movies_staging
UNION ALL
SELECT 'partitioned_count', COUNT(*) FROM ratings_partitioned
UNION ALL
SELECT 'partition_count', COUNT(DISTINCT rating_year) FROM ratings_partitioned
UNION ALL
SELECT 'partitioned_min_year', MIN(rating_year) FROM ratings_partitioned
UNION ALL
SELECT 'partitioned_max_year', MAX(rating_year) FROM ratings_partitioned
UNION ALL
SELECT 'top_decade_rows', COUNT(*) FROM hive_top_movie_per_decade
UNION ALL
SELECT 'decade_trend_rows', COUNT(*) FROM hive_decade_trends;
