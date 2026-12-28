# Ep 4 demo results (real runs, Dec 22 2026, PostgreSQL 16.16, 4-core test machine). All OUR EXAMPLE data: 24 lakh synthetic articles, not Guardian data.
Table: content(id bigint PK, author_id int FK -> authors(5,000 rows), published_at timestamptz, data jsonb). 24,00,000 rows, 581 MB.
Sample row id 1234: data = {"body": "...", "tags": ["tag34","tag2"], "status": "published", "section": "culture", "headline": "Headline number 1234"}
D2a selective: data @> '{"headline":"Headline number 1234567"}' -> no index: Parallel Seq Scan, 761 ms (24 lakh rows checked). CREATE INDEX ... USING GIN (data jsonb_path_ops): 15.5 s to build, 228 MB. With index: Bitmap Index Scan, 0.047 ms.
D2b broad: data @> '{"tags":["tag7"]}' (39,065 matches) -> 584 ms seq scan; with GIN 227 ms (index helps less when many rows match).
D2c operator matters: data->'tags' ? 'tag7' -> Seq Scan 188 ms even with the jsonb_path_ops GIN index (that index serves @> only).
D2d relational: articles of author 77 via join + B-tree index on author_id: 2.8 ms, 480 rows.
D3 copy race: 10:00 copy of article 101 ("first draft"); 10:01 edit in old store ("final"); compare: same=false. Plain re-copy -> ERROR duplicate key. Upsert INSERT ... ON CONFLICT (id) DO UPDATE ... WHERE new.updated_at < old.updated_at -> fixed, same=true; second run INSERT 0 0 (idempotent).
D4 shadow diff: GET /content/101 old vs new: key order differs (noise), lastModified "...10:01:00Z" vs "...10:01:00.000Z" (noise after normalising), tags ["politics","budget"] vs ["politics"] = REAL MISMATCH.
Files: 01_setup.sql, 02_query_index.sql + 02_output.txt, 02b_selective.sql + 02b_output.txt, 03_copy_race.sql + 03_output.txt, 04_shadow_diff.py + 04_output.txt.
D2e (02c): jsonb_ops GIN on data: data->'tags' ? 'tag7' still Parallel Seq Scan (488 ms). GIN on expression (data->'tags'): Bitmap Index Scan, 39,065 rows, 187 ms. Index used only when query expression+operator match.
