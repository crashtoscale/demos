#!/bin/sh
# Starts nginx with nginx_leaky.conf (no root needed). Stop it with: sh start_nginx.sh stop
cd "$(dirname "$0")"
CONF="$PWD/nginx_leaky.conf"
if [ "$1" = "stop" ]; then nginx -e /tmp/ngx/error.log -p /tmp/ngx -c "$CONF" -s stop; exit; fi
mkdir -p /tmp/ngx/temp
for loc in strict queue burst; do mkdir -p /tmp/ngx/www/$loc; echo ok > /tmp/ngx/www/$loc/x; done
nginx -e /tmp/ngx/error.log -p /tmp/ngx -c "$CONF" && echo "nginx running on http://127.0.0.1:8091"
