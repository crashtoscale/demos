#!/bin/bash
# 12 requests at the same moment, then 3 more after 1 second. OUR EXAMPLE.
cd "$(dirname "$0")"
OUT=$(mktemp)
python3 bucket_server.py >/dev/null 2>&1 & S=$!; sleep 1
C="curl -s --noproxy 127.0.0.1 -m 5 -o /dev/null"
for i in $(seq 1 12); do ( r=$($C -D - http://127.0.0.1:8088/book | tr -d '\r'); code=$(echo "$r" | head -1 | cut -d' ' -f2); ra=$(echo "$r" | grep -i retry-after | cut -d' ' -f2); printf "request %2d: %s%s\n" $i $code "${ra:+  Retry-After: $ra}" ) & done > "$OUT"; wait $(jobs -p | grep -v $S) 2>/dev/null; sleep 0.5; sort -k2 -n "$OUT"
sleep 1; echo "--- 1 second later:"
for i in 13 14 15; do echo "request $i: $($C -w '%{http_code}' http://127.0.0.1:8088/book)"; done
kill $S
rm -f "$OUT"
