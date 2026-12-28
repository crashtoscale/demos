\pset pager off
CREATE INDEX content_data_gin_ops ON content USING GIN (data jsonb_ops);
ANALYZE content;
\echo '--- data->tags ? tag7 with a jsonb_ops GIN index on the whole data column ---'
EXPLAIN (ANALYZE, COSTS OFF) SELECT count(*) FROM content WHERE data->'tags' ? 'tag7';
DROP INDEX content_data_gin_ops;
CREATE INDEX content_tags_gin ON content USING GIN ((data->'tags'));
ANALYZE content;
\echo '--- same query with a GIN index on the expression (data->tags) ---'
EXPLAIN (ANALYZE, COSTS OFF) SELECT count(*) FROM content WHERE data->'tags' ? 'tag7';
DROP INDEX content_tags_gin;
