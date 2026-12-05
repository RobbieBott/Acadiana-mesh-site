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
# 20 ft (6.1 m): typical Acadiana repeater antenna height (Robbie, 2026-12-05).
ANTENNA_M = 6.1
cfg["los"]["antennaHeightM"] = ANTENNA_M
cfg["los"].setdefault("kFactor", 1.333)

planner = cfg.setdefault("planner", {})
planner["enabled"] = True
planner["existingAntennaM"] = ANTENNA_M
for key, value in {"defaultRangeKm": 30, "newAntennaM": 10,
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
# says "unknown". Ours first, then every code in Gulf Coast Mesh's "Region Scope Codes" sheet
# (docs.google.com/spreadsheets/d/1LwLoYS9VirOoSCJEE_mxMXeYJCSdcpuSxG-YlR9aehQ, all tabs) and
# the Emerald Coast region map (regions.caboosey.net/regions/index.json), as of 2026-12-03,
# incl. the -mm MeshMapper scopes. Each name costs one HMAC per scoped packet; at ~100 names a
# false extra match is ~0.15% of scoped packets. Keeps any names already configured, in order.
REGIONS = [
    "#us", "#us-la", "#us-la-lft", "#us-gc", "#us-southeast", "#us-south", "#us-east",
    "#hou", "#rdu", "#texas", "#us-al", "#us-al-auo", "#us-al-bhm", "#us-al-dhn",
    "#us-al-dya", "#us-al-fhp", "#us-al-guf", "#us-al-mgm", "#us-al-mob", "#us-apf",
    "#us-ar", "#us-aus", "#us-bna", "#us-cha", "#us-dab", "#us-dc", "#us-de", "#us-ecp",
    "#us-fl", "#us-fl-cfl", "#us-fl-gulf", "#us-fl-north", "#us-fl-nw", "#us-fl-south",
    "#us-fpr", "#us-fpy", "#us-ga", "#us-ga-ags", "#us-ga-atl", "#us-ga-mac", "#us-ga-sav",
    "#us-hou", "#us-jax", "#us-ky", "#us-la-btr", "#us-la-gno", "#us-la-lc", "#us-la-lc-mm",
    "#us-la-lft-mm", "#us-la-mlu", "#us-la-msy", "#us-la-msy-mm", "#us-la-sja", "#us-lcq",
    "#us-md", "#us-mem", "#us-mfe", "#us-mlb", "#us-ms", "#us-ms-gpt", "#us-ms-gpt-mm",
    "#us-ms-jan", "#us-ms-n", "#us-ms-ne", "#us-ms-ne-mm", "#us-ms-pb", "#us-ms-prc",
    "#us-nc", "#us-npa", "#us-nse", "#us-ocf", "#us-ok", "#us-orl", "#us-pam", "#us-pgd",
    "#us-pns", "#us-ppm", "#us-rsw", "#us-sat", "#us-sc", "#us-srq", "#us-tlh", "#us-tn",
    "#us-tpa", "#us-tx", "#us-txk", "#us-tys", "#us-ust", "#us-va", "#us-va-nrv",
    "#us-va-roa", "#us-va-sw", "#us-vps", "#us-wv", "#us-zph",
]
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
