#!/bin/bash
# 50 buyers at the same moment: check-then-book vs one conditional UPDATE. OUR EXAMPLE.
cd "$(dirname "$0")"
# Connection: defaults match the Docker command in README.md. Override with PGHOST/PGPORT/PGUSER/PGPASSWORD/PGDATABASE.
export PGHOST="${PGHOST:-localhost}" PGPORT="${PGPORT:-5432}" PGUSER="${PGUSER:-postgres}" PGPASSWORD="${PGPASSWORD:-postgres}" PGDATABASE="${PGDATABASE:-postgres}"
PSQL="psql -X -qAt"
$PSQL -f 01_setup.sql >/dev/null
for i in $(seq 1 50); do ( s=$($PSQL -c "SELECT status FROM seats WHERE seat_id='A-101';"); sleep 0.2;
  [ "$s" = FREE ] && $PSQL -c "INSERT INTO bookings (seat_id,user_name) VALUES ('A-101','user$i'); UPDATE seats SET status='BOOKED' WHERE seat_id='A-101';" ) & done; wait
echo "check-then-book:    $($PSQL -c "SELECT count(*) FROM bookings WHERE seat_id='A-101';") bookings for seat A-101"
$PSQL -f 01_setup.sql >/dev/null
RES=$(mktemp)
for i in $(seq 1 50); do psql -X -c "UPDATE seats SET status='HELD', held_by='user$i', held_until=now()+interval '10 minutes' WHERE seat_id='A-101' AND status='FREE';" & done > "$RES"; wait
echo "conditional UPDATE: $(grep -c 'UPDATE 1' "$RES") x UPDATE 1, $(grep -c 'UPDATE 0' "$RES") x UPDATE 0 -> held by $($PSQL -c "SELECT held_by FROM seats;")"
rm -f "$RES"
