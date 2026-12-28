# OUR DEMO 4: a post with 5,000 likes. Add 1 like. Key-value cache (whole list in one value) vs TAO-style association rows.
import json, sqlite3, time
likes = [{"id2": 10_000 + i, "time": 1_700_000_000 + i} for i in range(5000)]
# (a) key-value: the whole list is one JSON value
blob = json.dumps(likes); read_bytes = len(blob)
likes.append({"id2": 99_999, "time": 1_700_009_999}); new_blob = json.dumps(likes)
print(f"KV cache : read list {read_bytes:,} bytes, write back {len(new_blob):,} bytes for 1 new like")
print(f"KV cache : 'latest 10 likes' needs the whole list -> {len(new_blob):,} bytes")
# (b) TAO-style: one row per edge (id1, atype, id2, time), newest first
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE assoc(id1 INT, atype TEXT, id2 INT, time INT, PRIMARY KEY(id1, atype, id2))")
db.execute("CREATE INDEX by_time ON assoc(id1, atype, time DESC)")
db.executemany("INSERT INTO assoc VALUES(42,'LIKED_BY',?,?)", [(l["id2"], l["time"]) for l in likes[:-1]])
row = (42, "LIKED_BY", 99_999, 1_700_009_999)
db.execute("INSERT INTO assoc VALUES(?,?,?,?)", row)
print(f"TAO style: assoc_add writes 1 edge ~{len(json.dumps(row))} bytes")
top = db.execute("SELECT id2, time FROM assoc WHERE id1=42 AND atype='LIKED_BY' ORDER BY time DESC LIMIT 10").fetchall()
print(f"TAO style: assoc_range(42, LIKED_BY, 0, 10) -> 10 edges, newest first: {top[0]} ...")
print("TAO style: assoc_count(42, LIKED_BY) ->", db.execute("SELECT COUNT(*) FROM assoc WHERE id1=42 AND atype='LIKED_BY'").fetchone()[0])
