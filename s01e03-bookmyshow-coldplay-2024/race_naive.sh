#!/bin/bash
# Two buyers, check-then-book, run at the same moment. OUR EXAMPLE.
PSQL="psql -h /tmp/pg3 -p 5498 -U demo -d postgres -qAt"
$PSQL -f 01_setup.sql >/dev/null
buy() {  # $1 = user
  s=$($PSQL -c "SELECT status FROM seats WHERE seat_id='A-101';")
  echo "$1 checks A-101: $s"
  sleep 0.3                                  # the gap between check and book
  if [ "$s" = "FREE" ]; then
    $PSQL -c "INSERT INTO bookings (seat_id, user_name) VALUES ('A-101', '$1'); UPDATE seats SET status='BOOKED' WHERE seat_id='A-101';"
    echo "$1: booked"
  fi
}
buy rohan & buy neha & wait
echo "--- bookings for A-101:"
$PSQL -c "SELECT seat_id, user_name FROM bookings ORDER BY id;"
