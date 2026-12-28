\pset pager off
-- OUR EXAMPLE: after the switch, the NEW store takes a write. Pointing back at the old store would lose it.
DROP TABLE IF EXISTS old_store; DROP TABLE IF EXISTS new_store;
CREATE TABLE old_store (id bigint PRIMARY KEY, data jsonb, version int NOT NULL);
CREATE TABLE new_store (LIKE old_store INCLUDING ALL);
INSERT INTO old_store VALUES (101,'{"headline":"Budget 2018: final"}',2);
INSERT INTO new_store (id, data, version) SELECT id, data, version FROM old_store;
\echo '--- 11:00 switch: new store is primary. 11:05 journalist publishes a correction there ---'
UPDATE new_store SET data='{"headline":"Budget 2018: final (corrected)"}', version=version+1 WHERE id=101;
\echo '--- rollback check: would the old store give the right answer? ---'
SELECT n.id, o.data->>'headline' old_headline, n.data->>'headline' new_headline, (o.data=n.data) same
FROM old_store o JOIN new_store n USING(id);
\echo '--- reverse copy new -> old (same version rule) before pointing back ---'
INSERT INTO old_store (id, data, version) SELECT id, data, version FROM new_store
ON CONFLICT (id) DO UPDATE SET data=EXCLUDED.data, version=EXCLUDED.version
WHERE old_store.version < EXCLUDED.version;
SELECT n.id, o.data->>'headline' old_headline, (o.data=n.data) same FROM old_store o JOIN new_store n USING(id);
