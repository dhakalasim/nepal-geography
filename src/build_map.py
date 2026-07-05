import json, math, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

LAT0 = 28.4
COS_LAT0 = math.cos(math.radians(LAT0))
MINLON = 80.05125
SCALE = 200.0  # degrees -> svg units multiplier (before cos correction on x)

def project(lon, lat):
    x = (lon - MINLON) * COS_LAT0 * SCALE
    y = (30.6 - lat) * SCALE
    return round(x, 2), round(y, 2)

def ring_to_path(ring):
    pts = [project(lon, lat) for lon, lat in ring]
    d = "M" + " L".join(f"{x},{y}" for x, y in pts) + " Z"
    return d

def geom_to_path(geom):
    t = geom["type"]
    if t == "Polygon":
        return "".join(ring_to_path(r) for r in geom["coordinates"])
    elif t == "MultiPolygon":
        return "".join(ring_to_path(r) for poly in geom["coordinates"] for r in poly)
    return ""

def geom_bbox_centroid(geom):
    # area-weighted centroid across all exterior rings (approx, ignores holes), plus bbox
    t = geom["type"]
    polys = geom["coordinates"] if t == "MultiPolygon" else [geom["coordinates"]]
    minx = miny = 1e18
    maxx = maxy = -1e18
    cx_total = cy_total = area_total = 0.0
    for poly in polys:
        ring = poly[0]
        pts = [project(lon, lat) for lon, lat in ring]
        for x, y in pts:
            minx = min(minx, x); maxx = max(maxx, x)
            miny = min(miny, y); maxy = max(maxy, y)
        a = 0.0
        cx = cy = 0.0
        n = len(pts)
        for i in range(n - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            cross = x0 * y1 - x1 * y0
            a += cross
            cx += (x0 + x1) * cross
            cy += (y0 + y1) * cross
        a *= 0.5
        if abs(a) > 1e-9:
            cx /= (6 * a)
            cy /= (6 * a)
            cx_total += cx * abs(a)
            cy_total += cy * abs(a)
            area_total += abs(a)
    if area_total > 0:
        centroid = (round(cx_total / area_total, 2), round(cy_total / area_total, 2))
    else:
        centroid = (round((minx + maxx) / 2, 2), round((miny + maxy) / 2, 2))
    bbox = [round(minx, 2), round(miny, 2), round(maxx, 2), round(maxy, 2)]
    return bbox, centroid

def norm_district(name):
    n = name.upper().replace("_", " ").replace("-", " ").strip()
    n = re.sub(r"\s+", " ", n)
    overrides = {
        "CHITAWAN": "CHITWAN",
        "KABHREPALANCHOK": "KAVREPALANCHOWK",
        "KAPILBASTU": "KAPILVASTU",
        "MAKAWANPUR": "MAKWANPUR",
        "DHANUSHA": "DHANUSA",
        "TERHATHUM": "TEHRATHUM",
        "NAWALPARASI E": "NAWALPUR",
        "NAWALPARASI W": "PARASI",
        "RUKUM E": "EASTERN RUKUM",
        "RUKUM W": "WESTERN RUKUM",
    }
    return overrides.get(n, n)

provinces_geo = json.load(open(f"{DATA}/provinces.geojson"))
districts_geo = json.load(open(f"{DATA}/districts.geojson"))
local_geo = json.load(open(f"{DATA}/municipalities.geojson"))
provinces_data = json.load(open(f"{DATA}/provinces_data.json"))

try:
    districts_data = json.load(open(f"{DATA}/districts_data.json"))
except FileNotFoundError:
    districts_data = {}

out_provinces = []
for f in provinces_geo["features"]:
    p = f["properties"]
    pid = str(p["id"])
    bbox, centroid = geom_bbox_centroid(f["geometry"])
    entry = {
        "id": pid,
        "name": p["name"],
        "capital": p.get("capital"),
        "path": geom_to_path(f["geometry"]),
        "bbox": bbox,
        "centroid": centroid,
    }
    entry.update(provinces_data.get(pid, {}))
    out_provinces.append(entry)

out_districts = []
dist_key_to_id = {}
for i, f in enumerate(districts_geo["features"]):
    p = f["properties"]
    norm = norm_district(p["DISTRICT"])
    did = f"d{i}"
    dist_key_to_id[norm] = did
    bbox, centroid = geom_bbox_centroid(f["geometry"])
    entry = {
        "id": did,
        "name": p["DISTRICT"].title(),
        "hq": p.get("HQ", "").title(),
        "province_id": str(p["PROVINCE"]),
        "path": geom_to_path(f["geometry"]),
        "bbox": bbox,
        "centroid": centroid,
    }
    extra = districts_data.get(norm)
    if extra:
        entry.update(extra)
    out_districts.append(entry)

out_muni = []
unmatched = set()
for i, f in enumerate(local_geo["features"]):
    p = f["properties"]
    norm = norm_district(p["district"])
    did = dist_key_to_id.get(norm)
    if did is None:
        unmatched.add(p["district"])
    bbox, centroid = geom_bbox_centroid(f["geometry"])
    entry = {
        "id": f"m{i}",
        "name": p["locallevel_name"],
        "name_np": p.get("locallevel_name_nepali"),
        "type": p["locallevel_type"],
        "district_id": did,
        "province_id": str(p["province"]),
        "wards": int(p["wards"]) if p.get("wards") else None,
        "path": geom_to_path(f["geometry"]),
        "bbox": bbox,
        "centroid": centroid,
    }
    out_muni.append(entry)

print("unmatched district refs from local geojson:", unmatched)
print("provinces:", len(out_provinces), "districts:", len(out_districts), "municipalities:", len(out_muni))
print("districts with culture data merged:", sum(1 for d in out_districts if "ethnic_groups" in d))

data = {"provinces": out_provinces, "districts": out_districts, "municipalities": out_muni}
with open(f"{DATA}/map_data.json", "w") as fh:
    json.dump(data, fh, separators=(",", ":"), ensure_ascii=False)

print("map_data.json size:", os.path.getsize(f"{DATA}/map_data.json") / 1024, "KB")
