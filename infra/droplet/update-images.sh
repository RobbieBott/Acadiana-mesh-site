#!/usr/bin/env bash
# Update the prebuilt-image services: Live Map, MeshMonitor, Listmonk (+ its Postgres minor),
# and move subscribe-proxy from Node 20 (end of life) to Node 22 LTS.
# Listmonk gets its documented "--upgrade" migration step. Run os-update.sh first (it takes the Listmonk dump).
#   curl -fsSL https://raw.githubusercontent.com/RobbieBott/Acadiana-mesh-site/main/infra/droplet/update-images.sh -o /tmp/update-images.sh && bash /tmp/update-images.sh
set -euo pipefail
cd /root/acadiana-stack
B=$(cat /root/archive/maint-latest 2>/dev/null || true)
[ -n "$B" ] && [ -f "$B/listmonk.sql.gz" ] || { echo "No Listmonk backup found - run os-update.sh first"; exit 1; }
svc() { docker inspect -f '{{index .Config.Labels "com.docker.compose.service"}}' "$1"; }
MAP=$(svc meshmap-live); MON=$(svc meshmonitor); LM=$(svc listmonk); DB=$(svc listmonk-db); SUB=$(svc subscribe-proxy)
echo "services: $MAP $MON $LM $DB $SUB"
for c in meshmap-live meshmonitor listmonk listmonk-db subscribe-proxy; do
  docker inspect -f '{{.Name}} {{.Image}}' "$c"
done > "$B/images-before.txt"

echo "[1/4] pull"
docker compose pull -q "$MAP" "$MON" "$LM" "$DB"

echo "[2/4] Live Map + MeshMonitor"
docker compose up -d "$MAP" "$MON"

echo "[3/4] Listmonk upgrade"
docker compose up -d "$DB"
sleep 5
docker compose stop "$LM"
if docker compose run --rm --no-deps "$LM" ./listmonk --upgrade --yes > "$B/listmonk-upgrade.log" 2>&1; then
  tail -3 "$B/listmonk-upgrade.log"
else
  tail -10 "$B/listmonk-upgrade.log"; echo "  LISTMONK UPGRADE FAILED - starting it anyway; restore from $B/listmonk.sql.gz if needed"
fi
docker compose up -d "$LM"

echo "[4/4] subscribe-proxy -> node:22-alpine"
sed -i '/^  subscribe-proxy:/,/^  [a-z]/ s/image: *node:20-alpine/image: node:22-alpine/' docker-compose.yml
docker compose pull -q "$SUB"
docker compose up -d "$SUB"

sleep 20
for c in meshmap-live meshmonitor listmonk listmonk-db subscribe-proxy; do
  docker inspect -f '{{.Name}} {{.Image}}' "$c"
done > "$B/images-after.txt"
diff "$B/images-before.txt" "$B/images-after.txt" | grep '^>' | cut -c1-60 || echo "  (no image changes)"
echo "  listmonk: $(docker exec listmonk ./listmonk --version 2>/dev/null | head -1)"
echo "  subscribe-proxy node: $(docker exec subscribe-proxy node -v)"
docker ps --format '  {{.Names}}: {{.Status}}'
docker image prune -f >/dev/null && echo "  pruned dangling images"
echo "IMAGES-DONE"
