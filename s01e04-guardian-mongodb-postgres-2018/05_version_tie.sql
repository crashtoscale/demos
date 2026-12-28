\pset pager off
-- OUR EXAMPLE: two edits with the SAME timestamp. Timestamp rule loses one; a version number does not.
DROP TABLE IF EXISTS old_store; DROP TABLE IF EXISTS new_store;
CREATE TABLE old_store (id bigint PRIMARY KEY, data jsonb, updated_at timestamptz, version int NOT NULL);
CREATE TABLE new_store (id bigint PRIMARY KEY, data jsonb, updated_at timestamptz, version int NOT NULL);
INSERT INTO old_store VALUES (101, '{"headline":"Budget 2018: first draft"}', '2018-03-01 10:01:00', 1);
INSERT INTO new_store (id, data, updated_at, version) SELECT id, data, updated_at, version FROM old_store;
\echo '--- second edit lands in the same second (clock gives the same time) ---'
UPDATE old_store SET data='{"headline":"Budget 2018: final"}', version = version + 1 WHERE id = 101;
SELECT id, data->>'headline' headline, updated_at, version FROM old_store;
\echo '--- timestamp rule: update only if new_store.updated_at < incoming ---'
INSERT INTO new_store (id, data, updated_at, version) SELECT id, data, updated_at, version FROM old_store WHERE id=101
ON CONFLICT (id) DO UPDATE SET data=EXCLUDED.data, updated_at=EXCLUDED.updated_at, version=EXCLUDED.version
WHERE new_store.updated_at < EXCLUDED.updated_at;
SELECT n.id, n.data->>'headline' new_headline, n.version, (o.data=n.data) same FROM old_store o JOIN new_store n USING(id);
\echo '--- version rule: update only if new_store.version < incoming ---'
INSERT INTO new_store (id, data, updated_at, version) SELECT id, data, updated_at, version FROM old_store WHERE id=101
ON CONFLICT (id) DO UPDATE SET data=EXCLUDED.data, updated_at=EXCLUDED.updated_at, version=EXCLUDED.version
WHERE new_store.version < EXCLUDED.version;
SELECT n.id, n.data->>'headline' new_headline, n.version, (o.data=n.data) same FROM old_store o JOIN new_store n USING(id);
