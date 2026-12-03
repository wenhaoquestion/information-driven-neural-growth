"""Thomas St precursor. Reads the pinned R17/R18 joint hour source, fits only joint base tables."""
import csv
import hashlib
import importlib.util
import json
import math
import platform
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SOURCE = ROOT / "round_18/evaluation/source"
DIRS = ("north", "south")
JOINT, PRODUCT, BUSY = range(3)
NAMES = ("joint", "product", "ordinary")
RAW_SHA = ("b6fa9961e3675053d34b85767cedb2367934ba6350ed6438dd4c5cd49faef739",
           "fe5edb3121a2160d95f8f0a8981c128a7aab7a9d023c0375802bc0689879b0f9")
SAMPLE_SHA = "70e0b16b8070d2c89ae14de6fba7088a320efbec4ed4003568de0f59896a2465"


@dataclass(frozen=True, slots=True)
class Hour:
    stamp: str
    cell: int
    state: int | None   # 0 quiet, 1 north-only, 2 south-only, 3 both
    ties: tuple
    partial: bool


def load_hours():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("archived_thomas", SOURCE / "issue_grid.py")
    source = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(source)
    rows, report, _ = source.reconstruct()
    assert (report["warm_raw_sha256"], report["raw_response_sha256"]) == RAW_SHA
    assert report["sample_sha256"] == SAMPLE_SHA
    months = defaultdict(list)
    for north, south in zip(rows[::2], rows[1::2], strict=True):
        t, north_dir, _, n, _ = north
        assert south[0] == t and north_dir == "northbound" and south[1] == "southbound"
        s = south[3]
        state = None if n is None or s is None else n + 2*s
        cell = 3*t.hour + max(0, t.weekday()-4)
        stamp = t.isoformat()
        ties = tuple(hashlib.sha256(f"BGT-R15-allocation-v1|{stamp}|{d}".encode()).digest() for d in DIRS)
        months[stamp[:7]].append(Hour(stamp, cell, state, ties, (n is None) != (s is None)))
    assert len(months) == 56
    return dict(months)


def empty_counts():
    return [[0]*4 for _ in range(72)]


@dataclass(frozen=True, slots=True)
class Cell:
    joint: tuple
    product: tuple
    marginal: tuple
    scores: tuple
    winners: tuple
    covariance: Fraction


def make_cell(pooled, quarter):
    # All categories share denominator D; the 32 half-counts introduce an integer 16.
    n, nq = sum(pooled), sum(quarter)
    den = (n+2)*(nq+32)
    q = tuple(Fraction(kq*(n+2)+16*(2*k+1), den) for k, kq in zip(pooled, quarter, strict=True))
    for i in range(4):
        direct = (quarter[i] + 32 * ((pooled[i]+.5)/(n+2))) / (nq+32)
        assert abs(direct-float(q[i])) < 3e-16
    north, south = q[1]+q[3], q[2]+q[3]
    prod = ((1-north)*(1-south), north*(1-south), (1-north)*south, north*south)
    cov = q[3] - prod[3]
    assert sum(q) == sum(prod) == 1 and min(q + prod) > 0
    assert prod[1] + prod[3] == north and prod[2] + prod[3] == south
    assert prod[1] - q[1] == prod[2] - q[2] == cov
    assert prod[1] - prod[2] == north - south == q[1] - q[2]
    # Compute each equivalent sign comparison separately, including exact three-way ties.
    ordering = [(x > y) - (x < y) for x,y in ((q[1],q[2]), (prod[1],prod[2]), (north,south))]
    assert len(set(ordering)) == 1
    winners = tuple(None if sign == 0 else int(sign < 0) for sign in ordering)
    return Cell(q, prod, (north, south), (max(q[1:3]), max(prod[1:3]), max(north,south)), winners, cov)


def schedule(hours, cells):
    # Timestamps are unique. Prefix rank ties with the same cardinal key in every model.
    directions, sortable = [[], [], []], [[], [], []]
    for i, h in enumerate(hours):
        qc = cells[h.cell]
        for j, score in enumerate(qc.scores):
            d = qc.winners[j]
            if d is None:
                d = min(range(2), key=lambda v: (h.ties[v], DIRS[v]))
            directions[j].append(d)
            sortable[j].append((-score, h.ties[d], h.stamp, DIRS[d], i))
    k = len(hours)//10
    ordered = [sorted(entries) for entries in sortable]
    return directions, ordered, [set(e[-1] for e in entries[:k]) for entries in ordered]


