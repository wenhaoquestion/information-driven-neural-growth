"""Independent replay of the Burke-Gilman parent extension trial.

Run from the project root with .venv/bin/python -B
research/growth_coordination_20261120/round_16/evaluation/verify.py.
Pass --fixtures-only to use invented panels; --output PATH stores the completed JSON receipt.
"""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
import io
import itertools
import json
import math
from pathlib import Path
import statistics
import sys
from types import SimpleNamespace
from urllib.parse import parse_qs, urlparse
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
ROOT = HERE.parents[3]
PREVIOUS = ROUND.parent / "round_15/evaluation/verify.py"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


assert (
    digest(PREVIOUS)
    == "f5adb73be4a56c6f7f056a6883cd97561b6da724d5ec9f066b278c6f739a6424"
)
spec = importlib.util.spec_from_file_location("r16_previous_audit", PREVIOUS)
r15 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r15
spec.loader.exec_module(r15)
r13, r12 = r15.r13, r15.r12
close, subset = r13.close, r13.subset
WARM = 96
SCORE = 12
BASES = ("base", "quarter", "cell144")
GATES = ("parent", "flat", "shifted", "ranked", "pair")
CONTROL = ("anchor", "fixed_pair", "fixed_child", "fixed_flat", "immediate")
LABELS = (*GATES, *CONTROL, *BASES)
CLOCKS = {"delayed": 2, "prompt": 1}
AXES = (tuple(range(23)), (23, 24, 25), (26,))
PAIRS = r15.PAIRS
TRIPLES = tuple(itertools.product(*AXES))
OFFSETS = (-1.0, -0.5, 0.5, 1.0)
DECAY = 2 ** (-0.25)
assert len(TRIPLES) == 69
EMPTY = ()


def entries(terms):
    return (EMPTY, *[(tuple(s), j) for s in terms for j in range(4)])


def signed_rows(signs, terms):
    if not terms:
        return np.zeros((len(signs), 1), np.int8)
    # Unit of half a logit. Equality of integer columns is exact equality of forecasts
    # on the selected cells for a fixed q and warm A, including the empty state.
    products = np.column_stack(
        [np.prod(signs[:, g], axis=1, dtype=np.int8) for g in terms]
    )
    signed = (products[:, :, None] * np.array([-2, -1, 1, 2], np.int8)).reshape(
        len(signs), -1
    )
    return np.column_stack((np.zeros(len(signs), np.int8), signed))


def children(generating_pair, triples):
    if not generating_pair:
        return ()
    return tuple(s for s in triples if set(generating_pair) <= set(s))


def libraries(a, p, axes, pairs, triples):
    term = a[0] if a else ()
    shift = {j: g[(i + 1) % len(g)] for g in axes for i, j in enumerate(g)}
    parallel = tuple(sorted(shift[i] for i in term))
    return dict(
        parent=children(term, triples),
        flat=tuple(triples),
        shifted=children(parallel, triples),
        ranked=children(p[0], triples),
        pair=tuple(s for s in pairs if s != term),
    )


def cell_losses(month, states, base_shift):
    # All states' loss on the immutable prelabel q, computed with nine integer shifts.
    eta = np.log(month.base) - np.log1p(-month.base)
    shifted = eta[:, None] + np.arange(-4, 5)[None, :] * 0.5
    ng, po = month.counts.T
    loss = ng[:, None] * np.logaddexp(0.0, shifted) + po[:, None] * np.logaddexp(
        0.0, -shifted
    )
    index = 4 + base_shift[:, None] + states
    return np.take_along_axis(loss, index, axis=1).sum(axis=0)


def prob(q, shift):
    return q / (q + (1.0 - q) * np.exp(-0.5 * shift)) if np.any(shift) else q.copy()


def warm_table(months, states, anchor_shift):
    values = np.zeros(states.shape[1])
    for m in months:
        losses = cell_losses(m, states, anchor_shift)
        values = DECAY * values + (losses[0] - losses)
    return values


def warm_select(loss_gains, allow_empty=True):
    start = 0 if allow_empty else 1
    return int(np.argmax(np.round(loss_gains[start:], 12))) + start


@dataclass
class Step:
    t: int
    served: int = 0
    nominee: int | None = None
    open_origin: int | None = None
    before: int = 0
    ranking: dict | None = None


class ResidualPath:
    def __init__(self, name, terms, signs, anchor_shift):
        self.name = name
        self.terms = terms
        self.ids = entries(terms)
        self.shifts = signed_rows(signs, terms)
        self.anchor = anchor_shift
        self.current = 0
        self.pending = None
        self.steps = []
        self.reviews = []
        self.changes = []

    def issue(self, month, window, current_t):
        current = self.current
        step = Step(current_t, current, before=current)
        if self.pending is None:
            scores = np.zeros(len(self.ids))
            for m in window:
                scores += cell_losses(m, self.shifts, self.anchor)
            rounded = np.round(scores, 10)
            idx = int(np.argmin(rounded))
            improve = bool(rounded[idx] < rounded[current])
            step.ranking = dict(
                window=[m.t for m in window],
                valid=sum(int(m.counts.sum()) for m in window),
                loss=scores,
                best=idx,
                strict=improve,
                shared_min=int(np.sum(rounded == rounded[idx])),
            )
            if improve:
                if self.name == "immediate":
                    self.current = idx
                    step.served = idx
                    self.changes.append(
                        dict(origin=current_t, at=current_t, old=current, new=idx)
                    )
                else:
                    step.nominee = idx
                    self.pending = (
                        current_t,
                        current,
                        idx,
                        prob(month.base, self.anchor + self.shifts[:, current]),
                        prob(month.base, self.anchor + self.shifts[:, idx]),
                    )
        step.open_origin = self.pending[0] if self.pending is not None else None
        self.steps.append(step)
        return prob(month.base, self.anchor + self.shifts[:, self.current])

    def release(self, month, effective, terminal):
        if self.pending is None or self.pending[0] != month.t:
            return
        origin, old, new, inc, nom = self.pending
        self.pending = None
        v = int(month.counts.sum())
        li = r15.table_loss(inc, month.counts)
        ln = r15.table_loss(nom, month.counts)
        gain = li - ln
        qualified = bool(v and gain >= math.log(10.0))
        installed = qualified and not terminal
        self.reviews.append(
            dict(
                origin=origin,
                inc=old,
                nom=new,
                valid=v,
                inc_loss=li,
                new_loss=ln,
                gain=gain,
                qualified=qualified,
                installed=installed,
                terminal=terminal,
                effective=effective if installed else None,
            )
        )
        if installed:
            assert self.current == old
            self.current = new
            self.changes.append(dict(origin=origin, at=effective, old=old, new=new))


def replay(months, lag, cut=WARM, axes=AXES, pairs=PAIRS, triples=TRIPLES):
    z = months[0].signs
    physical = entries(pairs)
    pair_shifts = signed_rows(z, pairs)
    arrived = months[: cut - lag + 1]
    raw = warm_table(arrived, pair_shifts, np.zeros(len(z), np.int8))
    a, p = warm_select(raw), warm_select(raw, False)
    lib = libraries(physical[a], physical[p], axes, pairs, triples)
    anchor = pair_shifts[:, a]
    paths = {
        m: ResidualPath(m, lib["flat" if m == "immediate" else m], z, anchor)
        for m in (*GATES, "immediate")
    }
    fixed = {}
    scores = {}
    for arm, parent in (
        ("fixed_pair", "pair"),
        ("fixed_child", "parent"),
        ("fixed_flat", "flat"),
    ):
        bank = paths[parent]
        scores[arm] = warm_table(arrived, bank.shifts, anchor)
        fixed[arm] = warm_select(scores[arm])
    forecasts = []
    windows = []
    for t, m in enumerate(months):
        due = t - lag
        win = months[max(0, due - 3) : due + 1] if due >= 0 else []
        windows.append([x.t for x in win])
        value = dict(base=m.base, cell144=m.pooled, quarter=m.quarter)
        if t < cut:
            value.update({arm: m.base for arm in LABELS if arm not in value})
        else:
            for arm, bank in paths.items():
                if due >= cut:
                    bank.release(months[due], t, False)
                value[arm] = bank.issue(m, win, t)
            for arm, parent in (
                ("fixed_pair", "pair"),
                ("fixed_child", "parent"),
                ("fixed_flat", "flat"),
            ):
                value[arm] = prob(m.base, anchor + paths[parent].shifts[:, fixed[arm]])
            value["anchor"] = prob(m.base, anchor)
        forecasts.append(value)
    for b in months[-lag:]:
        for bank in paths.values():
            bank.release(b, None, True)
    return SimpleNamespace(
        months=months,
        a=a,
        p=p,
        raw=raw,
        lib=lib,
        paths=paths,
        fixed=fixed,
        scores=scores,
        windows=windows,
        forecasts=forecasts,
        arrived=list(range(len(arrived))),
        pending=list(range(len(arrived), cut)),
        anchor=anchor,
    )


def schedule(probability, dates, direction, k):
    # Sort all direction-hours once. Accept the first direction not already selected for
    # the timestamp until the budget is exhausted, equivalent to maximizing summed p.
    def order(j):
        timestamp = dates[j].isoformat()
        salt = f"BGT-R15-allocation-v1|{timestamp}|{direction[j]}".encode()
        return (-probability[j], hashlib.sha256(salt).digest(), timestamp, direction[j])

    have = set()
    used = []
    if k:
        for j in sorted(range(len(probability)), key=order):
            ts = dates[j]
            if ts not in have:
                have.add(ts)
                used.append(j)
                if len(used) == k:
                    break
    assert len(used) == k
    return tuple(used)


