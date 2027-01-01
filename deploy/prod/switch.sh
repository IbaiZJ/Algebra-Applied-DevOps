#!/usr/bin/env bash
# Sends all the users to one colour, without interrupting them.
# Usage: ./switch.sh blue|green
set -euo pipefail
cd "$(dirname "$0")"

COLOUR="${1:-}"
case "$COLOUR" in
  blue | green) ;;
  *) echo "usage: ./switch.sh blue|green" >&2; exit 1 ;;
esac

mkdir -p router
cat > router/default.conf <<EOF
upstream live { server frontend-$COLOUR:3000; }

server {
  listen 80;
  location / {
    proxy_pass http://live;
    proxy_set_header Host \$http_host;
    proxy_set_header X-Forwarded-For \$remote_addr;
  }
}
EOF

# The first time, the router is not running yet and will read the file when it starts
if [ -n "$(docker compose ps -q router)" ]; then
  docker compose exec -T router nginx -t
  docker compose exec -T router nginx -s reload
fi

echo "$COLOUR" > .live
echo "The users are now in $COLOUR"