def summarize_issue(clock, month, last_release, train_n, hours, cells, directions, ordered, picks):
    dirs = directions[JOINT]
    mismatches = sum(len(set(v)) != 1 for v in zip(*directions, strict=True))
    assert mismatches == 0
    states = Counter((h.cell, h.state) for h in hours)
    assert all(state is not None for _,state in states)
    k = len(picks[0])
    common = picks[JOINT] & picks[PRODUCT]
    r = dict(clock=clock, month=month, last_release=last_release, training_complete_pairs=train_n,
             hours=len(hours), budget=k, same_hours=len(common), replaced_hours=k-len(common),
             common_direction_changes=sum(dirs[i] != directions[PRODUCT][i] for i in common),
             all_direction_disagreements=mismatches, direction_ties=sum(cells[h.cell].winners[JOINT] is None for h in hours))
    for s, name in enumerate(("quiet","north_only","south_only","both_busy")):
        r[name] = sum(cnt for (_, state), cnt in states.items() if state==s)

    # Exact scores and placements above are frozen before this scoring calculation.
    def hits(indices):
        exclusive = sum(hours[i].state == (1,2)[dirs[i]] for i in indices)
        both = sum(hours[i].state == 3 for i in indices)
        return exclusive, exclusive+both

    r["common_exclusive_hits"], r["common_busy_hits"] = hits(common)
    for j, label in enumerate(NAMES):
        ids = picks[j]
        r[label+"_exclusive_hits"], r[label+"_busy_hits"] = hits(ids)
        r[label+"_north_selected"] = sum(dirs[i]==0 for i in ids)
        r[label+"_schedule_sha256"] = hashlib.sha256("".join(
            f"{hours[e[-1]].stamp}|{DIRS[dirs[e[-1]]]}\n" for e in ordered[j][:k]).encode()).hexdigest()
        if j == BUSY:
            continue
        cutoff = ordered[j][k-1]
        c = cells[hours[cutoff[-1]].cell]
        r[label+"_cutoff_probability"] = float(-cutoff[0])
        r[label+"_cutoff_covariance"] = float(c.covariance)
        r[label+"_cutoff_other_model_probability"] = float(c.scores[1-j])
        r[label+"_cutoff_tied_hours"] = sum(e[0]==cutoff[0] for e in ordered[j])
        r[label+"_cutoff_gap_to_next"] = float(ordered[j][k][0] - cutoff[0])
        r[label+"_selected_mean_covariance"] = math.fsum(float(cells[hours[i].cell].covariance) for i in ids)/k
        unique = ids-common
        r[label+"_unique_exclusive_hits"], r[label+"_unique_busy_hits"] = hits(unique)
        r[label+"_unique_mean_covariance"] = (math.fsum(float(cells[hours[i].cell].covariance) for i in unique)
                                              /len(unique) if unique else None)

    # Matched-budget contrast at the cutoff. Summing by calendar cell keeps the
    # algebra exact while charging only distinct cells to this descriptive check.
    net_cells = Counter(hours[i].cell for i in picks[JOINT]-common)
    net_cells.subtract(hours[i].cell for i in picks[PRODUCT]-common)
    joint_edge = sum(cells[c].scores[JOINT]*count for c,count in net_cells.items())
    product_edge = -sum(cells[c].scores[PRODUCT]*count for c,count in net_cells.items())
    excess_cov = -sum(cells[c].covariance*count for c,count in net_cells.items())
    assert joint_edge >= 0 and product_edge >= 0 and joint_edge+product_edge==excess_cov
    r["joint_expected_exclusive_edge_own_schedule"] = float(joint_edge)
    r["product_expected_exclusive_edge_own_schedule"] = float(product_edge)
    r["extra_covariance_on_product_schedule"] = float(excess_cov)

    def sum_losses(fn):
        return math.fsum(-cnt * math.log(float(fn(cells[c], state))) for (c,state),cnt in states.items())
    r["joint_nats"] = sum_losses(lambda c,s: c.joint[s])
    r["product_nats"] = sum_losses(lambda c,s: c.product[s])
    r["north_marginal_nats"] = sum_losses(lambda c,s: c.marginal[0] if s%2 else 1-c.marginal[0])
    r["south_marginal_nats"] = sum_losses(lambda c,s: c.marginal[1] if s>=2 else 1-c.marginal[1])
    assert abs(r["product_nats"] - r["north_marginal_nats"] - r["south_marginal_nats"]) < 2e-12
    assert r["joint_exclusive_hits"] - r["product_exclusive_hits"] == (
        r["joint_unique_exclusive_hits"] - r["product_unique_exclusive_hits"])
    r["covariance_positive_hours"] = sum(cells[h.cell].covariance > 0 for h in hours)
    r["covariance_negative_hours"] = sum(cells[h.cell].covariance < 0 for h in hours)
    return r


