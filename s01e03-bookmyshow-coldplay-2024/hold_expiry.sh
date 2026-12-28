#!/bin/bash
# Rohan's hold runs out (we move held_until into the past to stand in for 10 minutes), then Neha tries. OUR EXAMPLE.
PSQL="psql -h /tmp/pg3 -p 5498 -U demo -d postgres"
$PSQL -qAt -c "UPDATE seats SET held_until = now() - interval '1 second' WHERE seat_id='A-101';"
echo "neha: $($PSQL -c "UPDATE seats SET status='HELD', held_by='neha', held_until=now() + interval '10 minutes'
              WHERE seat_id='A-101' AND (status='FREE' OR (status='HELD' AND held_until < now()));")"
$PSQL -qAt -c "SELECT seat_id, status, held_by FROM seats;"
