-- OUR DEMO (Crash to Scale S01E06): PostgreSQL 16, synthetic trades. Not Zerodha's schema or data.
DROP TABLE IF EXISTS trades CASCADE;
CREATE TABLE trades (
  user_id    int     NOT NULL,
  trade_date date    NOT NULL,
  symbol     text    NOT NULL,
  exchange   text    NOT NULL,
  side       char(1) NOT NULL,
  qty        int     NOT NULL,
  price      numeric(12,2) NOT NULL
);
SELECT setseed(0.42);
INSERT INTO trades
SELECT (random()*99999)::int + 1,
       date '2023-04-01' + (random()*730)::int,
       'SYM' || (random()*1999)::int,
       CASE WHEN random() < 0.85 THEN 'NSE' ELSE 'BSE' END,
       CASE WHEN random() < 0.5 THEN 'B' ELSE 'S' END,
       (random()*500)::int + 1,
       round((random()*3000 + 10)::numeric, 2)
FROM generate_series(1, 20000000);
VACUUM ANALYZE trades;
SELECT count(*) AS rows, pg_size_pretty(pg_relation_size('trades')) AS table_size FROM trades;
