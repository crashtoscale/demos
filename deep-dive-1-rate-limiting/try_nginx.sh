#!/bin/sh
# 8 requests fired at the same moment at each location; time = seconds until that answer came back
for loc in strict queue burst; do
  echo "/$loc/:"
  sleep 3
  for i in 1 2 3 4 5 6 7 8; do
    curl -s -o /dev/null -w "%{http_code} %{time_total}\n" http://127.0.0.1:8091/$loc/x &
  done | sort -k1,1n -k2,2n | awk '{printf "  %s after %.2f s\n", $1, $2}'
  wait
done
