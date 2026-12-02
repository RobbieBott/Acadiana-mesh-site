#!/usr/bin/env bash
# Droplet OS update with backups first. Does NOT reboot; prints REBOOT-NEEDED if one is due.
# Run on the droplet:
#   curl -fsSL https://raw.githubusercontent.com/RobbieBott/Acadiana-mesh-site/main/infra/droplet/os-update.sh -o /tmp/os-update.sh && bash /tmp/os-update.sh
set -euo pipefail
STACK=/root/acadiana-stack
B=/root/archive/maint-$(date +%Y%m%d-%H%M)
mkdir -p "$B"
echo "[1/4] backups -> $B"
cp "$STACK/docker-compose.yml" "$B/"
python3 - "$B/users.db" <<'PY'
import sqlite3, sys
src = sqlite3.connect('/root/meshcore-data/users.db'); dst = sqlite3.connect(sys.argv[1])
src.backup(dst); dst.close(); print('  users.db copied')
PY
docker exec listmonk-db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' | gzip > "$B/listmonk.sql.gz"
echo "  listmonk dump $(du -h "$B/listmonk.sql.gz" | cut -f1)"
echo "$B" > /root/archive/maint-latest

echo "[2/4] subscribe-proxy restart policy"
sed -i '/^  subscribe-proxy:/,/^  [a-z]/ s/restart: *"\{0,1\}no"\{0,1\} *$/restart: unless-stopped/' "$STACK/docker-compose.yml"
docker update --restart unless-stopped subscribe-proxy >/dev/null
echo "  $(sed -n '/^  subscribe-proxy:/,/^  [a-z]/p' "$STACK/docker-compose.yml" | grep -m1 'restart:' | xargs)"

echo "[3/4] apt upgrade (log: $B/apt.log)"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q > "$B/apt.log" 2>&1
apt-get -y -q -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold upgrade >> "$B/apt.log" 2>&1
echo "  still upgradable: $(apt list --upgradable 2>/dev/null | grep -vc '^Listing' || true) (phased/held packages are normal)"

echo "[4/4] status"
sleep 10
docker ps --format '  {{.Names}}: {{.Status}}'
docker --version
[ -f /var/run/reboot-required ] && echo "REBOOT-NEEDED" || echo "no reboot needed"
echo "OS-UPDATE-DONE"
