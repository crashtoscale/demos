\pset pager off
DROP INDEX IF EXISTS content_data_gin; DROP INDEX IF EXISTS content_author_idx;   -- start clean, so you can run it again
\echo '--- A sample row (one article: real columns + a JSONB document) ---'
SELECT id, author_id, published_at, jsonb_pretty(data) FROM content WHERE id = 42;
\echo '--- Query 1: tag = tag7, NO index yet ---'
EXPLAIN (ANALYZE, COSTS OFF, TIMING ON) SELECT count(*) FROM content WHERE data @> '{"tags":["tag7"]}';
\echo '--- Add a GIN index on the JSONB column ---'
\timing on
CREATE INDEX content_data_gin ON content USING GIN (data jsonb_path_ops);
\timing off
ANALYZE content;
\echo '--- Query 1 again, WITH the GIN index ---'
EXPLAIN (ANALYZE, COSTS OFF, TIMING ON) SELECT count(*) FROM content WHERE data @> '{"tags":["tag7"]}';
\echo '--- Same question written with ->> : GIN index NOT used ---'
EXPLAIN (ANALYZE, COSTS OFF, TIMING ON) SELECT count(*) FROM content WHERE data->'tags' ? 'tag7';
\echo '--- Join: articles of one author (relational column + index) ---'
CREATE INDEX content_author_idx ON content (author_id);
EXPLAIN (ANALYZE, COSTS OFF, TIMING ON) SELECT a.name, count(*) FROM content c JOIN authors a ON a.id = c.author_id WHERE a.id = 77 GROUP BY a.name;
