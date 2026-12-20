#!/usr/bin/env bash
set -euo pipefail
: "${DATABASE_URL:?DATABASE_URL is required}"
PORT=18081 java --add-modules jdk.httpserver -cp /tmp/transaction:/tmp/postgresql.jar Main >/tmp/transaction.log 2>&1 &
TX_PID=$!
PORT=18082 java --add-modules jdk.httpserver -cp /tmp/matching:/tmp/postgresql.jar Main >/tmp/matching.log 2>&1 &
MATCH_PID=$!
cleanup() { kill "$TX_PID" "$MATCH_PID" 2>/dev/null || true; }
trap cleanup EXIT
wait_for() {
  local url="$1"
  for _ in $(seq 1 30); do
    if curl --connect-timeout 2 --max-time 4 --fail --silent "$url" >/dev/null; then return 0; fi
    sleep 1
  done
  echo "Service did not become healthy: $url"
  cat /tmp/transaction.log /tmp/matching.log
  return 1
}
wait_for http://127.0.0.1:18081/health
wait_for http://127.0.0.1:18082/health
curl --fail --silent -X POST http://127.0.0.1:18081/transactions/transfer \
  -H 'Content-Type: application/json' \
  -d '{"from":"demo-source","to":"demo-destination","amount":"10.00"}' | grep -q '"posted"'
curl --fail --silent http://127.0.0.1:18081/accounts/demo-source | grep -q '990.00'
curl --fail --silent -X POST http://127.0.0.1:18082/orders \
  -H 'Content-Type: application/json' \
  -d '{"side":"BUY","price":"101.25","quantity":"2"}' | grep -q '"accepted"'
curl --fail --silent http://127.0.0.1:18082/orders | grep -q '"BUY"'
echo "PASS PostgreSQL-backed Java API checks: health, transfer/balance, order submit/list"
