"""Reproduce V101 network GIS metrics from a locally authorized facility audit.

No network requests. Facility-level outputs are private by default.
"""
import argparse
import csv
import math
from pathlib import Path

from pyproj import Geod

ROOT = Path(__file__).resolve().parents[1]
RADII = (10, 20, 30, 50)
IDS = ("NK", "CH", "PN", "KH", "HS")
TOL = 1e-8  # km
METRIC_FIELDS = ["park_id", "distance_km", *(f"count_{r}km" for r in RADII)]
DISTANCE_FIELDS = ["park_id", "facility_id", "distance_km"]


def read(path, fields):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not set(fields).issubset(reader.fieldnames or []):
            raise ValueError("Missing required CSV fields: " + str(path))
        rows = list(reader)
    if not rows:
        raise ValueError("Empty CSV: " + str(path))
    return rows


def keyed(rows, fields):
    result = {}
    for row in rows:
        key = tuple(row[field].strip() for field in fields)
        if not all(key) or key in result:
            raise ValueError("Empty or duplicate key in CSV: " + ", ".join(fields))
        result[key] = row
    return result


def coordinates(row):
    lon, lat = float(row["longitude"]), float(row["latitude"])
    if not (math.isfinite(lon) and math.isfinite(lat)
            and -180 <= lon <= 180 and -90 <= lat <= 90):
        raise ValueError("Invalid WGS84 coordinates")
    return lon, lat


def included_facilities(rows):
    keyed(rows, ("id",))
    included = []
    for row in rows:
        flag = row["include"].strip().lower()
        if flag not in ("true", "false"):
            raise ValueError("include must be True or False")
        if flag == "true":
            if not row["name"].strip():
                raise ValueError("An included facility must have a name")
            coordinates(row)
            included.append(row)
    return included


def calculate(parks, facilities):
    """Ellipsoidal geodesics; inclusive radius counts; no rounding before counts."""
    geo = Geod(ellps="WGS84")
    distances, metrics, details = [], [], []
    for p in parks:
        lon, lat = coordinates(p)
        values = []
        for f in facilities:
            flon, flat = coordinates(f)
            d = geo.inv(lon, lat, flon, flat)[2] / 1000
            values.append((f, d))
            distances.append(dict(park_id=p["park_id"], facility_id=f["id"],
                                  distance_km=d))
        nearest, distance = min(values, key=lambda item: item[1])
        metric = dict(park_id=p["park_id"], distance_km=distance,
                      **{f"count_{r}km": sum(d <= r for _, d in values) for r in RADII})
        metrics.append(metric)
        details.append(dict(**metric, nearest=nearest["name"], nearest_id=nearest["id"]))
    return distances, metrics, details


def compare_distances(actual, reference):
    a = keyed(actual, ("park_id", "facility_id"))
    b = keyed(reference, ("park_id", "facility_id"))
    if a.keys() != b.keys():
        raise ValueError("Reference distance pairs do not match")
    errors = [abs(float(a[k]["distance_km"]) - float(b[k]["distance_km"])) for k in a]
    if not all(math.isfinite(e) and e < TOL for e in errors):
        raise ValueError("A distance differs from the archived reference")
    return max(errors)


def compare_metrics(actual, reference):
    a = keyed(actual, ("park_id",))
    b = keyed(reference, ("park_id",))
    if a.keys() != b.keys():
        raise ValueError("Reference park IDs do not match")
    for k in a:
        error = abs(float(a[k]["distance_km"]) - float(b[k]["distance_km"]))
        if not math.isfinite(error) or error >= TOL:
            raise ValueError("Nearest distance differs from reference")
        for field in ("nearest", "nearest_id"):
            if field in b[k] and a[k].get(field) != b[k][field]:
                raise ValueError("Nearest facility differs from reference")
        for r in RADII:
            field = f"count_{r}km"
            if int(a[k][field]) != int(b[k][field]):
                raise ValueError("Facility count differs from reference")


def write(path, rows, fields):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--facility-audit", type=Path, required=True,
                        help="Locally authorized original audit CSV (23 candidates)")
    parser.add_argument("--parks", type=Path, default=ROOT / "data/processed/park_points.csv")
    parser.add_argument("--reference-metrics", type=Path,
                        default=ROOT / "data/processed/network_metrics.csv")
    parser.add_argument("--reference-distances", type=Path,
                        help="Optional authorized archived 70 distance rows")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "private_gis_results")
    args = parser.parse_args()
    parks = keyed(read(args.parks, ("park_id", "latitude", "longitude")), ("park_id",))
    if set(parks) != {(i,) for i in IDS}:
        raise ValueError("Expected the five original candidate parks")
    audit = read(args.facility_audit, ("id", "name", "latitude", "longitude", "include"))
    facilities = included_facilities(audit)
    if len(audit) != 23 or len(facilities) != 14:
        raise ValueError("Expected original inventory of 23 candidates, 14 included")
    # Keep original park and facility ordering; references are joined by ID.
    distances, metrics, details = calculate([parks[(i,)] for i in IDS], facilities)
    compare_metrics(details, read(args.reference_metrics, METRIC_FIELDS))
    if args.reference_distances:
        err = compare_distances(distances, read(args.reference_distances, DISTANCE_FIELDS))
        print(f"PASS: all 70 original distance pairs, maximum absolute difference {err:.3g} km")
    else:
        print("70 distance pairs generated; individual archived distances not compared.")
    print("PASS: 5 nearest distances and 20 radius counts match public reference.")
    out = args.out_dir.resolve()
    if out == ROOT or out.is_relative_to(ROOT / "data") or out.is_relative_to(ROOT / "results"):
        raise ValueError("Use a separate private output directory, not public data/ or results/")
    out.mkdir(parents=True, exist_ok=True)
    write(out / "distances.csv", distances, DISTANCE_FIELDS)
    write(out / "network_metrics.csv", metrics, METRIC_FIELDS)
    write(out / "network_metrics_details.csv", details, METRIC_FIELDS + ["nearest", "nearest_id"])
    print(f"Local outputs: {out} (keep facility-level outputs private)")


if __name__ == "__main__":
    main()
