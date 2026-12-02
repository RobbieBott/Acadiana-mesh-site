#!/usr/bin/env bash
# Upgrade CoreScope (analyzer) to a release tag, following the procedure in claude/progress.md.
# Take a DigitalOcean snapshot first. Builds on the droplet (~10-20 min on 1 GB RAM), so run it in the background:
#   curl -fsSL https://raw.githubusercontent.com/RobbieBott/Acadiana-mesh-site/main/infra/droplet/corescope-upgrade.sh -o /tmp/cs-up.sh && nohup bash /tmp/cs-up.sh v3.19.0 > /root/cs-upgrade.log 2>&1 &
#   tail -f /root/cs-upgrade.log
set -euo pipefail
TAG=${1:?usage: corescope-upgrade.sh <tag>}
STACK=/root/acadiana-stack
cd /root/CoreScope
[ -z "$(git status --porcelain)" ] || { echo "CoreScope checkout is not clean - stopping"; exit 1; }
OLD=$(git describe --tags)
B=/root/archive/corescope-$OLD-to-$TAG-$(date +%Y%m%d-%H%M); mkdir -p "$B"
echo "[1/6] backups -> $B (from $OLD)"
cp "$STACK/docker-compose.yml" "$B/"
python3 - "$B/users.db" <<'PY'
import sqlite3, sys
src = sqlite3.connect('/root/meshcore-data/users.db'); dst = sqlite3.connect(sys.argv[1])
src.backup(dst); dst.close(); print('  users.db copied')
PY
docker tag corescope:latest "corescope:$OLD-rollback"
echo "  image tagged corescope:$OLD-rollback"

echo "[2/6] checkout $TAG"
git fetch --tags -q
git checkout -q "$TAG"
COMMIT=$(git rev-parse --short=7 HEAD)
sed -i -E "s/^( +APP_VERSION: ).*/\1$TAG/; s/^( +GIT_COMMIT: ).*/\1$COMMIT/" "$STACK/docker-compose.yml"
grep -nE '^ +(APP_VERSION|GIT_COMMIT):' "$STACK/docker-compose.yml"

echo "[3/6] stop meshmonitor + meshmap-live to free memory"
docker stop meshmonitor meshmap-live >/dev/null

echo "[4/6] build (log: $B/build.log)"
cd "$STACK"
if ! docker compose build corescope > "$B/build.log" 2>&1; then
  tail -20 "$B/build.log"
  echo "BUILD FAILED - nothing replaced. Restarting the stopped services."
  cp "$B/docker-compose.yml" "$STACK/docker-compose.yml"
  docker compose up -d; cd /root/CoreScope && git checkout -q "$OLD"
  exit 1
fi
tail -3 "$B/build.log"

echo "[5/6] start"
docker compose up -d
sleep 60

echo "[6/6] checks"
docker logs corescope-prod 2>&1 | grep '\[patch\]' | tail -30 || true
echo "  patches: $(docker logs corescope-prod 2>&1 | grep -c '\[patch\] OK') ok, $(docker logs corescope-prod 2>&1 | grep -c '\[patch\] FAIL') failed"
docker logs corescope-prod 2>&1 | grep -iE 'observers|rebuil|migrat|content.hash|refus|schema' | tail -12 || true
docker ps --format '  {{.Names}}: {{.Status}}'
cat <<EOF
Rollback if needed:
  cd /root/CoreScope && git checkout $OLD
  cp $B/users.db /root/meshcore-data/users.db   (with corescope stopped)
  docker tag corescope:$OLD-rollback corescope:latest && cp $B/docker-compose.yml $STACK/ && cd $STACK && docker compose up -d --force-recreate corescope
EOF
echo "CORESCOPE-DONE"
