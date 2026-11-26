#!/usr/bin/env sh
set -eu
BASE_URL="${BASE_URL:-http://localhost:8080}"
curl -fsS "$BASE_URL/health"
curl -fsS "$BASE_URL/api/v1/kpis"
echo "Smoke test concluido"
