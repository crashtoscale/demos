-- OUR EXAMPLE test data (not Guardian data): 24 lakh synthetic articles
DROP TABLE IF EXISTS content; DROP TABLE IF EXISTS authors;
CREATE TABLE authors (id int PRIMARY KEY, name text NOT NULL);
INSERT INTO authors SELECT g, 'Author ' || g FROM generate_series(1, 5000) g;
CREATE TABLE content (
  id           bigint PRIMARY KEY,
  author_id    int NOT NULL REFERENCES authors(id),
  published_at timestamptz,
  data         jsonb NOT NULL
);
INSERT INTO content
SELECT g,
       1 + (g % 5000),
       CASE WHEN g % 10 = 0 THEN NULL ELSE timestamptz '2000-01-01' + (g * interval '4 minutes') END,
       jsonb_build_object(
         'headline', 'Headline number ' || g,
         'section', (ARRAY['news','sport','culture','business','opinion','tech','travel','money'])[1 + g % 8],
         'tags', jsonb_build_array('tag' || (g % 300), 'tag' || (g % 77)),
         'status', CASE WHEN g % 10 = 0 THEN 'draft' ELSE 'published' END,
         'body', 'Lorem ipsum text for article ' || g)
FROM generate_series(1, 2400000) g;
ANALYZE content;
SELECT count(*) AS articles, pg_size_pretty(pg_total_relation_size('content')) AS table_size FROM content;
