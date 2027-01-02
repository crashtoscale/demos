#!/bin/bash
# Same two buyers, one conditional UPDATE each: check + reserve in one step. OUR EXAMPLE.
cd "$(dirname "$0")"
# Connection: defaults match the Docker command in README.md. Override with PGHOST/PGPORT/PGUSER/PGPASSWORD/PGDATABASE.
export PGHOST="${PGHOST:-localhost}" PGPORT="${PGPORT:-5432}" PGUSER="${PGUSER:-postgres}" PGPASSWORD="${PGPASSWORD:-postgres}" PGDATABASE="${PGDATABASE:-postgres}"
PSQL="psql -X"
$PSQL -qAt -f 01_setup.sql >/dev/null
hold() {  # $1 = user
  out=$($PSQL -c "UPDATE seats SET status='HELD', held_by='$1', held_until=now() + interval '10 minutes'
                  WHERE seat_id='A-101' AND (status='FREE' OR (status='HELD' AND held_until < now()));")
  echo "$1: $out"
}
hold rohan & hold neha & wait
echo "--- seat A-101:"
$PSQL -qAt -c "SELECT seat_id, status, held_by FROM seats;"
