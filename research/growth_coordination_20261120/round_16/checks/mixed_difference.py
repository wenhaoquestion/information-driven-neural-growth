"""Exact eight-cell certificates on the released 2025 validity masks, without outcome values."""

import csv
import gzip
import hashlib
import json
from collections import Counter
from datetime import datetime
from itertools import combinations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "evaluation" / "source"
DAYS = ("weekday", "saturday", "sunday")
DIRECTIONS = ("south", "north")   # Orient -1 then +1.
HOURS = range(24)
CUTS = range(1, 24)
PHYSICAL = tuple(product(CUTS, DAYS))
ALL_CELLS = set(product(HOURS, DAYS, DIRECTIONS))


def load_support():
    path = SOURCE / "direction_reasons.csv.gz"
    receipt = json.loads((SOURCE / "source_verification.json").read_bytes())
    with path.open("rb") as raw:
        digest = hashlib.file_digest(raw, "sha256").hexdigest()
    assert receipt["status"] == "passed" and digest == receipt["reason_file_sha256"]
    counts = Counter()
    intended = Counter()
    first = {}
    seen = set()
    with gzip.open(path, "rt", newline="") as stream:
        for row in csv.DictReader(stream):
            stamp = datetime.fromisoformat(row["timestamp"])
            dr = row["direction"]
            key = (stamp, dr)
            assert key not in seen and stamp.year == 2025 and stamp.tzinfo and dr in DIRECTIONS
            seen.add(key)
            month = row["timestamp"][:7]
            intended[month] += 1
            day = DAYS[max(0, stamp.weekday() - 4)]
            if row["reason"] == "accepted":
                counts[month] += 1
                first.setdefault(month, {}).setdefault((stamp.hour, day, dr), row["timestamp"])
    assert len(seen) == receipt["scored_reason_rows_checked"] and len(intended) == 12
    return intended, counts, first, digest


def make_cube(lo, hi, other, chosen):
    return {(h, j, r): x*y*z for (h,x),(j,y),(r,z) in product(
        ((lo,-1), (hi,1)), ((other,-1), (chosen,1)), (("south",-1), ("north",1)))}


def primitives(cell):
    h,j,r = cell
    return tuple(1 if h>=t else -1 for t in CUTS) + tuple(1 if j==d else -1 for d in DAYS) + (1 if r=="north" else -1,)


AXIS = (0,)*23 + (1,)*3 + (2,)
PAIRS = tuple((a,b) for a,b in combinations(range(27),2) if AXIS[a]!=AXIS[b])
SIGNS = {cell:primitives(cell) for cell in ALL_CELLS}


def certify(cube, cut, target):
    # These basis indicators cover arbitrary bivariate tables on a cube, including intercept and single effects.
    for i,j in combinations(range(3),2):
        totals = Counter()
        for cell,weight in cube.items():
            totals[cell[i],cell[j]] += weight
        assert len(totals) == 4 and all(v == 0 for v in totals.values())
    assert all(sum(w*SIGNS[cell][a]*SIGNS[cell][b] for cell,w in cube.items()) == 0 for a,b in PAIRS)
    a,b,d = cut-1,23+DAYS.index(target),26
    unit = sum(w*SIGNS[cell][a]*SIGNS[cell][b]*SIGNS[cell][d] for cell,w in cube.items())
    assert unit == 8
    # Coefficients are doubled for exact integer verification of all four signed corrections.
    assert [k*unit//2 for k in (-2,-1,1,2)] == [-8,-4,4,8]


def check_exception(cut, target, support):
    assert cut == 1 and ALL_CELLS-support == {(0,target,r) for r in DIRECTIONS}
    wrong = []
    for cell, z in SIGNS.items():
        truth = z[0]*z[23+DAYS.index(target)]*z[26]
        lower = -z[0]*z[26] - sum(z[23+i]*z[26] for i,j in enumerate(DAYS) if j!=target)
        if lower != truth:
            wrong.append(cell)
            assert truth-lower == -4*z[26]
    assert set(wrong) == ALL_CELLS-support


def analyze(first):
    support = set(first)
    # Enumerate the complete direction-crossed cubes once with canonical hour and day coordinates.
    cubes = [(lo,hi,j,k) for lo,hi in combinations(HOURS,2) for j,k in combinations(DAYS,2)
             if all(cell in support for cell in product((lo,hi),(j,k),DIRECTIONS))]
    details = []
    for cut,target in PHYSICAL:
        candidates=[(lo,hi,k if j==target else j) for lo,hi,j,k in cubes if lo<cut<=hi and target in (j,k)]
        record = dict(hour_cut=cut, day_type=target, cube_count=len(candidates))
        if candidates:
            lo,hi,other = candidates[0]
            witness=make_cube(lo,hi,other,target)
            assert set(witness)<=support
            certify(witness,cut,target)
            record["witness"] = [lo,hi,other,target]
        else:
            check_exception(cut,target,support)
            record["pair_sum_alias"] = ["-H1*R", *[f"-D_{j}*R" for j in DAYS if j!=target]]
        details.append(record)
    counts=[r["cube_count"] for r in details]
    return dict(supported_cells=len(support),missing_cells=sorted(ALL_CELLS-support),
                complete_cubes=len(cubes),triples_with_witness=sum(v>0 for v in counts),
                triple_cube_incidences=sum(counts),min_count_among_witnessed=min(v for v in counts if v),
                max_count=max(counts),triples=details,
                first_accepted_timestamps={f"{h:02d}/{j}/{r}":first[h,j,r] for h,j,r in sorted(support)})


def main():
    intended, counts, first, digest = load_support()
    months = {m:dict(intended_direction_hours=intended[m],valid_direction_hours=counts[m],**analyze(first[m]))
              for m in sorted(intended)}
    exceptions = [(m,r["hour_cut"],r["day_type"]) for m,v in months.items() for r in v["triples"] if not r["cube_count"]]
    assert exceptions == [("2025-04",1,"saturday"),("2025-06",1,"sunday")]
    total = sum(v["triples_with_witness"] for v in months.values())
    result = dict(scope="Validity-field calendar support only", source_reason_file_sha256=digest,
                  physical_triples=len(PHYSICAL),basis_pairs=len(PAIRS),triple_months=12*len(PHYSICAL),
                  triple_months_with_witness=total, signed_triple_months_with_witness=4*total,
                  witness_encoding="[lower hour, higher hour, other day type, target day type]; include both directions",
                  oriented_delta_per_signed_coefficient={"-1":-8,"-0.5":-4,"0.5":4,"1":8},
                  exceptions=exceptions,months=months)
    (HERE/"mixed_difference.json").write_text(json.dumps(result,indent=1)+"\n")
    for m,v in months.items():
        print(m, v["valid_direction_hours"], v["supported_cells"], v["complete_cubes"], v["triples_with_witness"],
              v["min_count_among_witnessed"], v["max_count"])
    print("physical triple/month certificates",total,"of",12*len(PHYSICAL))


if __name__=="__main__":
    main()
