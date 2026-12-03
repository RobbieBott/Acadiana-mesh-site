#!/usr/bin/env python3
"""Turn on CoreScope v3.18+/v3.19 opt-in features in /root/meshcore-data/config.json.

Repeater planner (#/tools/planner), line of sight on packet routes, extra map styles, and
the region names (hashRegions) CoreScope needs to name a scoped packet in the Scope column.
Merges only these keys, keeps everything else, writes a backup first, and writes the
file in place (same inode). Run on the droplet, then: docker restart corescope-prod
  curl -fsSL https://raw.githubusercontent.com/RobbieBott/Acadiana-mesh-site/main/infra/droplet/corescope-features.py -o /tmp/csf.py && python3 /tmp/csf.py
"""
import json, shutil, time

PATH = "/root/meshcore-data/config.json"
backup = "/root/archive/config.json.before-features-" + time.strftime("%Y%m%d-%H%M")
shutil.copy2(PATH, backup)
with open(PATH) as f:
    cfg = json.load(f)

# Acadiana Mesh: 910.525 MHz (US), SF9/BW62.5. Defaults otherwise match upstream.
cfg.setdefault("los", {}).update({"enabled": True, "frequencyMhz": 910.525})
cfg["los"].setdefault("antennaHeightM", 5)
cfg["los"].setdefault("kFactor", 1.333)

planner = cfg.setdefault("planner", {})
planner["enabled"] = True
for key, value in {"defaultRangeKm": 30, "newAntennaM": 10, "existingAntennaM": 5,
                   "maxAreaKm": 100, "nodeMarginKm": 30, "maxLegKm": 100}.items():
    planner.setdefault(key, value)

# ~2.9 MB per cached terrain tile; 16 is the smallest the server allows with route LOS on.
cfg.setdefault("terrain", {}).setdefault("tileCacheTiles", 16)

# Caddy runs inside the corescope container and appends X-Forwarded-For, so every request
# reaches the server from loopback. Trusting loopback lets the per-visitor limits
# (websocket, planner jobs, terrain download budget) tell visitors apart.
ws = cfg.setdefault("webSocket", {})
ws["trustedProxies"] = sorted(set(ws.get("trustedProxies") or []) | {"127.0.0.1/32", "::1/128"})

providers = cfg.setdefault("map", {}).setdefault("tiles", {}).setdefault("providers", {})
# Keyless providers: USGS + OpenTopoMap topo, EOX satellite (non-commercial use, which we are),
# OSM France (CyclOSM topo, gray), OpenFreeMap vector, hillshade overlay.
for group in ("usgs", "opentopomap", "eox", "osmfr", "openfreemap", "hillshade"):
    providers.setdefault(group, {})["enabled"] = True

# Region scope names. A transport-scoped packet carries a 2-byte code that CoreScope can only
# name when the region is listed here (key = SHA256("#name")[:16]); otherwise the Scope column
# says "unknown". Ours (the set our repeaters define) plus the neighbouring Louisiana scopes
# from Gulf Coast's region sheet. Keeps any names already configured, in order.
REGIONS = ["#us", "#us-la", "#us-la-lft", "#us-gc", "#us-southeast", "#us-south", "#us-east",
           "#us-la-lc", "#us-la-msy", "#us-la-gno", "#us-la-btr", "#us-la-mlu"]
# "#belgium" / "#eu" are config.example.json placeholders, not ours.
have = [r for r in (cfg.get("hashRegions") or []) if r not in ("#belgium", "#eu")]
cfg["hashRegions"] = have + [r for r in REGIONS if r not in have and r.lstrip("#") not in have]

with open(PATH, "w") as f:  # in place: keeps the inode for the bind mount
    json.dump(cfg, f, indent=2)
    f.write("\n")

print("backup:", backup)
print("los:", cfg["los"])
print("planner:", {k: v for k, v in planner.items() if k != "userReach"})
print("terrain:", cfg["terrain"])
print("webSocket.trustedProxies:", ws["trustedProxies"])
print("map providers on:", sorted(g for g, v in providers.items() if isinstance(v, dict) and v.get("enabled")))
print("hashRegions:", cfg["hashRegions"])
