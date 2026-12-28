#!/bin/sh
# Send 7 requests as fast as possible, then wait 2 s and send 1 more.
for i in 1 2 3 4 5 6 7; do
  curl -s -o /dev/null -w "request $i: %{http_code}\n" -H "X-API-Key: demo" http://127.0.0.1:8090/seats
done
echo "headers of a rejected request:"
curl -s -D - -o /dev/null -H "X-API-Key: demo" http://127.0.0.1:8090/seats | grep -i -E "^HTTP|retry-after|x-ratelimit"
sleep 2
curl -s -o /dev/null -w "after 2 s: %{http_code}\n" -H "X-API-Key: demo" http://127.0.0.1:8090/seats
