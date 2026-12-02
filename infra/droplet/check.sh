#!/usr/bin/env bash
# Quick health check of every droplet service. Safe to run any time.
#   curl -fsSL https://raw.githubusercontent.com/RobbieBott/Acadiana-mesh-site/main/infra/droplet/check.sh -o /tmp/check.sh && bash /tmp/check.sh
code() { curl -s -o /dev/null -m 15 -w '%{http_code}' "$1"; }
echo "== containers"
docker ps -a --format '  {{.Names}}: {{.Status}}'
echo "== sites"
for u in https://analyzer.acadianamesh.com/ https://analyzer.acadianamesh.com/api/config/client \
         https://map.acadianamesh.com/ https://mail.acadianamesh.com/ https://monitor.acadianamesh.com/ \
         https://data.acadianamesh.com/api/health https://subscribe.acadianamesh.com/; do
  printf '  %-52s %s\n' "$u" "$(code "$u")"
done
printf '  %-52s %s\n' "analyzer /ws websocket upgrade" "$(curl -s -o /dev/null -m 8 -w '%{http_code}' --http1.1 \
  -H 'Connection: Upgrade' -H 'Upgrade: websocket' -H 'Sec-WebSocket-Version: 13' \
  -H 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==' https://analyzer.acadianamesh.com/ws)"
echo "== analyzer"
docker exec corescope-prod sh -c '/app/corescope-server --version 2>/dev/null || true' | head -1
python3 - <<'PY'
import json, urllib.request, datetime
now = datetime.datetime.now(datetime.timezone.utc)
def get(path, key):
    return json.load(urllib.request.urlopen('https://analyzer.acadianamesh.com' + path, timeout=20))[key]
def age(v):
    try: return (now - datetime.datetime.fromisoformat(v.replace('Z', '+00:00'))).total_seconds() / 60
    except Exception: return 1e9
obs = get('/api/observers', 'observers'); nodes = get('/api/nodes?limit=5000', 'nodes')
print('  observers: %d, reporting in last 10 min: %d' % (len(obs), sum(age(o.get('last_seen') or '') < 10 for o in obs)))
print('  nodes: %d, heard in last hour: %d' % (len(nodes), sum(age(n.get('last_heard') or n.get('last_seen') or '') < 60 for n in nodes)))
PY
echo "  patches: $(docker logs corescope-prod 2>&1 | grep -c '\[patch\] OK') ok, $(docker logs corescope-prod 2>&1 | grep -c '\[patch\] FAIL') failed"
docker logs corescope-prod 2>&1 | grep '\[patch\] FAIL' | head -5
echo "== live map"
curl -s -m 10 https://map.acadianamesh.com/health | head -c 400; echo
echo "== recent errors (10 min)"
for c in corescope-prod meshmap-live listmonk meshmonitor pocketbase subscribe-proxy; do
  printf '  %-16s %s\n' "$c" "$(docker logs --since 10m "$c" 2>&1 | grep -ciE 'error|panic|fatal')"
done
free -m | sed -n 2p; df -h / | tail -1
echo "CHECK-DONE"
