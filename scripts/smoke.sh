#!/usr/bin/env bash
set -euo pipefail
# Run the first documented Bash command for a source install in an isolated checkout.
cmd=$(awk '/^```bash$/ {getline; print; exit}' README.md)
test -n "$cmd"
bash -ec "$cmd" &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for n in {1..120};do
  kill -0 "$pid" || exit 1
  if curl -fsS http://127.0.0.1:5000/health 2>/dev/null; then break; fi
  sleep 1
done
curl -fsS http://127.0.0.1:5000/health
curl -fsS -H 'Content-Type: application/json' -d '{"url":"nubank-pix.test"}' http://127.0.0.1:5000/api/v1/analises | python -c 'import json,sys; assert json.load(sys.stdin)["verdict"]=="high"'
.venv/bin/python -m pip check