def replay(months, delay):
    keys = sorted(months)
    pooled, seasonal = empty_counts(), [empty_counts() for _ in range(4)]
    timing = Counter()
    release_rows = 0
    work = Counter()
    results = []
    for i,month in enumerate(keys):
        clock = "delayed" if delay == 2 else "prompt"
        if i >= delay:
            start = perf_counter()
            due = keys[i-delay]
            qi = (int(due[5:])-1)//3
            for h in months[due]:
                work["released_pair_rows_inspected"] += 1
                if h.state is not None:
                    pooled[h.cell][h.state] += 1
                    seasonal[qi][h.cell][h.state] += 1
                    release_rows += 1
            timing["update"] += perf_counter()-start
        if month < "2024-01":
            continue
        start = perf_counter()
        qi = (int(month[5:])-1)//3
        cells = [make_cell(p, q) for p,q in zip(pooled, seasonal[qi], strict=True)]
        timing["table_build_with_exact_checks"] += perf_counter()-start
        start = perf_counter()
        directions, ordered, picks = schedule(months[month], cells)
        timing["three_rankings"] += perf_counter()-start
        start = perf_counter()
        results.append(summarize_issue(clock, month, due, release_rows, months[month], cells, directions, ordered, picks))
        timing["score_and_verify"] += perf_counter()-start
        work["scored_cell_distributions"] += len(cells)
        work["rank_records"] += 3*len(months[month])
    work["complete_pair_updates"] = release_rows
    return results, dict(work=work, seconds=timing)


def aggregate(rows):
    totals = []
    for clock in ("delayed", "prompt"):
        for window, year in (("2024-25",False),("2026-Jan-Aug",True)):
            selected = [r for r in rows if r["clock"]==clock and r["month"].startswith("2026")==year]
            additive = ("hours","budget","same_hours","replaced_hours","common_direction_changes","all_direction_disagreements","direction_ties",
                        "quiet","north_only","south_only","both_busy","common_exclusive_hits","common_busy_hits",
                        "covariance_positive_hours","covariance_negative_hours",
                        "joint_nats","product_nats","north_marginal_nats","south_marginal_nats",
                        "joint_expected_exclusive_edge_own_schedule","product_expected_exclusive_edge_own_schedule",
                        "extra_covariance_on_product_schedule")
            metrics = {key:sum(r[key] for r in selected) for key in additive}
            differences = [r["joint_exclusive_hits"]-r["product_exclusive_hits"] for r in selected]
            metrics["joint_more_equal_fewer_exclusive_months"] = [sum(x>0 for x in differences),
                                                                sum(x==0 for x in differences),
                                                                sum(x<0 for x in differences)]
            for label in NAMES:
                for field in ("exclusive_hits","busy_hits","north_selected"):
                    metrics[label+"_"+field] = sum(r[label+"_"+field] for r in selected)
                if label == "ordinary":
                    continue
                covs = [r[label+"_cutoff_covariance"] for r in selected]
                metrics[label+"_cutoff_covariance_range"] = [min(covs),max(covs)]
                metrics[label+"_mean_cutoff_covariance"] = math.fsum(covs)/len(covs)
                metrics[label+"_mean_selected_covariance"] = math.fsum(
                    r["budget"]*r[label+"_selected_mean_covariance"] for r in selected)/metrics["budget"]
            totals.append(dict(clock=clock, window=window, **metrics))
    return totals


def main():
    start = perf_counter()
    months = load_hours()
    load_seconds = perf_counter()-start
    rows, costs = [], {}
    for delay in (2,1):
        out, cost = replay(months, delay)
        rows.extend(out)
        costs[delay] = cost
    warm = [h for m,hs in months.items() if m<"2024-01" for h in hs]
    summary = dict(scope="Thomas Street archived precursor, no Elliott Bay observations or tree",
                   archive_raw_sha256=RAW_SHA, source_sample_sha256=SAMPLE_SHA, warm_intended_hours=len(warm),
                   warm_complete_pairs=sum(h.state is not None for h in warm), warm_partial_pairs=sum(h.partial for h in warm),
                   warm_fully_missing=sum(h.state is None and not h.partial for h in warm),
                   means="Cutoff covariances average issue months equally. Selected covariance averages assignments.",
                   costs=dict(python=sys.version.split()[0], machine=platform.machine(), platform=platform.system(),
                              source_validation_and_hour_preparation_seconds=load_seconds, by_delay=costs),
                   totals=aggregate(rows))
    path = Path(__file__).with_suffix(".csv")
    with path.open("w",newline="") as f:
        w = csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
    summary["monthly_csv_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    Path(__file__).with_suffix(".json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
    for t in summary["totals"]:
        print(*(t[k] for k in ("clock","window","budget","replaced_hours","joint_exclusive_hits","product_exclusive_hits",
                               "joint_busy_hits","product_busy_hits","ordinary_busy_hits","joint_nats","product_nats")))


if __name__ == "__main__":
    main()
