#!/bin/bash
# Crash to Scale S01E03: try it tonight (OUR EXAMPLE, Postgres 16).
cd "$(dirname "$0")"
# Connection: defaults match the Docker command in README.md. Override with PGHOST/PGPORT/PGUSER/PGPASSWORD/PGDATABASE.
export PGHOST="${PGHOST:-localhost}" PGPORT="${PGPORT:-5432}" PGUSER="${PGUSER:-postgres}" PGPASSWORD="${PGPASSWORD:-postgres}" PGDATABASE="${PGDATABASE:-postgres}"
psql -qc "DROP TABLE IF EXISTS bookings, seats"   # start clean, so you can run it again
psql -c "CREATE TABLE seats (seat_id text PRIMARY KEY, status text DEFAULT 'FREE');
         CREATE TABLE bookings (seat_id text);
         INSERT INTO seats VALUES ('A-101');"
# A. check, then book: 50 buyers at once
for i in $(seq 50); do (
  s=$(psql -qAtc "SELECT status FROM seats")
  [ $s = FREE ] && psql -qc "INSERT INTO bookings VALUES ('A-101'); UPDATE seats SET status='BOOKED'"
) & done; wait
psql -c "SELECT count(*) FROM bookings"          # more than 1 (our runs: 19, 44, 50)
# B. reset, then one conditional UPDATE: 50 buyers at once
psql -c "TRUNCATE bookings; UPDATE seats SET status='FREE'"
SQL="UPDATE seats SET status='HELD' WHERE seat_id='A-101' AND status='FREE'"
for i in $(seq 50); do psql -c "$SQL" & done | sort | uniq -c   # 1 UPDATE 1, 49 UPDATE 0
