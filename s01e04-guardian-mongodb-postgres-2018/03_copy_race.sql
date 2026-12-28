\pset pager off
-- OUR EXAMPLE: "old" store and "new" store, a copy job, and a journalist editing mid-copy
DROP TABLE IF EXISTS old_store; DROP TABLE IF EXISTS new_store;
CREATE TABLE old_store (id bigint PRIMARY KEY, data jsonb, updated_at timestamptz);
CREATE TABLE new_store (id bigint PRIMARY KEY, data jsonb, updated_at timestamptz);
INSERT INTO old_store VALUES (101, '{"headline":"Budget 2018: first draft"}', '2018-03-01 10:00');
\echo '--- 10:00 copy job copies article 101 ---'
INSERT INTO new_store (id, data, updated_at) SELECT id, data, updated_at FROM old_store WHERE id = 101;
\echo '--- 10:01 journalist edits article 101 in the OLD store ---'
UPDATE old_store SET data = '{"headline":"Budget 2018: final"}', updated_at = '2018-03-01 10:01' WHERE id = 101;
\echo '--- Compare step: old vs new ---'
SELECT o.id, o.data->>'headline' AS old_headline, n.data->>'headline' AS new_headline,
       (o.data = n.data) AS same FROM old_store o JOIN new_store n USING (id);
\echo '--- Plain re-copy fails: duplicate key ---'
INSERT INTO new_store (id, data, updated_at) SELECT id, data, updated_at FROM old_store WHERE id = 101;
\echo '--- Safe re-copy: insert or update (upsert), only if the old copy is newer ---'
INSERT INTO new_store (id, data, updated_at) SELECT id, data, updated_at FROM old_store WHERE id = 101
ON CONFLICT (id) DO UPDATE SET data = EXCLUDED.data, updated_at = EXCLUDED.updated_at
WHERE new_store.updated_at < EXCLUDED.updated_at;
\echo '--- Running it twice changes nothing (idempotent) ---'
INSERT INTO new_store (id, data, updated_at) SELECT id, data, updated_at FROM old_store WHERE id = 101
ON CONFLICT (id) DO UPDATE SET data = EXCLUDED.data, updated_at = EXCLUDED.updated_at
WHERE new_store.updated_at < EXCLUDED.updated_at;
SELECT o.id, o.data->>'headline' AS old_headline, n.data->>'headline' AS new_headline,
       (o.data = n.data) AS same FROM old_store o JOIN new_store n USING (id);
