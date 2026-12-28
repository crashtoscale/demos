\pset pager off
\echo '--- Sample row (id 1234) ---'
SELECT id, author_id, published_at, data FROM content WHERE id = 1234;
DROP INDEX IF EXISTS content_data_gin;
\echo '--- Find one article by headline inside JSONB, NO index ---'
EXPLAIN (ANALYZE, COSTS OFF) SELECT id FROM content WHERE data @> '{"headline":"Headline number 1234567"}';
CREATE INDEX content_data_gin ON content USING GIN (data jsonb_path_ops);
ANALYZE content;
\echo '--- Same query WITH the GIN index ---'
EXPLAIN (ANALYZE, COSTS OFF) SELECT id FROM content WHERE data @> '{"headline":"Headline number 1234567"}';
\echo '--- Index size ---'
SELECT pg_size_pretty(pg_relation_size('content_data_gin')) AS gin_index_size;
