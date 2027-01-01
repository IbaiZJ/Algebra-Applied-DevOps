#!/usr/bin/env bash
# Creates the production environment, with the same version in the two colours. Only for the first time.
# Usage: ./start.sh <version>
set -euo pipefail
cd "$(dirname "$0")"
source ../lib.sh

NEW="${1:?usage: ./start.sh <version>}"
[ ! -e .env ] || { echo "Production already exists. Use ./deploy.sh" >&2; exit 1; }

sed -e "s/^POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$(openssl rand -hex 16)/" \
    -e "s/_VERSION=.*/_VERSION=$NEW/" .env.example > .env
./switch.sh blue
docker compose up -d
if wait_healthy "$(docker compose ps -q backend-blue)" &&
   wait_healthy "$(docker compose ps -q frontend-blue)" &&
   smoke http://localhost:8080; then
  echo "[prod] $NEW is live on http://localhost:8080"
else
  echo "[prod] $NEW could not start" >&2
  exit 1
fi