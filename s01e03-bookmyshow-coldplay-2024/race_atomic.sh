#!/bin/bash
# Same two buyers, one conditional UPDATE each: check + reserve in one step. OUR EXAMPLE.
PSQL="psql -h /tmp/pg3 -p 5498 -U demo -d postgres"
$PSQL -qAt -f 01_setup.sql >/dev/null
hold() {  # $1 = user
  out=$($PSQL -c "UPDATE seats SET status='HELD', held_by='$1', held_until=now() + interval '10 minutes'
                  WHERE seat_id='A-101' AND (status='FREE' OR (status='HELD' AND held_until < now()));")
  echo "$1: $out"
}
hold rohan & hold neha & wait
echo "--- seat A-101:"
$PSQL -qAt -c "SELECT seat_id, status, held_by FROM seats;"
