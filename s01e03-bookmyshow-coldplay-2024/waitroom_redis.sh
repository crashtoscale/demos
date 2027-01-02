#!/bin/bash
# Waiting room as a Redis sorted set. Score = the order each user joined (a real system would use the join time). OUR EXAMPLE (not BookMyShow's code).
R="redis-cli -h ${REDIS_HOST:-localhost} -p ${REDIS_PORT:-6379}"   # defaults match the Docker command in README.md
$R DEL waitroom >/dev/null
echo "> ZADD waitroom 1 rohan"; $R ZADD waitroom 1 rohan
echo "> ZADD waitroom 2 neha";  $R ZADD waitroom 2 neha
echo "> ZADD waitroom 3 aman";  $R ZADD waitroom 3 aman
echo "> ZRANK waitroom aman"; $R ZRANK waitroom aman
echo "> ZPOPMIN waitroom 2"; $R ZPOPMIN waitroom 2
echo "> ZRANK waitroom aman"; $R ZRANK waitroom aman
