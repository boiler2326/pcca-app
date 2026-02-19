#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://127.0.0.1:8001}"
API_KEY="${PCCA_API_KEY:-${1:-}}"

if [[ -z "$API_KEY" ]]; then
  echo "ERROR: PCCA_API_KEY not set (export it or pass as first arg)" >&2
  exit 2
fi

echo "[1] /health (public)"
curl -fsS "$BASE_URL/health" | grep -q '"ok"' && echo "OK"

echo "[2] /students without key should be 401"
status="$(curl -s -o /dev/null -w '%{http_code}' "$BASE_URL/students" || true)"
[[ "$status" == "401" ]] && echo "OK (401)" || { echo "Expected 401, got $status" >&2; exit 1; }

echo "[3] /students with key should be 200"
status="$(curl -s -o /dev/null -w '%{http_code}' -H "X-API-Key: $API_KEY" "$BASE_URL/students" || true)"
[[ "$status" == "200" ]] && echo "OK (200)" || { echo "Expected 200, got $status" >&2; exit 1; }

echo "[4] Tuition endpoints (only if present in OpenAPI)"
if curl -fsS "$BASE_URL/openapi.json" | tr ',' '\n' | grep -q '"/tuition'; then
  echo "Tuition appears in OpenAPI; checking auth..."
  status="$(curl -s -o /dev/null -w '%{http_code}' "$BASE_URL/tuition/students/1/invoices" || true)"
  [[ "$status" == "401" ]] && echo "OK tuition (401)" || { echo "Expected 401, got $status" >&2; exit 1; }

  status="$(curl -s -o /dev/null -w '%{http_code}' -H "X-API-Key: $API_KEY" "$BASE_URL/tuition/students/1/invoices" || true)"
  [[ "$status" == "200" || "$status" == "404" ]] && echo "OK tuition reachable ($status)" || { echo "Unexpected status $status" >&2; exit 1; }
else
  echo "Tuition not in OpenAPI; skipping tuition checks."
fi

echo "SMOKE OK"
