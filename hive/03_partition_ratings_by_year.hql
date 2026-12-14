USE movielens;

SET hive.exec.mode.local.auto=true;
SET hive.exec.mode.local.auto.inputbytes.max=268435456;
SET mapreduce.framework.name=local;
SET hive.exec.dynamic.partition=true;
SET hive.exec.dynamic.partition.mode=nonstrict;

DROP TABLE IF EXISTS ratings_partitioned;
CREATE TABLE ratings_partitioned (
    userId INT,
    movieId INT,
    rating DOUBLE,
    ts BIGINT
)
PARTITIONED BY (rating_year INT)
STORED AS TEXTFILE;

INSERT OVERWRITE TABLE ratings_partitioned PARTITION (rating_year)
SELECT
    userId,
    movieId,
    rating,
    ts,
    YEAR(FROM_UNIXTIME(CAST(ts AS BIGINT))) AS rating_year
FROM ratings_staging
WHERE ts IS NOT NULL AND ts > 0;

SELECT 'partitioned_total', COUNT(*) FROM ratings_partitioned;
SHOW PARTITIONS ratings_partitioned;