def budget_bounds(ys, chosen, baseline):
    pos = set(chosen) - set(baseline)
    neg = set(baseline) - set(chosen)
    delta = sum(int(ys[i] == 1) for i in pos) - sum(int(ys[i] == 1) for i in neg)
    return (
        delta,
        delta - sum(int(ys[i] < 0) for i in neg),
        delta + sum(int(ys[i] < 0) for i in pos),
    )


def fixtures():
    one = [(0, 1), (0, 2), (1, 2)]
    triples = [(0, 1, 2)]
    signs = 2 * np.array(list(itertools.product([0, 1], repeat=3)), np.int8) - 1
    q = np.full(len(signs), 0.45)
    count = np.full(len(q), 130)
    months = []
    for t in range(24):
        sig = signs[:, 0] * signs[:, 1] + (
            0 if t < 8 else -signs[:, 0] * signs[:, 1] * signs[:, 2]
        )
        p = q / (q + (1 - q) * np.exp(-sig))
        positive = np.rint(count * p).astype(int)
        y = np.column_stack((count - positive, positive))
        if t in (6, 11):
            y *= 0
        months.append(r15.Month(t, t, q, q, q, signs, y))
    for lag in CLOCKS.values():
        run = replay(months, lag, 8, ((0, 1, 2),), one, triples)
        assert (
            run.a == run.p == 4
            and run.fixed["fixed_child"] == 0
            and run.lib["flat"] == run.lib["parent"]
        )
        for issue in run.forecasts:
            assert np.array_equal(issue["parent"], issue["ranked"]) and np.array_equal(
                issue["parent"], issue["flat"]
            )
        assert any(x["installed"] for x in run.paths["parent"].reviews)
        assert all(
            not r["installed"] or r["origin"] + lag == r["effective"]
            for r in run.paths["parent"].reviews
        )
    empty = libraries(EMPTY, ((0, 1), 2), ((0, 1, 2),), one, triples)
    assert (
        not empty["parent"]
        and not empty["shifted"]
        and empty["ranked"] == tuple(triples)
    )
    q = np.array([0.5, 0.5, 0.6, 0.5, 0.8, 0.8])
    ts = [datetime(2017, 1, 1, h, tzinfo=timezone.utc) for h in (0, 0, 1, 1, 2, 2)]
    dr = ["north", "south"] * 3
    chosen = schedule(q, ts, dr, 2)
    best = max(
        sum(q[list(c)])
        for c in itertools.combinations(range(6), 2)
        if ts[c[0]] != ts[c[1]]
    )
    assert sum(q[list(chosen)]) == best
    a = (0, 2, 4)
    b = (0, 3, 5)
    ys = np.array([-1, 0, 1, -1, -1, 1])
    obs, low, hi = budget_bounds(ys, a, b)
    scores = []
    for completion in itertools.product([0, 1], repeat=3):
        y = ys.copy()
        y[y < 0] = completion
        scores.append(sum(y[list(a)]) - sum(y[list(b)]))
    assert (low, hi) == (min(scores), max(scores)) and obs == 0
    return True


GLOBAL = {term: i for i, term in enumerate(entries(PAIRS + TRIPLES))}
FIELDS = (
    "date",
    "bgt_north_of_ne_70th_total",
    "ped_north",
    "ped_south",
    "bike_north",
    "bike_south",
)


