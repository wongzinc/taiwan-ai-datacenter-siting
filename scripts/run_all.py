"""V101 MCDA reproduction from public or locally regenerated network metrics."""
import argparse
import csv
import hashlib
import math
from collections import Counter
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed"
OUT = ROOT / "results"
RADII = (10, 20, 30, 50)
ALPHAS = (0, .25, .5, .75, 1)
TOL = 1e-8
NAMES = dict(NK="南崗", CH="全興", PN="屏南", KH="南科高雄", HS="新竹")
IDS = list(NAMES)
EXPECTED = "c64ca9fc4518be8e3b5419a2d4e8c0a5c049630e07f4026fdfcc735b29014e35"

def read(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def indexed(name, key="park_id"):
    rows = read(DATA / name)
    result = {r[key]: r for r in rows}
    if len(rows) != len(result):
        raise ValueError("Duplicate key in " + str(name))
    return result

def write(name, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def mm(values, cost=False):
    lo, hi = min(values), max(values)
    if not all(math.isfinite(x) for x in values):
        raise ValueError("Nonfinite input")
    if hi == lo:
        return None
    return [((hi-x) if cost else (x-lo))/(hi-lo) for x in values]

def blend(x, y, a):
    if x is None and y is None:
        raise ValueError("No informative indicators")
    if x is None:
        return y
    if y is None:
        return x
    return [a*i+(1-a)*j for i,j in zip(x,y)]

def ranks(values):
    return [1+sum(y>x for y in values) for x in values]

def verify_gis(path, parks, metrics):
    from pyproj import Geod
    facilities = [f for f in read(path) if f["include"].strip().lower()=="true"]
    if len(facilities)!=14:
        raise ValueError("Expected 14 audited facilities")
    geo = Geod(ellps="WGS84")
    for i in IDS:
        p = parks[i]
        ds = [geo.inv(float(p["longitude"]),float(p["latitude"]),float(f["longitude"]),float(f["latitude"]))[2]/1000 for f in facilities]
        assert abs(min(ds)-float(metrics[i]["distance_km"]))<TOL
        for r in RADII:
            assert sum(d<=r for d in ds)==int(metrics[i][f"count_{r}km"])
    print("PASS: GIS aggregate verification (70 distances computed locally)")

def main():
    global OUT
    parser = argparse.ArgumentParser()
    parser.add_argument("--facility-audit", type=Path)
    parser.add_argument("--network-metrics", type=Path, default=DATA / "network_metrics.csv",
                        help="Public reference metrics or locally regenerated GIS metrics")
    parser.add_argument("--output-dir", type=Path, default=OUT)
    parser.add_argument("--reference-scores", type=Path,
                        help="Optional archived mcda_sensitivity.csv for all-score comparison")
    args = parser.parse_args()
    OUT = args.output_dir.resolve()
    parks = indexed("park_points.csv")
    subst = indexed("substations.csv")
    region = indexed("regional_power.csv","power_region")
    water = indexed("water_inputs.csv")
    metrics = indexed(args.network_metrics.resolve())
    if any(set(d)!=set(IDS) for d in (parks,subst,water,metrics)):
        raise ValueError("Candidate set mismatch")
    if args.facility_audit:
        verify_gis(args.facility_audit,parks,metrics)
    surplus = {k:float(v["peak_supply_assumed_mw"])-float(v["peak_demand_assumed_mw"]) for k,v in region.items()}
    rr = mm([surplus[parks[i]["power_region"]] for i in IDS])
    re = mm([float(subst[i]["published_utilization_pct"]) for i in IDS],True)
    E = blend(rr,re,.5)
    daily = [float(water[i]["annual_supply"])/365 for i in IDS]
    util = [100*v/float(water[i]["capacity_2025"]) for i,v in zip(IDS,daily)]
    W = mm(util,True)
    D = mm([float(metrics[i]["distance_km"]) for i in IDS],True)
    counts = {r:mm([int(metrics[i][f"count_{r}km"]) for i in IDS]) for r in RADII}
    def network(r,a):
        return blend(D,counts[r],a)
    N = network(20,.5)
    overall = [100*(e+w+n)/3 for e,w,n in zip(E,W,N)]
    base = [dict(park_id=i,park_name=NAMES[i],electric=100*e,water=100*w,network=100*n,overall=s,rank=r) for i,e,w,n,s,r in zip(IDS,E,W,N,overall,ranks(overall))]
    ref = {r["park_id"]:r for r in read(ROOT/"docs/reference_baseline.csv")}
    for row in base:
        for key in ("electric","water","network","overall","rank"):
            assert abs(row[key]-float(ref[row["park_id"]][key]))<TOL,(row,key)
    write("baseline_scores.csv",base)
    write("normalized_matrix.csv",[dict(park_id=i,r_region=r,r_equipment=q,r_water=w,r_distance=d,r_count_20km=c) for i,r,q,w,d,c in zip(IDS,rr,re,W,D,counts[20])])
    write("power_scores.csv",[dict(park_id=i,surplus=surplus[parks[i]["power_region"]],r_region=r,r_equipment=q,power_score=100*e,rank=k) for i,r,q,e,k in zip(IDS,rr,re,E,ranks(E))])
    write("water_scores.csv",[dict(park_id=i,daily_supply=d,util_pct=u,score=100*w,rank=k) for i,d,u,w,k in zip(IDS,daily,util,W,ranks(W))])
    er=[]; nr=[]
    for a in range(101):
        s=[100*v for v in blend(rr,re,a/100)]
        er.extend(dict(park_id=i,region_weight_pct=a,score=v,rank=k) for i,v,k in zip(IDS,s,ranks(s)))
    for r in RADII:
        s=[100*v for v in network(r,.5)]
        nr.extend(dict(park_id=i,radius_km=r,alpha=.5,score=v,rank=k) for i,v,k in zip(IDS,s,ranks(s)))
    write("power_weight_sensitivity.csv",er)
    write("network_radius_sensitivity.csv",nr)
    weights=[(i/20,j/20,(20-i-j)/20) for i in range(21) for j in range(21-i)]
    records=[]; winners=[]
    for r,a,(we,ww,wn) in product(RADII,ALPHAS,weights):
        ns=network(r,a)
        scores=[100*(we*e+ww*w+wn*n) for e,w,n in zip(E,W,ns)]
        key=dict(capacity_scenario="base",radius_km=r,alpha=a,w_E=we,w_W=ww,w_N=wn)
        win=";".join(i for i,v in zip(IDS,scores) if abs(v-max(scores))<TOL)
        winners.append(dict(**key,winners=win))
        records.extend(dict(**key,park_id=i,E=e,W=w,N=n,score=s) for i,e,w,n,s in zip(IDS,E,W,ns,scores))
    assert len(winners)==4620 and len(records)==23100
    digest=hashlib.sha256(("\n".join(x["winners"] for x in winners)+"\n").encode()).hexdigest()
    assert digest==EXPECTED, digest
    if args.reference_scores:
        def score_key(row):
            return (row["capacity_scenario"], float(row["radius_km"]), float(row["alpha"]),
                    float(row["w_E"]), float(row["w_W"]), float(row["w_N"]), row["park_id"])
        reference_rows = read(args.reference_scores)
        reference = {score_key(row): row for row in reference_rows}
        actual = {score_key(row): row for row in records}
        if len(reference_rows) != len(reference) or reference.keys() != actual.keys():
            raise ValueError("Archived score scenario keys do not match")
        errors = [abs(float(actual[k][field]) - float(reference[k][field]))
                  for k in actual for field in ("E", "W", "N", "score")]
        if not all(math.isfinite(e) and e < TOL for e in errors):
            raise ValueError("Archived sensitivity scores differ")
        print(f"PASS: all 23,100 original scenario score rows, maximum difference {max(errors):.3g}")
    count=Counter(x["winners"] for x in winners)
    summary=[dict(park_id=i,park_name=NAMES[i],sole_first=count[i]) for i in IDS]
    summary.append(dict(park_id="TIE",park_name="並列第一",sole_first=sum(v for k,v in count.items() if ";" in k)))
    write("rank_sensitivity.csv",winners)
    write("mcda_sensitivity.csv",records)
    write("winner_summary.csv",summary)
    print("PASS: five baseline scores, all 4,620 scenario winners, 23,100 scores generated.")
    for row in summary:
        print(row)

if __name__ == "__main__":
    main()
