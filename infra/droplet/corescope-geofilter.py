#!/usr/bin/env python3
"""Limit CoreScope to the Acadiana (us-la-lft) area: hide nodes located outside it.

Sets geo_filter in /root/meshcore-data/config.json to the us-la-lft boundary (the same one the
Scope Finder and the Repeater Directory sync use, from assets/data/la-regions.json) plus a
buffer, and foreignAdverts.mode = "drop" so adverts from outside it are ignored. In the default
"flag" mode an outside node that adverts again is tagged foreign and shown anyway.

Nodes with no location are always kept. Nothing is deleted: removing geo_filter (or running with
--off) brings hidden nodes back. Writes a backup first and edits the file in place (same inode).
Run on the droplet, then: docker restart corescope-prod
  curl -fsSL https://raw.githubusercontent.com/RobbieBott/Acadiana-mesh-site/<commit>/infra/droplet/corescope-geofilter.py -o /tmp/csg.py && python3 /tmp/csg.py
"""
import json, shutil, sys, time

PATH = "/root/meshcore-data/config.json"
BUFFER_KM = 10

# us-la-lft boundary as [lat, lon] (CoreScope's order).
POLYGON = [
    [30.037, -92.737], [30.038, -92.616], [29.527, -92.617], [29.481, -92.294],
    [29.492, -92.232], [29.532, -92.147], [29.531, -92.078], [29.506, -92.046],
    [29.471, -92.023], [29.461, -91.984], [29.439, -91.965], [29.42, -91.913],
    [29.396, -91.911], [29.375, -91.898], [29.359, -91.86], [29.366, -91.823],
    [29.396, -91.777], [29.361, -91.712], [29.376, -91.644], [29.362, -91.619],
    [29.359, -91.592], [29.508, -91.591], [29.661, -91.723], [29.673, -91.935],
    [29.846, -91.711], [29.945, -91.624], [29.971, -91.255], [30, -91.259],
    [30.001, -91.236], [30.032, -91.222], [30.042, -91.225], [30.031, -91.245],
    [30.059, -91.269], [30.061, -91.354], [30.055, -91.367], [30.082, -91.372],
    [30.102, -91.389], [30.103, -91.464], [30.114, -91.472], [30.131, -91.461],
    [30.143, -91.472], [30.186, -91.472], [30.202, -91.49], [30.229, -91.475],
    [30.24, -91.508], [30.242, -91.563], [30.26, -91.59], [30.277, -91.59], [30.31, -91.621],
    [30.354, -91.625], [30.365, -91.648], [30.378, -91.629], [30.394, -91.625],
    [30.443, -91.64], [30.475, -91.675], [30.481, -91.692], [30.498, -91.701],
    [30.498, -91.756], [30.509, -91.75], [30.512, -91.731], [30.567, -91.757],
    [30.617, -91.754], [30.633, -91.741], [30.659, -91.746], [30.67, -91.731],
    [30.702, -91.734], [30.741, -91.758], [30.757, -91.755], [30.785, -91.769],
    [30.811, -91.807], [30.829, -91.798], [30.841, -91.805], [30.848, -91.815],
    [30.848, -92.238], [30.892, -92.238], [30.936, -92.281], [30.965, -92.281],
    [30.963, -92.331], [30.971, -92.325], [30.97, -92.344], [30.982, -92.342],
    [31.002, -92.388], [30.992, -92.409], [30.975, -92.419], [30.952, -92.48],
    [30.918, -92.481], [30.902, -92.495], [30.893, -92.525], [30.903, -92.548],
    [30.896, -92.598], [30.582, -92.598], [30.566, -92.583], [30.535, -92.599],
    [30.521, -92.622], [30.505, -92.615], [30.484, -92.633], [30.422, -92.595],
    [30.407, -92.605], [30.39, -92.604], [30.378, -92.63], [30.345, -92.627],
    [30.336, -92.619], [30.318, -92.629], [30.306, -92.623], [30.23, -92.627],
    [30.207, -92.603], [30.202, -92.584], [30.197, -92.595], [30.18, -92.593],
    [30.175, -92.619], [30.159, -92.608], [30.141, -92.626], [30.094, -92.619],
    [30.092, -92.628], [30.078, -92.631], [30.072, -92.639], [30.078, -92.655],
    [30.069, -92.661], [30.071, -92.674], [30.037, -92.737]
]

backup = "/root/archive/config.json.before-geofilter-" + time.strftime("%Y%m%d-%H%M")
shutil.copy2(PATH, backup)
with open(PATH) as f:
    cfg = json.load(f)

if "--off" in sys.argv:
    cfg.pop("geo_filter", None)
    cfg["foreignAdverts"] = {"mode": "flag"}
else:
    cfg["geo_filter"] = {"polygon": POLYGON, "bufferKm": BUFFER_KM}
    cfg["foreignAdverts"] = {"mode": "drop"}

with open(PATH, "r+") as f:  # in place: config.json sits on a bind mount
    f.seek(0)
    json.dump(cfg, f, indent=2, ensure_ascii=False)
    f.write("\n")
    f.truncate()

print("backup:", backup)
gf = cfg.get("geo_filter")
print("geo_filter:", "off" if not gf else f"{len(gf['polygon'])} points, bufferKm {gf['bufferKm']}")
print("foreignAdverts:", cfg["foreignAdverts"])
