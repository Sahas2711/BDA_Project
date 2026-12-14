SET hive.exec.mode.local.auto=true;
SET hive.exec.mode.local.auto.inputbytes.max=268435456;
SET mapreduce.framework.name=local;
USE movielens;

DROP TABLE IF EXISTS ratings_staging;
CREATE TABLE ratings_staging (
    userId INT,
    movieId INT,
    rating DOUBLE,
    ts BIGINT
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
TBLPROPERTIES ("skip.header.line.count"="1");

LOAD DATA LOCAL INPATH '/mnt/c/Users/hp/ml-latest-small/ratings.csv'
INTO TABLE ratings_staging;

DROP TABLE IF EXISTS movies_staging;
CREATE TABLE movies_staging (
    movieId INT,
    title STRING,
    genres STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES (
    "separatorChar" = ",",
    "quoteChar" = "\""
)
STORED AS TEXTFILE
TBLPROPERTIES ("skip.header.line.count"="1");

LOAD DATA LOCAL INPATH '/mnt/c/Users/hp/ml-latest-small/movies.csv'
INTO TABLE movies_staging;

SELECT 'ratings_staging', COUNT(*) FROM ratings_staging;
SELECT 'movies_staging', COUNT(*) FROM movies_staging;
