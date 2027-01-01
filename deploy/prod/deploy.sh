#!/usr/bin/env bash
# Blue-green deployment: prepares the new version in the idle colour, checks it, and only then sends the users there.
# Usage: ./deploy.sh <version>
#        SKIP_MIGRATIONS=yes ./deploy.sh <version>    to go back to a version older than the database
set -euo pipefail
cd "$(dirname "$0")"
source ../lib.sh

NEW="${1:?usage: ./deploy.sh <version>}"
LIVE="$(cat .live)"
if [ "$LIVE" = blue ]; then IDLE=green PORT=3002; else IDLE=blue PORT=3001; fi
KEY="${IDLE^^}_VERSION"

fail() { echo "[prod] $1. The users stay in $LIVE" >&2; exit 1; }

echo "[prod] live: $LIVE. Deploying $NEW to $IDLE"
[ -n "${SKIP_MIGRATIONS:-}" ] || VERSION="$NEW" docker compose run --rm -T migrate || fail "The migrations of $NEW failed"
sed -i "s/^$KEY=.*/$KEY=$NEW/" .env
docker compose up -d --no-deps "backend-$IDLE" "frontend-$IDLE" || fail "$NEW could not start"
wait_healthy "$(docker compose ps -q "backend-$IDLE")" || fail "The API of $NEW is not healthy"
wait_healthy "$(docker compose ps -q "frontend-$IDLE")" || fail "The web of $NEW is not healthy"
smoke "http://localhost:$PORT" || fail "The smoke test of $NEW failed"

./switch.sh "$IDLE"
echo "[prod] $NEW is live. To go back: ./switch.sh $LIVE"
