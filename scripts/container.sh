#!/usr/bin/env bash
set -euo pipefail
docker run --rm -d --name vs --read-only --tmpfs /tmp -p 127.0.0.1:5000:5000 "$1"
trap 'docker stop vs' EXIT
for _ in {1..45}; do
  state=$(docker inspect --format '{{.State.Health.Status}}' vs)
  if [ "$state" = healthy ]; then break; fi
  sleep 1
done
test "$state" = healthy || { docker logs vs; exit 1; }
curl -fsS http://127.0.0.1:5000/health
test "$(docker exec vs id -u)" = 10001
curl -fsS -H 'Content-Type: application/json' -d '{"url":"nubank-pix.test"}' http://127.0.0.1:5000/api/v1/analises | python -c 'import json,sys; assert json.load(sys.stdin)["verdict"]=="high"'