def source():
    warm, old = r15.raw_source()
    assert (
        old["raw_sha256"]
        == "bf75022459b6a4fd8475c5f0c5c6264ffee138579d0affbe165deec390e234b1"
    )
    src = HERE / "source"
    receipt = json.loads((src / "source_receipt.json").read_bytes())
    assert receipt["source_lock_sha256"] == digest(
        src / "source_lock.json"
    ) and receipt["evaluation_protocol_lock_sha256"] == digest(
        HERE / "protocol_lock.json"
    )
    groups = defaultdict(set)
    repeated = Counter()
    off = set()
    times = set()
    rows = 0
    available = receipt["status"] != "unavailable"
    if available:
        f = src / receipt["preserved_file"]
        packed = f.read_bytes()
        assert (
            len(packed) == receipt["gzip_bytes"] and digest(f) == receipt["gzip_sha256"]
        )
        raw = gzip.decompress(packed)
        assert (
            hashlib.sha256(raw).hexdigest() == receipt["raw_response_sha256"]
            and len(raw) == receipt["raw_response_bytes"]
        )
        query = urlparse(receipt["query_url"])
        params = parse_qs(query.query)
        assert (
            query.hostname in ("data.seattle.gov", "cos-data.seattle.gov")
            and query.path == "/resource/2z5v-ecg8.csv"
        )
        assert params == {
            "$select": [",".join(FIELDS)],
            "$order": ["date"],
            "$limit": ["100000"],
            "$where": [
                "date >= '2025-01-01T00:00:00' AND date < '2026-01-01T00:00:00'"
            ],
        }
        reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
        assert tuple(next(reader)) == FIELDS
        for row in reader:
            rows += 1
            assert len(row) == 6
            stamp = datetime.fromisoformat(row[0])
            assert stamp.year == 2025 and stamp.tzinfo is None
            times.add(row[0])
            wall = stamp.replace(minute=0, second=0, microsecond=0)
            if stamp != wall or any(x != "0" for x in row[0].partition(".")[2]):
                off.add(wall)
            else:
                groups[wall].add(tuple(row[1:]))
                repeated[wall] += 1
        assert 0 <= rows < 100000
    start = datetime(2025, 1, 1, tzinfo=r12.SEATTLE).astimezone(timezone.utc)
    end = datetime(2026, 1, 1, tzinfo=r12.SEATTLE).astimezone(timezone.utc)
    physical = defaultdict(list)
    for i in range((end - start) // r12.HOUR):
        dt = (start + i * r12.HOUR).astimezone(r12.SEATTLE)
        physical[dt.replace(tzinfo=None)].append(dt)
    months = defaultdict(list)
    counts = Counter()
    covered = defaultdict(lambda: defaultdict(Counter))
    run_groups = defaultdict(list)
    for wall, instants in sorted(physical.items()):
        if len(instants) != 1:
            continue
        dt = instants[0]
        mid = r12.month_id(dt.year, dt.month)
        outcomes = (
            r15.settle(groups.get(wall, set()), wall in off)
            if available
            else [(-1, "source_unavailable", None)] * 2
        )
        for k, (y, why, num) in enumerate(outcomes):
            name = ("north", "south")[k]
            cell = (3 * dt.hour + max(0, dt.weekday() - 4)) * 2 + k
            months[mid].append((dt, name, cell, y, why))
            met = covered[mid][name]
            met.update(
                intended=1,
                settled=int(y >= 0),
                missing=int(y < 0),
                positive=int(y == 1),
                explicit_zero=int(num == 0),
            )
            if y < 0:
                met[why] += 1
            status = "missing" if y < 0 else "observed_zero" if num == 0 else None
            if status:
                g = run_groups[name, status]
                if g and dt.timestamp() - g[-1][1].timestamp() == 3600:
                    g[-1][1] = dt
                    g[-1][2] += 1
                else:
                    g.append([dt, dt, 1])
        counts[tuple(y[0] >= 0 for y in outcomes)] += 1
    blocks = list(warm)
    cov = json.loads((src / "coverage.json").read_bytes())
    for mid, records in sorted(months.items()):
        date, direction, cell, y, why = zip(*records, strict=True)
        cell = np.array(cell)
        y = np.array(y)
        c = np.column_stack([np.bincount(cell[y == v], minlength=144) for v in (0, 1)])
        blocks.append(r15.Block(mid, date, direction, cell, y, why, c))
        for dr, ref in covered[mid].items():
            obs = cov["months"][r12.name(mid)][dr]
            assert all(ref[k] == v for k, v in obs.items()) and set(ref) <= set(obs)
    n = len(blocks)
    assert (
        n == 108
        and sum(len(b.dates) for b in blocks[:WARM]) == 140224
        and sum(len(b.dates) for b in blocks[WARM:]) == 17516
    )
    cases = {k: hashlib.sha256() for k in ("warm", "deployment", "all")}
    reasons = {k: hashlib.sha256() for k in cases}
    bit = ((r15.sign_cells() + 1) // 2).tolist()
    for t, b in enumerate(blocks):
        phase = "warm" if t < WARM else "deployment"
        for dt, d, c, y, w in zip(
            b.dates, b.direction, b.cells, b.outcome, b.reasons, strict=True
        ):
            label = None if y < 0 else int(y)
            for group, value in (
                (cases, [dt.isoformat(), d, bit[c], label]),
                (reasons, [dt.isoformat(), d, label, w]),
            ):
                framed = (json.dumps(value, separators=(",", ":")) + "\n").encode()
                group[phase].update(framed)
                group["all"].update(framed)
    for k, vals in (("sample", cases), ("reasons", reasons)):
        assert vals["all"].hexdigest() == cov[k + "_sha256"] and all(
            vals[j].hexdigest() == v for j, v in cov["phase_" + k + "_sha256"].items()
        )
    assert cases["warm"].hexdigest() == old["sample_sha256"]["all"]
    emitted = [
        dict(
            phase="deployment",
            direction=d,
            status=s,
            start=start.isoformat(),
            end=end.isoformat(),
            hours=str(n),
        )
        for (d, s), rr in run_groups.items()
        for start, end, n in rr
    ]
    with gzip.open(src / "direction_runs.csv.gz", "rt", newline="") as f:

        def key(r):
            return r["direction"], r["status"], r["start"]

        assert sorted(emitted, key=key) == sorted(
            (r for r in csv.DictReader(f) if r["phase"] == "deployment"), key=key
        )
    return blocks, dict(
        raw_warm_sha256=old["raw_sha256"],
        raw_target_sha256=receipt.get("raw_response_sha256"),
        raw_records=rows,
        unavailable=not available,
        sample_sha256={k: v.hexdigest() for k, v in cases.items()},
        reason_sha256={k: v.hexdigest() for k, v in reasons.items()},
        target_status_runs=len(emitted),
        paired_hours=dict(
            both_valid=counts[True, True],
            both_missing=counts[False, False],
            north_only=counts[True, False],
            south_only=counts[False, True],
        ),
        valid_target=sum(int(m.counts.sum()) for m in blocks[WARM:]),
    )


def check_source_masks(directory, blocks):
    with gzip.open(directory / "bounds_inputs.csv.gz", "rt", newline="") as f:
        rows = csv.DictReader(f)
        n = 0
        for b in blocks[WARM:]:
            for dt, d, y, w in zip(
                b.dates, b.direction, b.outcome, b.reasons, strict=True
            ):
                subset(
                    next(rows),
                    dict(
                        timestamp=dt.isoformat(),
                        direction=d,
                        y="" if y < 0 else str(y),
                        reason=w,
                    ),
                )
                n += 1
        assert next(rows, None) is None
    return n


def compare_panels(directory, blocks, runs):
    data = {c: [] for c in CLOCKS}
    stats = Counter()
    err = Counter()
    hashes = {}
    with gzip.open(directory / "panels.csv.gz", "rt", newline="") as f:
        reader = csv.DictReader(f)
        for (clock, t), records in itertools.groupby(
            reader, lambda r: (r["clock"], int(r["block"]))
        ):
            b = blocks[t]
            r = runs[clock]
            rows = list(records)
            assert len(data[clock]) == t and len(rows) == len(b.dates)
            h = hashlib.sha256()
            for row, dt, dr, cell, y in zip(
                rows, b.dates, b.direction, b.cells, b.outcome, strict=True
            ):
                subset(
                    row,
                    dict(
                        month=r12.name(b.mid),
                        phase="warm" if t < WARM else "scored",
                        issue_time=b.dates[0].isoformat(),
                        timestamp=dt.isoformat(),
                        direction=dr,
                        cell=str(cell),
                        y="" if y < 0 else str(y),
                    ),
                )
            ps = {}
            for field in rows[0]:
                shadow = field.startswith("shadow_")
                if not (shadow or field.startswith("p_")):
                    continue
                a = field.split("_", 1)[1]
                if shadow:
                    bank = r.paths[a]
                    who = bank.steps[t - WARM].nominee if t >= WARM else None
                    if who is None:
                        assert all(x[field] == "" for x in rows)
                        continue
                    expected = prob(
                        r.months[t].base, bank.anchor + bank.shifts[:, who]
                    )[b.cells]
                else:
                    expected = r.forecasts[t][a][b.cells]
                original = np.array([float(x[field]) for x in rows])
                discrepancy = float(np.max(abs(original - expected)))
                assert discrepancy < 3e-15, (clock, t, a, discrepancy)
                err[field] = max(err[field], discrepancy)
                h.update(original.astype(">f8").tobytes())
                stats["shadow" if shadow else "issued"] += len(rows)
                if not shadow:
                    ps[a] = original
            assert set(ps) == set(LABELS)
            if r.a != 0:
                assert np.array_equal(ps["ranked"], ps["parent"])
            hashes[clock, t] = h.hexdigest()
            data[clock].append(ps)
    assert all(len(v) == len(blocks) for v in data.values())
    return data, dict(counts=dict(stats), max_abs=err), hashes


def group_outcomes(out, y, p, slots, uniform):
    rates = r13.period_metrics(y, p)
    n = len(y)
    valid = y >= 0
    v = int(valid.sum())
    subset(
        out,
        {
            k: rates[k]
            for k in ("settled", "positives", "negatives", "missing", "intended")
        },
    )
    subset(out, dict(realized_score_available=v > 0))
    assert set(out["arms"]) == set(LABELS)
    for a, ref in rates["arms"].items():
        given = out["arms"][a]
        loss = ref["loss_nats"]
        r13.compare_numbers(
            given,
            dict(
                loss_nats=loss if v else None,
                sum_available_loss_nats=loss,
                nats_per_1000=ref["nats_per_1000"],
            ),
        )
        for cut, d in ref["actions"].items():
            q = dict(
                issued_alerts=d["issued_alerts"],
                settled_alerts=d["alerts"],
                missing_alerts=d["missing_alerts"],
                false_alarms=d["false_alarms"],
                misses=d["misses"],
                true_positives=d["true_positives"],
                true_negatives=d["true_negatives"],
                weighted_cost=d["weighted_cost"] if v else None,
            )
            r13.compare_numbers(given["actions"][cut], q)
        chosen = slots[a]
        m = int(chosen.sum())
        hits = int(((y == 1) & chosen).sum())
        unknown = int((~valid & chosen).sum())
        r13.compare_numbers(
            given["schedule"],
            dict(
                shifts=m,
                known_shifts=m - unknown,
                unknown=unknown,
                known_hits=hits,
                lower_hits=hits,
                upper_hits=hits + unknown,
                forecast_expected_hits=math.fsum(p[a][chosen]),
            ),
        )
    comps = out["comparisons"]
    assert len({frozenset(k.split("_minus_")) for k in comps}) == len(comps) == 78
    for name, obs in comps.items():
        a, b = name.split("_minus_")
        z = rates["comparisons"][name]
        first, second = slots[a], slots[b]
        x, y2 = p[a], p[b]
        dz0 = np.log1p(-y2[~valid]) - np.log1p(-x[~valid])
        dz1 = np.log(y2[~valid]) - np.log(x[~valid])
        delta = z["paired_nats"]
        lo = delta + math.fsum(np.minimum(dz0, dz1))
        hi = delta + math.fsum(np.maximum(dz0, dz1))
        r13.compare_numbers(
            obs,
            dict(
                paired_nats=delta if v else None,
                sum_available_delta_nats=delta,
                nats_per_1000=z["nats_per_1000"],
                changed_probabilities=z["changed_probabilities"],
                changed_issued_probabilities=z["changed_issued_probabilities"],
                materially_changed_valid=int((valid & (abs(x - y2) > 1e-12)).sum()),
                full_panel_lower_nats=lo,
                full_panel_upper_nats=hi,
            ),
        )
        for cut, d in z["actions"].items():
            want = {
                q: d[q]
                for q in (
                    "on_y0",
                    "on_y1",
                    "off_y0",
                    "off_y1",
                    "on_missing",
                    "off_missing",
                    "action_flips",
                    "issued_action_flips",
                    "delta_false_alarms",
                    "delta_misses",
                )
            }
            r13.compare_numbers(
                obs["actions"][cut],
                dict(
                    **want,
                    weighted_cost_difference=d["weighted_cost_difference"]
                    if v
                    else None,
                ),
            )
        hit, lower, upper = budget_bounds(
            y, np.flatnonzero(first), np.flatnonzero(second)
        )
        left = first & ~second
        right = second & ~first
        subset(
            obs["schedule"],
            dict(
                shared=int((first & second).sum()),
                shared_unknown=int((first & second & ~valid).sum()),
                only_first=int(left.sum()),
                only_second=int(right.sum()),
                first_only_unknown=int((left & ~valid).sum()),
                second_only_unknown=int((right & ~valid).sum()),
                known_difference=hit,
                lower=lower,
                upper=upper,
                known_selected_union=int(((first | second) & valid).sum()),
            ),
        )
    random_attain = math.fsum(uniform[y == 1])
    random_unknown = math.fsum(uniform[~valid])
    r13.compare_numbers(
        out["random_schedule"],
        dict(
            expected_shifts=math.fsum(uniform),
            expected_known_hits=random_attain,
            expected_unknown_shifts=random_unknown,
            lower_expected_hits=random_attain,
            upper_expected_hits=random_attain + random_unknown,
        ),
    )
    primary = comps["parent_minus_flat"]
    r13.compare_numbers(
        out["primary_bounds"],
        dict(
            accepted_only_nats=primary["paired_nats"],
            sum_available_delta_nats=primary["sum_available_delta_nats"],
            lower_nats=primary["full_panel_lower_nats"],
            upper_nats=primary["full_panel_upper_nats"],
        ),
    )
    return dict(
        primary=out["primary_bounds"],
        budget=primary["schedule"],
        known=v,
        intended=n,
        all_unknown=v == 0,
    )


def check_outcome_groups(directory, blocks, paths):
    report = json.loads((directory / "results.json").read_bytes())
    all_schedules = {}
    verified = {}
    assert report["source_panel_sha256"] == digest(
        directory / "panels.csv.gz"
    ) and report["protocol_sha256"] == digest(HERE / "OUTCOMES_PROTOCOL.md")
    for c in CLOCKS:
        got = report["clocks"][c]
        p_all = {a: [] for a in LABELS}
        chosen = {a: [] for a in LABELS}
        uniform = []
        month_ix = []
        ys = []
        count = 0
        orders = {}
        for t, b in enumerate(blocks[WARM:], WARM):
            n = len(b.dates)
            k = n // 2 // 10
            uniform += [k / n] * n
            month_ix += [r12.name(b.mid)] * n
            ys.extend(b.outcome)
            orders[t] = {}
            for a in LABELS:
                p = paths[c][t][a]
                p_all[a].extend(p)
                order = schedule(p, b.dates, b.direction, k)
                mask = np.zeros(n, bool)
                mask[list(order)] = 1
                chosen[a].extend(mask)
                orders[t][a] = order
        all_schedules[c] = orders
        p_all = {a: np.asarray(v) for a, v in p_all.items()}
        chosen = {a: np.asarray(v) for a, v in chosen.items()}
        un = np.asarray(uniform)
        month_ix = np.asarray(month_ix)
        y = np.asarray(ys)
        drs = np.arange(len(y)) % 2

        def group(ref, mask):
            nonlocal count
            count += 1
            return group_outcomes(
                ref,
                y[mask],
                {a: p[mask] for a, p in p_all.items()},
                {a: s[mask] for a, s in chosen.items()},
                un[mask],
            )

        whole = np.ones(len(y), bool)
        ref = group(got["all"], whole)
        group(got["years"]["2025"], whole)
        for j, d in enumerate(("north", "south")):
            group(got["directions"][d], drs == j)
            group(got["years_by_direction"]["2025"][d], drs == j)
        mont = []
        for m in np.unique(month_ix):
            mask = month_ix == m
            mont.append(group(got["months"][m], mask))
            for j, d in enumerate(("north", "south")):
                group(got["months_by_direction"][m][d], mask & (drs == j))
        for k in ("lower_nats", "upper_nats", "sum_available_delta_nats"):
            close(ref["primary"][k], math.fsum(m["primary"][k] for m in mont), 2e-8)
        verified[c] = dict(
            overall=ref,
            periods=count,
            zero_settled_months=[
                m for m in got["months"] if not got["months"][m]["settled"]
            ],
            pairs=78,
        )
    return report, all_schedules, verified


def mapped(bank, local):
    return None if local is None else GLOBAL[bank.ids[local]]


def check_cut(directory, runs, blocks):
    cuts = json.loads((directory / "commission.json").read_bytes())
    stats = {}
    for c, r in runs.items():
        peak = 0.0
        n = 0
        for a, obs in cuts[c].items():
            if a == "base":
                assert obs is None
                continue
            terms = library_for(r, a)
            legal = [GLOBAL[x] for x in entries(terms)]
            chosen = None if a not in r.fixed else legal[r.fixed[a]]
            generator = generator_for(r, a)
            subset(
                obs,
                dict(
                    anchor_id=r.a,
                    ranked_parent_id=r.p,
                    eligible_residual_ids=legal,
                    generator_pair=list(generator) if generator else None,
                    selected_residual_id=chosen,
                    arrived_warm_block_ids=r.arrived,
                    pending_warm_block_ids=r.pending,
                    arrived_warm_valid_rows=sum(
                        int(blocks[k].counts.sum()) for k in r.arrived
                    ),
                ),
            )
            for field, desired in (
                ("original_scores_at_cut", r.raw),
                ("residual_scores_at_cut", r.scores.get(a)),
            ):
                if desired is None:
                    assert obs[field] is None
                    continue
                given = np.asarray(obs[field])
                assert given.shape == desired.shape
                err = float(np.max(np.abs(desired - given)))
                assert err < 1e-8, (a, c, field, err)
                peak = max(peak, err)
                n += len(given)
        stats[c] = dict(
            anchor=r.a,
            best_nonempty_pair=r.p,
            selected={
                a: GLOBAL[entries(library_for(r, a))[i]] for a, i in r.fixed.items()
            },
            warm_arrivals=len(r.arrived),
            warm_pending=r.pending,
            values_checked=n,
            max_error_nats=peak,
        )
    return stats


def library_for(run, a):
    name = {
        "fixed_pair": "pair",
        "fixed_child": "parent",
        "fixed_flat": "flat",
        "immediate": "flat",
    }.get(a, a)
    return run.lib.get(name, ())


def generator_for(run, a):
    A = entries(PAIRS)[run.a]
    P = entries(PAIRS)[run.p]
    if a == "ranked":
        return P[0]
    if a in ("parent", "fixed_child"):
        return A[0] if A else None
    if a == "shifted" and A:
        rotation = {x: g[(j + 1) % len(g)] for g in AXES for j, x in enumerate(g)}
        return tuple(sorted(rotation[x] for x in A[0]))
    return None


def original_rank(rec, bank, step):
    ref = step.ranking
    if ref is None:
        assert rec is None
        return
    m = ref["loss"]
    j = ref["best"]
    i = step.before
    subset(
        rec,
        dict(
            history_block_ids=ref["window"],
            history_valid_rows=ref["valid"],
            incumbent_id=mapped(bank, i),
            winner_id=mapped(bank, j),
            neighborhood_size=len(m),
            strict=ref["strict"],
            block_id=step.t,
        ),
    )
    for key, num in (
        ("incumbent_loss", m[i]),
        ("winner_loss", m[j]),
        ("incumbent_rounded_loss", np.round(m[i], 10)),
        ("winner_rounded_loss", np.round(m[j], 10)),
    ):
        close(rec[key], num, 2e-8)


def check_review(obs, e, bank, anchor):
    inc = mapped(bank, e["inc"])
    nom = mapped(bank, e["nom"])
    subset(
        obs,
        dict(
            block_id=e["origin"],
            anchor_id=anchor,
            incumbent_id=inc,
            nominee_id=nom,
            valid_count=e["valid"],
            terminal=e["terminal"],
            qualified=e["qualified"],
            installed=e["installed"],
            effective_issue_id=e["effective"],
        ),
    )
    for field, expect in (
        ("gain", e["gain"]),
        ("incumbent_loss", e["inc_loss"]),
        ("challenger_loss", e["new_loss"]),
        ("threshold", math.log(10)),
    ):
        close(obs[field], expect, 1e-8)


def assert_neighborhood(directory, runs):
    f = directory / "neighbor_losses.csv.gz"
    n = 0
    groups = set()
    peak = 0.0
    with gzip.open(f, "rt", newline="") as inf:
        for (c, t, a), rows in itertools.groupby(
            csv.DictReader(inf), lambda r: (r["clock"], int(r["block"]), r["policy"])
        ):
            bank = runs[c].paths[a]
            r = bank.steps[t - WARM].ranking
            assert r is not None and (c, t, a) not in groups
            groups.add((c, t, a))
            values = {}
            for row in rows:
                idx = int(row["residual_id"])
                assert idx not in values
                values[idx] = float(row["loss_nats"])
            ids = [mapped(bank, i) for i in range(len(bank.ids))]
            assert set(values) == set(ids)
            losses = np.array([values[k] for k in ids])
            diff = float(np.max(abs(losses - r["loss"])))
            assert diff < 2e-8
            peak = max(peak, diff)
            n += len(losses)
            assert int(np.argmin(np.round(losses, 10))) == r["best"]
    assert groups == {
        (c, s.t, a)
        for c, run in runs.items()
        for a, b in run.paths.items()
        for s in b.steps
        if s.ranking is not None
    }
    return dict(searches=len(groups), candidate_scores=n, max_loss_error_nats=peak)


def read(path):
    return json.loads(path.read_bytes())


def alias_checks(directory, blocks, runs):
    groups = json.loads(
        gzip.decompress((directory / "alias_groups.json.gz").read_bytes())
    )
    cache = {}
    seen = set()
    refs = set()
    empty = 0
    with (directory / "alias_counts.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            c, t, a, kind = row["clock"], int(row["block"]), row["arm"], row["support"]
            assert (c, t, a, kind) not in seen
            seen.add((c, t, a, kind))
            b = blocks[t]
            k = library_for(runs[c], a)
            ids = tuple(GLOBAL[x] for x in entries(k))
            shifts = signed_rows(r15.sign_cells(), k)
            cells = (
                b.cells
                if kind == "issued"
                else b.cells[b.outcome >= 0]
                if kind == "valid"
                else np.arange(144)
            )
            support = tuple(np.unique(cells).tolist())
            key = (ids, support)
            if key not in cache:
                vals = defaultdict(list)
                for i, kid in enumerate(ids):
                    vals[shifts[list(support), i].tobytes()].append(kid)
                cache[key] = list(vals.values())
            classes = cache[key]
            gid = row["group_key"]
            refs.add(gid)
            subset(
                groups[gid],
                dict(classes=classes, residual_ids=list(ids), support=list(support)),
            )
            subset(
                row,
                dict(
                    month=r12.name(b.mid),
                    intended_cases=str(len(cells)),
                    support_cells=str(len(support)),
                    eligible_entries=str(len(ids)),
                    distinct_functions=str(len(classes)),
                    duplicate_entries=str(len(ids) - len(classes)),
                ),
            )
            empty += int(not support)
    assert refs == set(groups) and seen == set(
        itertools.product(
            CLOCKS, range(WARM, len(blocks)), LABELS, ("full", "issued", "valid")
        )
    )
    return dict(
        rows=len(seen),
        distinct_cached_partitions=len(cache),
        empty_support_rows=empty,
        generated_groups=len(groups),
    )


def check_issues(directory, blocks, runs, calhistory, hashes, receipt):
    fps = {}
    order = {c: [] for c in CLOCKS}
    docs = {c: hashlib.sha256() for c in CLOCKS}
    cuts = read(directory / "commission.json")
    n = len(blocks)
    reviews = Counter()
    installed = Counter()
    qualified_terminal = Counter()

    def frame(x):
        return json.dumps(x, sort_keys=True, separators=(",", ":")).encode()

    with gzip.open(directory / "issues.jsonl.gz", "rt") as f:
        for line in f:
            row = json.loads(line)
            c = row["clock"]
            run = runs[c]
            gap = CLOCKS[c]
            t = row["block"]
            ordinary = row["kind"] == "issue"
            order[c].append((row["kind"], t))
            b = blocks[t]
            due = t - gap if ordinary and t >= gap else None if ordinary else t
            assert row["due"] == due and row["month"] == r12.name(b.mid)
            if ordinary:
                if t == WARM:
                    docs[c].update(frame(cuts[c]))
                subset(
                    row,
                    dict(
                        phase="warm" if t < WARM else "scored",
                        pending_origins=list(
                            range(0 if due is None else due + 1, t + 1)
                        ),
                        issue_time=b.dates[0].isoformat(),
                        panel_sha256=hashes[c, t],
                    ),
                )
                subset(row["history"], calhistory[c][t])
                for a, obs in row["arms"].items():
                    warm = t < WARM
                    anch = None if warm or a == "base" else run.a
                    p = None if warm or a == "base" else run.p
                    inc = 0
                    nominee = None
                    pending = None
                    immediate = None
                    if not warm and a in run.paths:
                        bank = run.paths[a]
                        s = bank.steps[t - WARM]
                        inc = mapped(bank, s.served)
                        nominee = mapped(bank, s.nominee)
                        pending = s.open_origin
                        original_rank(obs["ranking"], bank, s)
                        if a == "immediate" and s.served != s.before:
                            old = mapped(bank, s.before)
                            immediate = dict(
                                block_id=t,
                                old_id=old,
                                new_id=inc,
                                action="fill"
                                if not old
                                else "delete"
                                if not inc
                                else "swap",
                                effective_issue_id=t,
                            )
                    else:
                        assert obs["ranking"] is None
                        if not warm and a in run.fixed:
                            inc = GLOBAL[entries(library_for(run, a))[run.fixed[a]]]
                    subset(
                        obs,
                        dict(
                            anchor_id=anch,
                            ranked_parent_id=p,
                            incumbent_id=inc,
                            nominee_id=nominee,
                            pending_review_block=pending,
                            served_state=[i for i in (anch, inc) if i],
                            nominee_state=[i for i in (anch, nominee) if i]
                            if nominee is not None
                            else None,
                            immediate_edit=immediate,
                        ),
                    )
            else:
                assert row["kind"] == "terminal" and not row["arms"]
            docs[c].update(frame(row))
            for a, obs in row["release"].items():
                if due is None:
                    assert obs is None
                    continue
                old = blocks[due]
                subset(
                    obs,
                    dict(
                        block_id=due,
                        row_count=len(old.dates),
                        valid_count=int(old.counts.sum()),
                        terminal=not ordinary,
                    ),
                )
                bank = run.paths.get(a)
                e = (
                    next((v for v in bank.reviews if v["origin"] == due), None)
                    if bank
                    else None
                )
                if e is None:
                    assert obs["review"] is None
                else:
                    check_review(obs["review"], e, bank, run.a)
                    action = (
                        (
                            "fill"
                            if not e["inc"]
                            else "delete"
                            if not e["nom"]
                            else "swap"
                        )
                        if e["installed"]
                        else None
                    )
                    assert obs["review"]["action"] == action
                    reviews[c, a] += 1
                    installed[c, a] += int(e["installed"])
                    qualified_terminal[c, a] += int(e["qualified"] and e["terminal"])
    for c, gap in CLOCKS.items():
        assert order[c] == [
            *[("issue", k) for k in range(n)],
            *[("terminal", k) for k in range(n - gap, n)],
        ]
        fps[c] = docs[c].hexdigest()
        assert fps[c] == receipt["forecast_fingerprints"][c]
    return dict(
        fingerprints=fps,
        reviews={c: {a: reviews[c, a] for a in GATES} for c in CLOCKS},
        installations={c: {a: installed[c, a] for a in GATES} for c in CLOCKS},
        qualified_terminal_without_service={
            c: {a: qualified_terminal[c, a] for a in GATES} for c in CLOCKS
        },
    )


def decisions(directory, doc, paths, blocks, orders):
    count = 0
    witness = 0
    with gzip.open(directory / "schedule.csv.gz", "rt", newline="") as f:
        reader = csv.DictReader(f)
        for (c, m, a), records in itertools.groupby(
            reader, lambda r: (r["clock"], r["month"], r["arm"])
        ):
            t = WARM + int(m.split("-")[1]) - 1
            b = blocks[t]
            for rank, (r, j) in enumerate(
                zip(records, orders[c][t][a], strict=True), 1
            ):
                stamp = b.dates[j].isoformat()
                dr = b.direction[j]
                y = b.outcome[j]
                count += 1
                tie = hashlib.sha256(
                    f"BGT-R15-allocation-v1|{stamp}|{dr}".encode()
                ).hexdigest()
                subset(
                    r,
                    dict(
                        issue_time=b.dates[0].isoformat(),
                        rank=str(rank),
                        timestamp=stamp,
                        direction=dr,
                        y="" if y < 0 else str(y),
                        tie_sha256=tie,
                    ),
                )
                assert float(r["p"]) == paths[c][t][a][j]
    total_slots = sum(len(b.dates) // 20 for b in blocks[WARM:])
    assert count == 2 * len(LABELS) * total_slots
    with gzip.open(directory / "bounds_witness.csv.gz", "rt", newline="") as f:
        reader = csv.DictReader(f)
        for c in CLOCKS:
            for t, b in enumerate(blocks[WARM:], WARM):
                for j in np.flatnonzero(b.outcome < 0):
                    x, z = paths[c][t]["parent"][j], paths[c][t]["flat"][j]
                    d0 = math.log1p(-z) - math.log1p(-x)
                    d1 = math.log(z) - math.log(x)
                    r = next(reader)
                    subset(
                        r,
                        dict(
                            clock=c,
                            month=r12.name(b.mid),
                            timestamp=b.dates[j].isoformat(),
                            direction=b.direction[j],
                            min_label=str(int(d1 < d0)),
                            max_label=str(int(d1 > d0)),
                        ),
                    )
                    for k, v in (
                        ("p_parent", x),
                        ("p_flat", z),
                        ("delta_if_y0", d0),
                        ("delta_if_y1", d1),
                        ("min_delta", min(d0, d1)),
                        ("max_delta", max(d0, d1)),
                    ):
                        close(float(r[k]), v, 1e-14)
                    witness += 1
        assert next(reader, None) is None
    for k, n in (("schedule.csv.gz", count), ("bounds_witness.csv.gz", witness)):
        subset(doc[k], dict(rows=n, sha256=digest(directory / k)))
    cost = read(directory / "schedule_costs.json")
    assert cost["panel_sha256"] == digest(directory / "panels.csv.gz")
    rows = sum(len(b.dates) for b in blocks[WARM:])
    for c in CLOCKS:
        for a, rec in cost["clocks"][c].items():
            shared = a == "shared_keys"
            subset(
                rec,
                dict(
                    calls=SCORE,
                    digests=rows * int(shared),
                    direction_probability_rows=rows * int(not shared),
                    within_hour_comparisons=rows // 2 * int(not shared),
                    hour_candidates_sorted=rows // 2 * int(not shared),
                    shifts=total_slots * int(not shared),
                ),
            )
            assert (
                len(rec["pass_ns"]) == 3
                and rec["median_ns"] == statistics.median(rec["pass_ns"])
                and 0
                <= rec["peak_temporary_bytes_above_endpoints"]
                <= rec["peak_traced_bytes_above_entry"]
            )
    return dict(
        selected_slots=count,
        annual_per_policy=total_slots,
        missing_witness_rows=witness,
        attaining_labels=2 * witness,
        allocation_timing_passes=3,
        allocation_traced_passes=1,
    )


def custody(directory):
    reg = read(HERE / "protocol_lock.json")
    base = HERE / "source/source_lock.json"
    source_impl = HERE / "source/implementation_lock.json"
    model = ROUND / "prototype/model_lock.json"
    numerical = HERE / "implementation_lock.json"
    manifests = [base, HERE / "protocol_lock.json", source_impl, model, numerical]
    roles = reg["source_lock_path_resolution"]
    seen = set()
    sha_map = {}
    for path in manifests:
        rec = read(path)
        for k, d in rec["sha256"].items():
            effective = roles.get(k, k) if path == base else k
            if (
                k == str((ROUND / "BRIEF.md").relative_to(ROOT))
                and path != base
                and digest(ROOT / effective) != d
            ):
                effective = str(
                    (HERE / "design_at_evaluation_seal.md").relative_to(ROOT)
                )
            assert digest(ROOT / effective) == d, (path, k, effective, d)
            seen.add((k, d))
        sha_map[str(path.relative_to(ROUND))] = digest(path)
    zip_path = HERE / "execution_files.zip"
    assert digest(zip_path) == read(numerical)["package_sha256"]
    with ZipFile(zip_path) as z:
        for k, d in read(numerical)["sha256"].items():
            if not k.endswith(".gz"):
                assert hashlib.sha256(z.read(k)).hexdigest() == d, k
    rec = read(directory / "execution_receipt.json")
    assert rec["identical_passes"] == 3 and rec["implementation_lock_sha256"] == digest(
        numerical
    )
    for name, sha in rec["sha256"].items():
        assert digest(directory / name) == sha
    src = read(HERE / "source/source_receipt.json")
    repeat = read(directory / "reproduction.json")
    assert repeat["verified"] and repeat["original_execution_receipt_sha256"] == digest(
        directory / "execution_receipt.json"
    )
    second = repeat["second_execution_receipt"]
    assert (
        second["identical_passes"] == 3
        and second["forecast_fingerprints"] == rec["forecast_fingerprints"]
    )
    for name, h in repeat["byte_identical_sha256"].items():
        assert digest(directory / name) == h
        if name in rec["deterministic"]:
            assert second["sha256"][name] == rec["sha256"][name] == h
    assert set(rec["deterministic"]) <= set(repeat["byte_identical_sha256"])
    ordered = [
        read(base)["locked_utc"],
        reg["locked_utc"],
        src["request_setup_utc"],
        src["response_completed_utc"],
        src["preserved_utc"],
        read(source_impl)["locked_utc"],
        read(numerical)["locked_utc"],
        rec["started_utc"],
        rec["finished_utc"],
    ]
    instants = list(map(datetime.fromisoformat, ordered))
    assert (
        instants == sorted(instants)
        and datetime.fromisoformat(read(model)["locked_utc"]) <= instants[-3]
    )
    return rec, dict(
        locks=sha_map,
        unique_path_digests=len(seen),
        registered_practical_inputs=len(read(numerical)["sha256"]),
        reproducible_artifacts=len(repeat["byte_identical_sha256"]),
        reproduction_receipt_sha256=digest(directory / "reproduction.json"),
        execution_sha256=digest(directory / "execution_receipt.json"),
        results_sha256=digest(directory / "results.json"),
        artifacts_sha256=rec["sha256"],
    )


def calendar_resources(directory, work, blocks, paths):
    # Counters and bytes follow from physically issued rows, first releases and the exact sufficient counts.
    doc = json.loads((directory / "base_costs.json").read_bytes())
    subset(
        doc,
        dict(
            timing_passes=3,
            traced_passes=1,
            ledger_sha256=digest(directory / "panels.csv.gz"),
            base_costs_source_sha256=digest(PREVIOUS.parent / "base_costs.py"),
        ),
    )
    for rec, b in zip(work["calendar_grids"], blocks, strict=True):
        n = len(b.dates)
        mo = b.mid % 12 + 1
        wall = n // 2 + int(mo in (3, 11))
        subset(
            rec,
            dict(
                month=r12.name(b.mid),
                intended=n,
                wall_hours=wall,
                ambiguous_wall_hours=int(mo == 11),
                nonexistent_wall_hours=int(mo == 3),
                fold_candidates_constructed=2 * wall,
                intended_direction_hours=n,
                intended_physical_hours=n // 2,
                shared_hour_predicate_evaluations=26 * (n // 2),
                direction_predicate_values=n,
                calendar_predicate_values=27 * n,
                cell_assignments=n,
                calendar_array_bytes=28 * n,
            ),
        )
    for clock, gap in CLOCKS.items():
        nblocks = len(blocks)
        points = {
            "last_warm_issue": (WARM, WARM - gap),
            "cut_after_due_release_before_first_scored_head_issue": (
                WARM + 1,
                WARM + 1 - gap,
            ),
            "first_scored_issue_after_commission": (WARM + 1, WARM + 1 - gap),
            "last_scored_issue": (nblocks, nblocks - gap),
            "after_terminal": (nblocks, nblocks),
        }
        for label, (issued, released) in points.items():
            actual = work["clocks"][clock][label]["calendar"]
            nr = sum(len(b.dates) for b in blocks[:released])
            ni = sum(len(b.dates) for b in blocks[:issued])
            settled = sum(int(b.counts.sum()) for b in blocks[:released])
            pos = sum(int(b.counts[:, 1].sum()) for b in blocks[:released])
            common = dict(
                release_blocks=released,
                release_case_rows=nr,
                valid_labels=settled,
                positive_labels=pos,
                issue_blocks=issued,
                cell_probability_evaluations=144 * issued,
            )
            for a, g in (("cell144", 1), ("quarter", 5), ("seasonal", 13)):
                extra = int(g != 1)
                subset(
                    actual["by_policy"][a],
                    dict(
                        **common,
                        state_cells=144 * g,
                        state_array_bytes=16 * 144 * g,
                        count_additions=2 * (1 + extra) * settled,
                        issued_probabilities=ni,
                        smoothed_probability_evaluations=144 * issued * extra,
                        probability_gathers=ni,
                        issue_output_bytes=8 * ni,
                    ),
                )
            subset(
                actual["shared"],
                dict(
                    **common,
                    state_cells=17 * 144,
                    state_array_bytes=17 * 144 * 16,
                    count_additions=6 * settled,
                    label_validity_checks=nr,
                    intended_rows=ni,
                    prior_multiplications=144 * issued,
                    smoothed_probability_evaluations=288 * issued,
                    probability_gathers=3 * ni,
                    issue_output_bytes=24 * ni,
                ),
            )
        for a, g in (("cell144", 1), ("quarter", 5), ("base", 13)):
            actual = doc["clocks"][clock][a]
            actual_work = actual["work"]
            common_bytes = 16 * 144 * g
            grouped = {s: Counter() for s in ("warm", "scored", "terminal")}
            queued = []
            peak = peak_warm = 0
            fingerprint = hashlib.sha256()
            for t, b in enumerate(blocks):
                s = "warm" if t < WARM else "scored"
                n = len(b.dates)
                valid = int(b.counts.sum())
                pos = int(b.counts[:, 1].sum())
                grouped[s].update(
                    issues=1,
                    issued_rows=n,
                    issued_probability_bytes=8 * n,
                    cell_id_bytes_written=n,
                    cell_probability_evaluations=144,
                    smoothed_probability_evaluations=144 * int(g != 1),
                )
                grouped["terminal" if t + gap >= nblocks else s].update(
                    releases=1,
                    released_rows=n,
                    valid_labels=valid,
                    positives=pos,
                    count_additions=(2 if g == 1 else 4) * valid,
                    cell_id_bytes_read=n,
                )
                queued = (queued + [n])[-gap:]
                peak = max(peak, sum(queued))
                if t < WARM:
                    peak_warm = peak
                fingerprint.update(paths[clock][t][a].astype(">f8").tobytes())
            subset(
                actual_work,
                dict(
                    state_count_array_bytes=common_bytes,
                    peak_warm_retained_numeric_bytes=common_bytes + peak_warm,
                    peak_total_retained_numeric_bytes=common_bytes + peak,
                    before_terminal_retained_numeric_bytes=common_bytes + sum(queued),
                    after_terminal_retained_numeric_bytes=common_bytes,
                    issued_sha256_be_f64=fingerprint.hexdigest(),
                ),
            )
            for phase, expected in grouped.items():
                assert not set(expected) - set(actual_work[phase]) and all(
                    expected[k] == v for k, v in actual_work[phase].items()
                )
            assert all(
                median == statistics.median(p[k] for p in actual["timing_pass_ns"])
                for k, median in actual["median_ns"].items()
            )
    return dict(
        grid_months=len(blocks),
        standalone_arms=6,
        joint_checkpoints=10,
        base_costs_sha256=digest(directory / "base_costs.json"),
    )


def recorded_costs(directory, src, execution):
    timing = json.loads((directory / "timing.json").read_bytes())
    props = json.loads((directory / "allocations.json").read_bytes())
    subset(
        props,
        dict(
            panel_sha256=digest(directory / "panels.csv.gz"),
            work_sha256=digest(directory / "work.json"),
            script_sha256=digest(HERE / "profile_native.py"),
        ),
    )
    assert len(timing["passes"]) == 3
    for c, gap in CLOCKS.items():
        for a in (
            "calendar_joint",
            *(m for m in LABELS if m not in ("quarter", "cell144")),
        ):
            calls = Counter(commission=1)
            rows = Counter(commission=0)
            for t, b in enumerate(src.blocks):
                phase = "warm" if t < WARM else "scored"
                n = len(b.dates)
                for op in (
                    ("cut" if a != "calendar_joint" and t == WARM else phase)
                    + "_issue",
                    ("terminal" if t + gap >= len(src.blocks) else phase) + "_release",
                ):
                    calls[op] += 1
                    rows[op] += n
            for p in timing["passes"]:
                z = p["clocks"][c]
                assert calls == z["calls"][a] and rows == z["cases"][a]
                if a != "calendar_joint":
                    assert (
                        0
                        <= z["cut_commission_subset_ns"][a]
                        <= z["elapsed_ns"][a]["cut_issue"]
                    )
            for op in calls:
                durations = [
                    p["clocks"][c]["elapsed_ns"][a][op] for p in timing["passes"]
                ]
                assert (
                    min(durations) > 0
                    and statistics.median(durations) == timing["medians"][c][a][op]
                )
            if a != "calendar_joint":
                for op, record in props["clock_mode_operations"][c][a].items():
                    assert (
                        record["calls"]
                        == calls["commission" if op == "constructor" else op]
                    )
                    assert (
                        0
                        <= record["peak_above_both_endpoints"]
                        <= record["peak_above_entry"]
                        <= record["peak_total_traced"]
                    )
    files = json.loads((directory / "audit_storage.json").read_bytes())["files"]
    total = 0
    decoded = 0
    for name, v in files.items():
        target = directory / name
        size = target.stat().st_size
        if name.endswith(".gz"):
            with gzip.open(target, "rb") as f:
                actual = sum(len(chunk) for chunk in iter(lambda: f.read(1048576), b""))
            assert v == {"gzip_bytes": size, "uncompressed_bytes": actual}
        else:
            actual = size
            assert v == {"plain_bytes": size}
        total += size
        decoded += actual
    assert set(files) == set(execution["sha256"]) - {"audit_storage.json"}
    return dict(
        native_timing_passes=3,
        profiled_head_replays=22,
        stored_artifact_bytes=total,
        uncompressed_bytes=decoded,
        profile_sha256=digest(directory / "allocations.json"),
    )


def accounting(work, blocks, runs):
    snapshots = (
        "last_warm_issue",
        "cut_after_due_release_before_first_scored_head_issue",
        "first_scored_issue_after_commission",
        "last_scored_issue",
        "after_terminal",
    )
    summary = {}
    for c, run in runs.items():
        gap = CLOCKS[c]
        summary[c] = {}
        for a in (*GATES, *CONTROL, "base"):
            active = a in run.paths
            fixed = a in run.fixed
            base = a == "base"
            bank = run.paths.get(a)
            orig_anchor = entries(PAIRS)[run.a]
            gen = generator_for(run, a)
            terms = library_for(run, a)
            signed = entries(terms)
            inc = 0
            cut = False
            pending = {}
            window = []
            arch = []
            phase = {"warm": Counter(), "scored": Counter(), "cut_work": Counter()}
            rows = [len(b.dates) for b in blocks]
            valid = [int(b.counts.sum()) for b in blocks]
            static = 16 * len(PAIRS) + 8 * (1 + 4 * len(PAIRS)) * int(not base)
            peak = static
            pkpayload = pkhistory = pkarchive = pkn = pkcut = peak_workspace = 0

            def mem():
                return (
                    sum(pending.values()),
                    36 * sum(rows[i] for i in window),
                    36 * sum(rows[i] for i in arch),
                )

            def high():
                nonlocal peak, pkpayload, pkhistory, pkarchive, pkn
                p, h, z = mem()
                peak = max(peak, static + p + h + z)
                pkpayload = max(pkpayload, p)
                pkhistory = max(pkhistory, h)
                pkarchive = max(pkarchive, z)
                pkn = max(pkn, sum(rows[i] for i in pending))

            def kernel(scope, k, n, terms, anchor, parent, gains):
                nonlocal peak_workspace
                m = len(terms)
                k[scope + "_candidate_rows"] += n * (1 + 4 * m)
                if not n or (gains and not m):
                    return
                anchored = int(bool(anchor))
                k[scope + "_base_losses"] += n
                k[scope + "_anchor_products"] += anchored * n
                size = n * (60 + anchored)
                if not m:
                    peak_workspace = max(peak_workspace, size + 8)
                    return
                extra = int(
                    parent is not None and not (anchor and orig_anchor[0] == parent)
                )
                if parent is not None:
                    mult = n * (m + extra)
                    size += n * extra
                else:
                    mult = n * m * (len(terms[0]) - 1)
                for name, quantity in (
                    ("pair_products", n * m),
                    ("sign_multiplications", mult),
                    ("generator_products", n * extra),
                    ("offset_losses", 4 * n),
                    ("contraction_terms", 2 * n * m),
                ):
                    k[scope + "_" + name] += quantity
                peak_workspace = max(
                    peak_workspace,
                    size + n * m + 32 * n + 16 + 16 * n + 16 * m + 8 * (1 + 4 * m),
                )

            def release(t, terminal):
                nonlocal inc
                k = phase["warm" if t < WARM else "scored"]
                n = rows[t]
                v = valid[t]
                k.update(
                    release_blocks=1,
                    released_rows=n,
                    valid_rows=v,
                    missing_rows=n - v,
                    terminal_releases=int(terminal),
                )
                if not cut and not base:
                    k.update(raw_score_blocks=1, score_decay_entries=381)
                    kernel("raw", k, v, PAIRS, 0, None, True)
                    if fixed:
                        arch.append(t)
                        k.update(
                            warm_archive_blocks=1,
                            warm_archive_rows=n,
                            warm_archive_bytes=36 * n,
                        )
                if active:
                    if len(window) == 4:
                        removed = window.pop(0)
                        k.update(
                            window_evicted_blocks=1,
                            window_evicted_bytes=36 * rows[removed],
                        )
                    window.append(t)
                    k.update(
                        window_appended_blocks=1,
                        window_appended_rows=n,
                        window_appended_bytes=36 * n,
                    )
                    review = next((r for r in bank.reviews if r["origin"] == t), None)
                    if review:
                        qual = review["qualified"]
                        installed = review["installed"]
                        k.update(
                            reviews=1,
                            review_loss_rows=2 * v,
                            qualified_reviews=int(qual),
                            installations=int(installed),
                            zero_valid_reviews=int(v == 0),
                            terminal_qualified_uninstalled=int(qual and terminal),
                        )
                        if installed:
                            old = inc
                            inc = mapped(bank, review["nom"])
                            k[
                                "fills"
                                if not old
                                else "deletions"
                                if not inc
                                else "swaps"
                            ] += 1
                del pending[t]
                high()

            def check(label):
                ob = work["clocks"][c][label]["arms"][a]
                pp, hh, archive = mem()
                for k, v in phase.items():
                    assert set(v) <= set(ob[k]), (k, set(v) - set(ob[k]))
                    for name, num in ob[k].items():
                        assert v[name] == num, (c, a, label, k, name, v[name], num)
                num_terms = len(terms) if cut and not base else 0
                issued_pending = (
                    next(
                        (
                            s.t
                            for s in bank.steps
                            if s.nominee is not None and s.t in pending
                        ),
                        None,
                    )
                    if bank
                    else None
                )
                subset(
                    ob,
                    dict(
                        incumbent_id=inc,
                        anchor_id=run.a if cut and not base else None,
                        ranked_parent_id=run.p if cut and not base else None,
                        pending_blocks=list(pending),
                        pending_rows=sum(rows[k] for k in pending),
                        pending_payload_bytes=pp,
                        peak_pending_payload_bytes=pkpayload,
                        peak_pending_rows=pkn,
                        peak_cut_numeric_bytes=pkcut,
                        history_block_ids=list(window),
                        history_numeric_bytes=hh,
                        peak_history_numeric_bytes=pkhistory,
                        archive_bytes=archive,
                        peak_archive_bytes=pkarchive,
                        peak_state_array_bytes=peak,
                        static_array_bytes=static,
                        state_array_bytes=static + pp + hh + archive,
                        peak_group_workspace_bytes=peak_workspace,
                        pending_review_block=issued_pending,
                        terminal=label == snapshots[-1],
                        residual_physical_count=num_terms,
                        residual_signed_count=4 * num_terms,
                        eligible_ids=[GLOBAL[e] for e in signed]
                        if cut and not base
                        else [0],
                        pair_count=95,
                        triple_count=69,
                        full_entries=657,
                    ),
                )
                assert all(
                    ob[name] >= 0
                    for name in (
                        "entry_metadata_bytes",
                        "residual_id_metadata_bytes",
                        "commission_receipt_metadata_bytes",
                    )
                )

            for t, b in enumerate(blocks):
                if t >= gap:
                    release(t - gap, False)
                if t == WARM:
                    check(snapshots[1])
                    cut = True
                    if not base:
                        k = phase["cut_work"]
                        m = len(terms)
                        k.update(
                            original_ranking_entries=381,
                            generated_physical_terms=m,
                            generated_signed_ids=4 * m,
                        )
                        if a != "anchor":
                            k["catalog_physical_examined"] = (
                                95 if a in ("pair", "fixed_pair") else 69
                            )
                        static += 8 * m * (len(terms[0]) if m else 0) + 8 * m * int(
                            gen is not None
                        )
                        if fixed:
                            static += 8 * len(signed)
                        pkcut = static + sum(mem())
                        if fixed:
                            high()
                            assert arch == run.arrived
                            for u in arch:
                                k.update(
                                    archive_reread_blocks=1,
                                    archive_reread_rows=rows[u],
                                    archive_reread_valid=valid[u],
                                    archive_reread_bytes=36 * rows[u],
                                    residual_score_blocks=1,
                                    score_decay_entries=len(signed),
                                )
                                kernel("residual", k, valid[u], terms, run.a, gen, True)
                            k.update(
                                residual_ranking_entries=len(signed),
                                archive_released_bytes=36 * sum(rows[u] for u in arch),
                            )
                            arch.clear()
                            inc = GLOBAL[signed[run.fixed[a]]]
                n = rows[t]
                k = phase["warm" if t < WARM else "scored"]
                incoming = 35 * n * int(active or (not base and t < WARM))
                k.update(
                    issue_blocks=1,
                    issued_rows=n,
                    base_probability_reads=n,
                    validated_input_signs=27 * n,
                )
                if t >= WARM:
                    anchor = int(not base and bool(run.a))
                    k.update(
                        served_anchor_products=n * anchor,
                        forecast_sign_multiplications=n * anchor,
                    )
                    if active:
                        step = bank.steps[t - WARM]
                        assert mapped(bank, step.before) == inc
                        if step.ranking is not None:
                            history = step.ranking["window"]
                            assert history == window
                            v = sum(valid[i] for i in window)
                            w_rows = sum(rows[i] for i in window)
                            k.update(
                                history_searches=1,
                                history_reread_blocks=len(window),
                                history_reread_rows=w_rows,
                                history_reread_valid_rows=v,
                                history_reread_bytes=w_rows * 36,
                                ranked_entries=len(signed),
                            )
                            kernel("history", k, v, terms, run.a, gen, False)
                        inc = mapped(bank, step.served)
                        if a == "immediate" and step.before != step.served:
                            k["immediate_edits"] += 1
                        if step.nominee is not None:
                            incoming += 16 * n
                            k.update(nominations=1, shadow_rows=n)
                            new = bank.ids[step.nominee]
                            if new:
                                k.update(
                                    shadow_residual_products=n,
                                    forecast_sign_multiplications=n * (len(new[0]) - 1),
                                )
                    idx = (
                        bank.ids[step.served]
                        if active
                        else signed[run.fixed[a]]
                        if fixed
                        else EMPTY
                    )
                    if idx:
                        k.update(
                            served_residual_products=n,
                            forecast_sign_multiplications=n * (len(idx[0]) - 1),
                        )
                    k["served_nonempty_term_rows"] += n * (anchor + int(bool(inc)))
                k["pending_payload_bytes_written"] += incoming
                pending[t] = incoming
                high()
                if t == WARM - 1:
                    check(snapshots[0])
                if t == WARM:
                    check(snapshots[2])
            check(snapshots[3])
            for t in range(len(blocks) - gap, len(blocks)):
                release(t, True)
            check(snapshots[4])
            summary[c][a] = dict(
                history_rankings=phase["scored"]["history_searches"],
                candidate_valid_row_evaluations=phase["scored"][
                    "history_candidate_rows"
                ],
                peak_state_numeric_bytes=peak,
                peak_pending_numeric_bytes=pkpayload,
                peak_kernel_workspace_bytes=peak_workspace,
                peak_warm_archive_bytes=pkarchive,
            )
    return summary


def service(directory, blocks, runs):
    report = read(directory / "mechanism.json")
    for sec in ("input_sha256", "output_sha256"):
        for name, h in report[sec].items():
            assert digest(directory / name) == h
    rows = {}
    for name, idx in (
        ("state_runs.csv", "start_block"),
        ("review_service.csv", "origin_block"),
    ):
        with (directory / name).open(newline="") as f:
            table = {}
            for rec in csv.DictReader(f):
                key = rec["clock"], rec["arm"], int(rec[idx])
                assert key not in table
                table[key] = rec
            rows[name] = table
    runrows = rows["state_runs.csv"]
    reviewrows = rows["review_service.csv"]
    summary = {}
    n = len(blocks)

    def effects(run, bank, old, new, ts, base):
        stats = Counter()
        new_loss = []
        old_loss = []
        first = None
        for t in ts:
            b = blocks[t]
            m = run.months[t]
            shift = 0 if base else run.anchor
            shift0 = bank.shifts[:, old] if bank else np.zeros(len(m.base), np.int8)
            shift1 = bank.shifts[:, new] if bank else shift0
            p = prob(m.base, shift + shift0)
            q = prob(m.base, shift + shift1)
            old_loss.append(r15.table_loss(p, b.counts))
            new_loss.append(r15.table_loss(q, b.counts))
            changed = (abs(q - p) > 1e-12)[b.cells]
            stats.update(
                months=1,
                intended=len(b.dates),
                settled=int(b.counts.sum()),
                missing=int((b.outcome < 0).sum()),
                changed_issued=int(changed.sum()),
                changed_valid=int((changed & (b.outcome >= 0)).sum()),
            )
            if first is None and changed.any():
                j = int(np.flatnonzero(changed)[0])
                first = (b.dates[j].isoformat(), b.direction[j])
        return dict(
            **{
                k: stats[k]
                for k in (
                    "months",
                    "intended",
                    "settled",
                    "missing",
                    "changed_issued",
                    "changed_valid",
                )
            },
            old_nats=math.fsum(old_loss),
            new_nats=math.fsum(new_loss),
            gain_nats=math.fsum(old_loss) - math.fsum(new_loss),
            first_changed_stamp=first[0] if first else "",
            first_changed_direction=first[1] if first else "",
        )

    def compare_effect(row, tag, scope):
        for k, v in scope.items():
            if isinstance(v, float):
                close(float(row[tag + "_" + k]), v, 2e-8)
            else:
                assert row[tag + "_" + k] == str(v)

    for c, run in runs.items():
        per = report["clocks"][c]
        sums = {}
        for a in (*GATES, *CONTROL, "base"):
            bank = run.paths.get(a)
            if bank:
                seq = [s.served for s in bank.steps]
                edits = bank.changes
                proposals = [s for s in bank.steps if s.ranking and s.ranking["strict"]]
            elif a in run.fixed:
                bank = run.paths[
                    {
                        "fixed_pair": "pair",
                        "fixed_flat": "flat",
                        "fixed_child": "parent",
                    }[a]
                ]
                seq = [run.fixed[a]] * SCORE
                edits = []
                proposals = []
            else:
                seq = [0] * SCORE
                edits = []
                proposals = []
            starts = [WARM + i for i, j in enumerate(seq) if i == 0 or j != seq[i - 1]]
            origin = {v["at"]: v["origin"] for v in edits}
            total = []
            served = []
            spans = {}
            for start, stop in zip(starts, [*starts[1:], n], strict=True):
                old = seq[start - WARM - 1] if start > WARM else 0
                new = seq[start - WARM]
                row = runrows.pop((c, a, start))
                subset(
                    row,
                    dict(
                        residual_id=str(mapped(bank, new) if bank else 0),
                        previous_id=str(mapped(bank, old) if bank else 0),
                        end_block=str(stop - 1),
                        origin_block=str(origin[start]) if start in origin else "",
                    ),
                )
                metrics = {}
                for tag, period in (
                    ("service", range(start, stop)),
                    ("suffix", range(start, n)),
                ):
                    z = effects(run, bank, old, new, period, a == "base")
                    compare_effect(row, tag, z)
                    metrics[tag] = z
                spans[start] = metrics
                total.append(metrics["suffix"]["gain_nats"])
                served.append(metrics["service"]["new_nats"])
            for s in proposals:
                row = reviewrows.pop((c, a, s.t))
                r = s.ranking
                old = s.before
                new = r["best"]
                subset(
                    row,
                    dict(
                        old_id=str(mapped(bank, old)),
                        new_id=str(mapped(bank, new)),
                        history_blocks=" ".join(map(str, r["window"])),
                        history_settled=str(r["valid"]),
                    ),
                )
                for k, exp in (
                    ("historical_old_nats", r["loss"][old]),
                    ("historical_new_nats", r["loss"][new]),
                    ("historical_gain_nats", r["loss"][old] - r["loss"][new]),
                ):
                    close(float(row[k]), exp, 2e-8)
                at = next((x["at"] for x in edits if x["origin"] == s.t), None)
                if a != "immediate":
                    ev = next(x for x in bank.reviews if x["origin"] == s.t)
                    for k, exp in (
                        ("fresh_gain_nats", ev["gain"]),
                        ("fresh_old_nats", ev["inc_loss"]),
                        ("fresh_new_nats", ev["new_loss"]),
                    ):
                        close(float(row[k]), exp, 2e-8)
                for tag in ("service", "suffix"):
                    compare_effect(
                        row,
                        tag,
                        spans[at][tag]
                        if at is not None
                        else effects(run, bank, old, new, [], a == "base"),
                    )
            agg = per["arms"][a]
            sums[a] = math.fsum(total)
            close(sums[a], agg["telescope_gain_nats"], 2e-8)
            close(math.fsum(served), agg["observed_nats"], 2e-8)
        answer = sums["flat"] - sums["parent"]
        close(answer, per["telescope_parent_minus_flat_nats"], 2e-8)
        close(answer, per["observed_parent_minus_flat_nats"], 2e-8)
        summary[c] = answer
    assert not reviewrows and not runrows
    return dict(
        reviews=report["review_rows"],
        state_runs=report["run_rows"],
        telescope_parent_minus_flat_nats=summary,
        mechanism_sha256=digest(directory / "mechanism.json"),
    )


def validate(directory):
    assert fixtures()
    execution, chain = custody(directory)
    blocks, src = source()
    src["checked_target_masks"] = check_source_masks(directory, blocks)
    domain = read(directory / "domain.json")
    assert (
        domain["entries"]
        == [None, *[list(x[0]) + [OFFSETS[x[1]]] for x in entries(PAIRS + TRIPLES)[1:]]]
        and domain["axes"] == [23, 3, 1]
        and set(domain["policies"]) == set(LABELS)
    )
    runs = {}
    cal = {}
    for c, gap in CLOCKS.items():
        m, cal[c] = r15.calendar(blocks, gap)
        runs[c] = replay(m, gap)
    data, panel_receipt, hashes = compare_panels(directory, blocks, runs)
    cut = check_cut(directory, runs, blocks)
    issues = check_issues(directory, blocks, runs, cal, hashes, execution)
    search = assert_neighborhood(directory, runs)
    part = alias_checks(directory, blocks, runs)
    work = read(directory / "work.json")
    costs = accounting(work, blocks, runs)
    calendar = calendar_resources(directory, work, blocks, data)
    timing = recorded_costs(directory, SimpleNamespace(blocks=blocks), execution)
    doc, orders, loss = check_outcome_groups(directory, blocks, data)
    budget = decisions(directory, doc, data, blocks, orders)
    return dict(
        status="passed",
        verifier_sha256=digest(Path(__file__)),
        prior_independent_sha256=digest(PREVIOUS),
        custody=chain,
        source=src,
        method="Independent raw editions, physical UTC grid, integer directional cell counts and nine logit-shift loss evaluations per cell on immutable original q. Warm residual libraries are independently enumerated from A and P, with a new prospective gate per path. Allocation scans both directions jointly by a single original-score ordering.",
        review_service=service(directory, blocks, runs),
        commissioning=cut,
        issued_probabilities=panel_receipt,
        issue_and_release=issues,
        search=search,
        alias_partitions=part,
        outcomes=loss,
        schedules_and_witnesses=budget,
        model_work=costs,
        calendar_work=calendar,
        recorded_resources=timing,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory", type=Path, default=HERE)
    p.add_argument("--fixtures-only", action="store_true")
    p.add_argument("--output", type=Path)
    options = p.parse_args()
    if not __debug__:
        raise RuntimeError("Use Python without assertion suppression.")
    result = (
        {"synthetic": fixtures()}
        if options.fixtures_only
        else validate(options.directory)
    )
    encoded = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if options.output:
        options.output.write_text(encoded)
    else:
        sys.stdout.write(encoded)


if __name__ == "__main__":
    main()
