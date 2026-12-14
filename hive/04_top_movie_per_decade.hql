SET hive.exec.mode.local.auto=true;
SET hive.exec.mode.local.auto.inputbytes.max=268435456;
SET mapreduce.framework.name=local;
USE movielens;

DROP TABLE IF EXISTS hive_top_movie_per_decade;
CREATE TABLE hive_top_movie_per_decade (
    decade INT,
    movieId INT,
    title STRING,
    release_year INT,
    num_ratings BIGINT,
    avg_rating DOUBLE
)
STORED AS TEXTFILE;

WITH movie_stats AS (
    SELECT
        m.movieId AS movieId,
        m.title AS title,
        CAST(regexp_extract(m.title, '\\(([0-9]{4})\\)', 1) AS INT) AS release_year,
        COUNT(*) AS num_ratings,
        AVG(r.rating) AS avg_rating
    FROM ratings_partitioned r
    JOIN movies_staging m ON r.movieId = m.movieId
    GROUP BY m.movieId, m.title
),
ranked AS (
    SELECT
        FLOOR(ms.release_year / 10) * 10 AS decade,
        ms.movieId AS movieId,
        ms.title AS title,
        ms.release_year AS release_year,
        ms.num_ratings AS num_ratings,
        ms.avg_rating AS avg_rating,
        ROW_NUMBER() OVER (
            PARTITION BY FLOOR(ms.release_year / 10) * 10
            ORDER BY ms.avg_rating DESC, ms.num_ratings DESC
        ) AS rn
    FROM movie_stats ms
    WHERE ms.release_year IS NOT NULL
      AND ms.num_ratings >= 50
)
INSERT OVERWRITE TABLE hive_top_movie_per_decade
SELECT
    decade,
    movieId,
    title,
    release_year,
    num_ratings,
    avg_rating
FROM ranked
WHERE rn = 1
ORDER BY decade;

SELECT * FROM hive_top_movie_per_decade ORDER BY decade;
