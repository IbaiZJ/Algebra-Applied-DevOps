#!/usr/bin/env bash
# Regular deployment: stops the version of the test environment and starts the new one.
# Usage: ./deploy.sh <version>
set -euo pipefail
cd "$(dirname "$0")"
source ../lib.sh

NEW="${1:?usage: ./deploy.sh <version>}"
PREVIOUS="$(cat .deployed 2>/dev/null || true)"
URL=http://localhost:8081

verify() {
  wait_healthy "$(docker compose ps -q backend)" && wait_healthy "$(docker compose ps -q frontend)" && smoke "$URL"
}
echo "[test] deploying $NEW (currently: ${PREVIOUS:-nothing})"
export VERSION="$NEW"
if docker compose up -d && verify; then
  echo "$NEW" > .deployed
  echo "[test] $NEW is live on $URL"
  exit 0
fi

echo "[test] $NEW FAILED" >&2
[ -n "$PREVIOUS" ] || exit 1

echo "[test] rolling back to $PREVIOUS" >&2
export VERSION="$PREVIOUS"
# Without the migrations: the old version does not know the ones of the new version
docker compose up -d --no-deps backend frontend
if verify; then echo "[test] $PREVIOUS is live again" >&2; else echo "[test] the rollback FAILED too" >&2; fi
exit 1