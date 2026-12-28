#!/bin/bash
# 50 buyers at the same moment: check-then-book vs one conditional UPDATE. OUR EXAMPLE.
PSQL="psql -h /tmp/pg3 -p 5498 -U demo -d postgres -qAt"
$PSQL -f 01_setup.sql >/dev/null
for i in $(seq 1 50); do ( s=$($PSQL -c "SELECT status FROM seats WHERE seat_id='A-101';"); sleep 0.2;
  [ "$s" = FREE ] && $PSQL -c "INSERT INTO bookings (seat_id,user_name) VALUES ('A-101','user$i'); UPDATE seats SET status='BOOKED' WHERE seat_id='A-101';" ) & done; wait
echo "check-then-book:    $($PSQL -c "SELECT count(*) FROM bookings WHERE seat_id='A-101';") bookings for seat A-101"
$PSQL -f 01_setup.sql >/dev/null
for i in $(seq 1 50); do psql -h /tmp/pg3 -p 5498 -U demo -d postgres -c "UPDATE seats SET status='HELD', held_by='user$i', held_until=now()+interval '10 minutes' WHERE seat_id='A-101' AND status='FREE';" & done > /tmp/res.txt; wait
echo "conditional UPDATE: $(grep -c 'UPDATE 1' /tmp/res.txt) x UPDATE 1, $(grep -c 'UPDATE 0' /tmp/res.txt) x UPDATE 0 -> held by $($PSQL -c "SELECT held_by FROM seats;")"
