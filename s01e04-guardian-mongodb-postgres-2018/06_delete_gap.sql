\pset pager off
-- OUR EXAMPLE: an article deleted in the old store AFTER it was copied. Upsert never notices.
DROP TABLE IF EXISTS old_store; DROP TABLE IF EXISTS new_store;
CREATE TABLE old_store (id bigint PRIMARY KEY, data jsonb, version int NOT NULL, deleted boolean NOT NULL DEFAULT false);
CREATE TABLE new_store (LIKE old_store INCLUDING ALL);
INSERT INTO old_store (id,data,version) VALUES (101,'{"headline":"Budget"}',1),(102,'{"headline":"Old live blog"}',1),(103,'{"headline":"Sport"}',1);
INSERT INTO new_store (id, data, version, deleted) SELECT id, data, version, deleted FROM old_store;
\echo '--- hard delete of 102 in the old store after the copy ---'
DELETE FROM old_store WHERE id = 102;
SELECT (SELECT count(*) FROM old_store) old_rows, (SELECT count(*) FROM new_store) new_rows;
\echo '--- rows only in the new store (ghosts) ---'
SELECT n.id, n.data->>'headline' headline FROM new_store n LEFT JOIN old_store o USING(id) WHERE o.id IS NULL;
\echo '--- fix: delete is recorded as a tombstone (deleted=true, version+1), so the copy carries it ---'
INSERT INTO old_store (id,data,version,deleted) VALUES (102,'{"headline":"Old live blog"}',2,true);
INSERT INTO new_store (id, data, version, deleted) SELECT id, data, version, deleted FROM old_store
ON CONFLICT (id) DO UPDATE SET data=EXCLUDED.data, version=EXCLUDED.version, deleted=EXCLUDED.deleted
WHERE new_store.version < EXCLUDED.version;
SELECT id, data->>'headline' headline, version, deleted FROM new_store ORDER BY id;
