"""Independent audit of Burke-Gilman replacement gates on directional month-start issues.

From the project root run .venv/bin/python -B
research/growth_coordination_20261120/round_15/evaluation/verify.py.
Use --fixtures-only for invented observations, or --output PATH to save the receipt.
"""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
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
from zipfile import ZipFile
from urllib.parse import parse_qs, urlparse
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
ROOT = HERE.parents[3]
PREVIOUS = ROUND.parent / "round_14/evaluation/verify.py"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


assert (
    sha(PREVIOUS) == "3e539bb4be20e6f9fb6697a509965896eadf625a3b8d2753c771d9d50da2915b"
)
spec = importlib.util.spec_from_file_location("r15_verified_previous", PREVIOUS)
r14 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r14
spec.loader.exec_module(r14)
r13 = r14.r13
r12 = r14.r12
close, subset = r13.close, r13.subset
WARM = 72
SCORE = 24
P = 95
K = 381
AXES = (0,) * 23 + (1,) * 3 + (2,)
PAIRS = tuple(
    (i, j) for i, j in itertools.combinations(range(27), 2) if AXES[i] != AXES[j]
)
assert len(PAIRS) == P
CLOCKS = {"delayed": 2, "prompt": 1}
GATES = ("joint", "strict", "separate", "no_fallback", "protected_two", "mutable_one")
INCREMENTAL = ("separate", "no_fallback")
LABELS = (
    *GATES,
    "immediate",
    "mixture",
    "fixed",
    "anchor",
    "base",
    "quarter",
    "cell144",
)
LOG10 = math.log(10.0)
LOG20 = math.log(20.0)


def disposition(mode, before, challenger, inc_loss, cut_loss, target_loss, valid):
    old = tuple(before)
    new = tuple(challenger)
    shared = tuple(x for x in old if x in new)
    is_replacement = len(shared) < len(old) and len(shared) < len(new)
    joint = inc_loss - target_loss
    drop = inc_loss - cut_loss
    add = cut_loss - target_loss
    high = is_replacement and (mode == "strict" or mode in INCREMENTAL)
    threshold = LOG20 if high else LOG10
    if (
        valid
        and joint >= threshold
        and (not (is_replacement and mode in INCREMENTAL) or add >= LOG10)
    ):
        return new, "challenger", joint, drop, add, threshold
    if valid and is_replacement and mode == "separate" and drop >= LOG20:
        return shared, "fallback", joint, drop, add, threshold
    return old, "retain", joint, drop, add, threshold


def table_loss(p, counts):
    return math.fsum(-counts[:, 0] * np.log1p(-p) - counts[:, 1] * np.log(p))


class EditPath:
    def __init__(self, mode, anchor, size):
        self.mode = mode
        self.anchor = anchor
        self.size = size
        self.current = r14.canonical([anchor])
        self.pending = None
        self.steps = []
        self.events = []
        self.changes = []

    def issue(self, t, month, history):
        current = self.current
        new = core = ranking = None
        if self.pending is None:
            kind = (
                self.mode
                if self.mode in ("protected_two", "mutable_one", "immediate")
                else "mutable_two"
            )
            states = r14.neighborhood(current, self.anchor, kind, self.size)
            totals = np.zeros(len(states))
            for m in history:
                totals += r14.losses_for_states(m, states)
            best, strict, inc, cand, ties = r14.ordered_choice(states, totals, current)
            ranking = dict(
                history=[m.block for m in history],
                valid=sum(int(m.counts.sum()) for m in history),
                n=len(states),
                winner=best,
                inc_loss=inc,
                new_loss=cand,
                strict=strict,
                tied_best=ties,
            )
            if strict and self.mode == "immediate":
                self.current = best
                self.changes.append(
                    dict(at=t, origin=t, old=current, new=best, qualified="immediate")
                )
            elif strict:
                new = best
                core = tuple(i for i in current if i in new)
                self.pending = dict(
                    t=t,
                    old=current,
                    new=new,
                    core=core,
                    p=tuple(
                        r14.predictions(month, s).copy() for s in (current, core, new)
                    ),
                )
        self.steps.append(
            dict(
                t=t,
                before=current,
                served=self.current,
                new=new,
                core=core,
                rank=ranking,
                pending=self.pending["t"] if self.pending is not None else None,
            )
        )

    def release(self, effective, month, terminal):
        if self.pending is None or self.pending["t"] != month.block:
            return
        trial = self.pending
        self.pending = None
        n = int(month.counts.sum())
        inc, cut, cand = [table_loss(p, month.counts) for p in trial["p"]]
        to, decision, joint, rem, addition, threshold = disposition(
            self.mode, trial["old"], trial["new"], inc, cut, cand, n
        )
        close(joint, rem + addition, 5e-10)
        qual = decision != "retain"
        applied = qual and not terminal
        event = dict(
            origin=month.block,
            effective=effective if applied else None,
            old=trial["old"],
            target=trial["new"],
            core=trial["core"],
            selected=to,
            decision=decision,
            joint=joint,
            removal=rem,
            addition=addition,
            threshold=threshold,
            inc_loss=inc,
            cut_loss=cut,
            new_loss=cand,
            valid=n,
            qualified=qual,
            terminal=terminal,
            installed=applied,
        )
        self.events.append(event)
        if applied:
            self.current = to
            self.changes.append(
                dict(
                    at=effective,
                    origin=month.block,
                    old=trial["old"],
                    new=to,
                    qualified=decision,
                )
            )


@dataclass
class Month:
    t: int
    mid: int
    base: np.ndarray
    quarter: np.ndarray
    pooled: np.ndarray
    signs: np.ndarray
    counts: np.ndarray


@dataclass
class Replay:
    anchor: int
    fixed: int
    cut: dict
    arms: dict
    months: list
    forecasts: list
    history: list


def replay(months, lag, cut=WARM, pairs=PAIRS):
    strata = [r14.compile_month(m, pairs) for m in months]
    n = 1 + 4 * len(pairs)
    raw_score = np.zeros(n)
    full_ids = np.arange(n)
    heads = {}
    anchor = second = None
    receipt = {}
    held = []
    outputs = []
    origins = []
    for t, (m, raw) in enumerate(zip(strata, months, strict=True)):
        due = t - lag
        if due >= 0:
            prior = strata[due]
            for arm in heads.values():
                arm.release(t, prior, False)
            held = [*held[-3:], prior]
            if t <= cut:
                f = r13.expert_table(months[due], pairs)
                r13.gain_update(raw_score, r13.monthly_losses(f, prior.counts))
        if t == cut:
            anchor = r13.winner(raw_score, full_ids)
            legal = r13.domain(anchor, pairs)
            scores = np.zeros(len(legal))
            for u in range(due + 1):
                originally_issued = months[u]
                f = r13.expert_table(originally_issued, pairs, anchor)
                r13.gain_update(scores, r13.monthly_losses(f, originally_issued.counts))
            second = r13.winner(scores, legal)
            receipt = dict(
                raw=raw_score.copy(),
                residual=scores,
                legal=legal,
                released=list(range(due + 1)),
                pending=list(range(due + 1, t)),
            )
            heads = {a: EditPath(a, anchor, n) for a in (*GATES, "immediate")}
        p = {"base": m.base, "cell144": raw.pooled, "quarter": raw.quarter}
        if t < cut:
            p.update({a: m.base for a in LABELS if a not in p})
        else:
            for a, head in heads.items():
                head.issue(t, m, held)
                p[a] = r14.predictions(m, head.current)
            p["anchor"] = r14.predictions(m, r14.canonical([anchor]))
            p["fixed"] = r14.predictions(m, r14.canonical([anchor, second]))
            p["mixture"] = 0.5 * (p["protected_two"] + p["mutable_one"])
        origins.append([s.block for s in held])
        outputs.append(p)
    for j in range(len(months) - lag, len(months)):
        for arm in heads.values():
            arm.release(j + lag, strata[j], True)
    return Replay(anchor, second, receipt, heads, strata, outputs, origins)


def synthetic():
    # A replacement on the same physical pair has no entry in common. Confirm that
    # removing it earns the gain even when adding the proposed coefficient costs loss.
    assert disposition("separate", (2, 5), (3, 5), 100.0, 91.0, 92.0, 1)[:2] == (
        (5,),
        "fallback",
    )
    old = (1,)
    new = (4,)
    before = 100.0
    empty = 91.0
    candidate = 92.0
    assert disposition("joint", old, new, before, empty, candidate, 1)[:2] == (
        new,
        "challenger",
    )
    assert disposition("strict", old, new, before, empty, candidate, 1)[:2] == (
        new,
        "challenger",
    )
    assert disposition("separate", old, new, before, empty, candidate, 1)[:2] == (
        (),
        "fallback",
    )
    assert disposition("no_fallback", old, new, before, empty, candidate, 1)[:2] == (
        old,
        "retain",
    )
    assert disposition("separate", old, new, before, empty, candidate, 0)[:2] == (
        old,
        "retain",
    )
    assert disposition("separate", old, new, 100.0, 97.0, 94.0, 1)[:2] == (
        new,
        "challenger",
    )
    assert disposition("strict", old, new, 100.0, 105.0, 97.4, 1)[:2] == (old, "retain")
    for mode in GATES:
        assert disposition(mode, (1,), (), 100.0, 97.4, 97.4, 1)[:2] == (
            (),
            "challenger",
        )
    # Construct an actual fresh-label review producing enough removal gain to delete
    # the old term but too little addition gain to accept the signed replacement.
    q = np.array([0.5])
    signs = np.ones((1, 2), np.int8)
    counts = np.array([[65, 35]])
    raw = Month(9, 9, q, q, q, signs, counts)
    s = r14.compile_month(raw, [(0, 1)])
    for terminal in (False, True):
        h = EditPath("separate", 4, 5)
        h.pending = dict(
            t=9,
            old=(4,),
            new=(3,),
            core=(),
            p=tuple(r14.predictions(s, a) for a in ((4,), (), (3,))),
        )
        h.release(11, s, terminal)
        ev = h.events[-1]
        assert (
            ev["decision"] == "fallback"
            and ev["qualified"]
            and ev["installed"] == (not terminal)
        )
        assert h.current == ((4,) if terminal else ())
    z = 2 * np.asarray(list(itertools.product([0, 1], repeat=4)), np.int8) - 1
    q = 0.46 + 0.02 * z[:, 1]
    months = []
    for t in range(24):
        g = (
            z[:, 0] * z[:, 1]
            if t < 7
            else z[:, 0] * z[:, 1] - z[:, 2] * z[:, 3]
            if t < 14
            else -z[:, 2] * z[:, 3]
        )
        n = np.full(len(z), 70)
        pos = np.rint(n / (1 + np.exp(-g))).astype(int)
        y = np.column_stack((n - pos, pos))
        if t in (4, 11):
            y *= 0
        months.append(Month(t, t, q, q, q, z, y))
    for lag in (1, 2):
        run = replay(months, lag, 6, [(0, 1), (2, 3)])
        assert run.anchor == 4 and 4 in run.history[6]
        for p in run.forecasts:
            assert np.array_equal(
                p["mixture"], 0.5 * (p["protected_two"] + p["mutable_one"])
            )
        assert all(
            not ev["installed"] or ev["origin"] + lag == ev["effective"]
            for gate in run.arms.values()
            for ev in gate.events
        )
    return True


@dataclass
class Block:
    mid: int
    dates: list
    direction: list
    cells: np.ndarray
    outcome: np.ndarray
    reasons: list
    counts: np.ndarray


@lru_cache(maxsize=1)
def sign_cells():
    table = []
    for h, day, north in itertools.product(range(24), range(3), (True, False)):
        table.append(
            [h >= j for j in range(1, 24)] + [day == j for j in range(3)] + [north]
        )
    return 2 * np.asarray(table, np.int8) - 1


def settle(group, mixed):
    common = (
        "unsupported_resolution"
        if mixed
        else "absent"
        if not group
        else "conflict"
        if len(group) > 1
        else None
    )
    if common:
        return [(-1, common, None)] * 2
    channels = [r12.integer(v) for v in next(iter(group))]
    combined, *counts = channels
    if all(x is not None for x in channels) and combined != sum(counts):
        return [(-1, "combined_mismatch", None)] * 2
    return [
        (int(v >= 25), "accepted", v)
        if v is not None
        else (-1, "invalid_bike_direction", None)
        for v in channels[-2:]
    ]


def raw_source():
    folder = HERE / "source"
    capture = json.loads((folder / "source_receipt.json").read_bytes())
    mapping = json.loads((folder / "field_mapping.json").read_bytes())
    assert (
        sha(folder / "source_lock.json")
        == capture["source_lock_sha256"]
        == mapping["source_lock_sha256"]
    )
    assert (
        sha(HERE / "protocol_lock.json")
        == capture["evaluation_protocol_lock_sha256"]
        == mapping["evaluation_protocol_lock_sha256"]
    )
    assert (
        mapping["query_url"] == capture["query_url"] and capture["response_http"] == 200
    )
    query = urlparse(capture["query_url"])
    assert (
        query.scheme == "https"
        and query.hostname in ("data.seattle.gov", "cos-data.seattle.gov")
        and query.path == "/resource/2z5v-ecg8.csv"
    )
    path = folder / capture["preserved_file"]
    assert path.stat().st_size == capture["gzip_bytes"]
    assert sha(path) == capture["gzip_sha256"]
    raw = gzip.decompress(path.read_bytes())
    assert (
        hashlib.sha256(raw).hexdigest() == capture["raw_response_sha256"]
        and len(raw) == capture["raw_response_bytes"]
    )
    rr = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    headers = next(rr)
    assert len(headers) == len(set(headers)) == 6
    roles = ("date", "combined", "ped_north", "ped_south", "bike_north", "bike_south")
    assert headers == [mapping["fields"][role]["api_name"] for role in roles]
    dayfield = headers[0]
    assert parse_qs(query.query) == {
        "$select": [",".join(headers)],
        "$where": [
            f"{dayfield} >= '2017-01-01T00:00:00' AND {dayfield} < '2025-01-01T00:00:00'"
        ],
        "$order": [dayfield],
        "$limit": ["100000"],
    }
    assert (folder / "catalog.json").stat().st_size == mapping["catalog_bytes"]
    assert (
        sha(folder / "field_mapping.json") == capture["field_mapping_sha256"]
        and sha(folder / "catalog.json") == mapping["catalog_sha256"]
    )
    hours = defaultdict(set)
    copies = Counter()
    raw_times = set()
    mixed = set()
    n = 0
    for row in rr:
        n += 1
        assert len(row) == 6
        raw_times.add(row[0])
        stamp = datetime.fromisoformat(row[0])
        assert stamp.tzinfo is None and 2017 <= stamp.year < 2025
        wall = stamp.replace(minute=0, second=0, microsecond=0)
        if wall != stamp or (
            ("." in row[0]) and any(c != "0" for c in row[0].split(".", 1)[1])
        ):
            mixed.add(wall)
        else:
            hours[wall].add(tuple(row[1:]))
            copies[wall] += 1
    assert 0 < n == capture["source_records"] < 100000
    start = datetime(2017, 1, 1, tzinfo=r12.SEATTLE).astimezone(timezone.utc)
    end = datetime(2025, 1, 1, tzinfo=r12.SEATTLE).astimezone(timezone.utc)
    physical = defaultdict(list)
    for j in range((end - start) // r12.HOUR):
        ts = (start + j * r12.HOUR).astimezone(r12.SEATTLE)
        physical[ts.replace(tzinfo=None)].append(ts)
    digest = {k: hashlib.sha256() for k in ("warm", "deployment", "all")}
    reasons = {k: hashlib.sha256() for k in digest}
    values = defaultdict(list)
    coverage = defaultdict(Counter)
    direc = defaultdict(Counter)
    monthly = defaultdict(Counter)
    pairs = defaultdict(Counter)
    detailed = defaultdict(lambda: defaultdict(Counter))
    run_rows = defaultdict(list)
    z = sign_cells()

    def frame(dict_hash, scope, entries):
        msg = (json.dumps(entries, separators=(",", ":")) + "\n").encode()
        dict_hash["all"].update(msg)
        dict_hash[scope].update(msg)

    for wall, stamps in sorted(physical.items()):
        if len(stamps) != 1:
            continue
        t = stamps[0]
        mid = r12.month_id(t.year, t.month)
        phase = "warm" if t.year < 2023 else "deployment"
        outcomes = settle(hours.get(wall, set()), wall in mixed)
        month = r12.name(mid)
        official_hours = detailed[month]["hours"]
        official_hours["intended_hours"] += 1
        both = tuple(y >= 0 for y, _, _ in outcomes)
        official_hours[
            {
                (True, True): "both_valid",
                (False, False): "both_missing",
                (True, False): "north_only",
                (False, True): "south_only",
            }[both]
        ] += 1
        if wall not in mixed and len(hours.get(wall, ())) == 1:
            vals = [r12.integer(i) for i in next(iter(hours[wall]))]
            if all(i is not None for i in vals):
                official_hours["complete_five_numeric"] += 1
                official_hours[
                    "complete_five_agree"
                    if vals[0] == sum(vals[1:])
                    else "complete_five_mismatch"
                ] += 1
            else:
                official_hours["incomplete_five_numeric"] += 1
                for role, x in zip(roles[1:], vals, strict=True):
                    official_hours["unavailable_" + role] += int(x is None)
        valid_count = sum(v[0] >= 0 for v in outcomes)
        pairs[phase][("both_missing", "one_missing", "both_settled")[valid_count]] += 1
        for j, (y, why, count) in enumerate(outcomes):
            name = ("north", "south")[j]
            cell = (t.hour * 3 + max(0, t.weekday() - 4)) * 2 + j
            bits = ((z[cell] + 1) // 2).tolist()
            frame(digest, phase, [t.isoformat(), name, bits, None if y < 0 else y])
            frame(reasons, phase, [t.isoformat(), name, None if y < 0 else y, why])
            values[mid].append((t, name, cell, y, why))
            status = "missing" if y < 0 else "observed_zero" if count == 0 else None
            if status:
                groups = run_rows[phase, name, status]
                if groups and t.timestamp() - groups[-1][1].timestamp() == 3600:
                    groups[-1][1] = t
                    groups[-1][2] += 1
                else:
                    groups.append([t, t, 1])
            d = detailed[month][name]
            d.update(
                intended=1,
                settled=int(y >= 0),
                missing=int(y < 0),
                positive=int(y == 1),
                explicit_zero=int(count == 0),
            )
            if y < 0:
                d[why] += 1
            for met in (coverage[phase], direc[phase, name], monthly[r12.name(mid)]):
                met.update(
                    intended=1,
                    settled=int(y >= 0),
                    positive=int(y == 1),
                    missing=int(y < 0),
                    explicit_bicycle_zero=int(count == 0),
                )
                met["reason_" + why] += 1
    blocks = []
    for mid, group in sorted(values.items()):
        dates, dirs, cells, ys, reason = zip(*group, strict=True)
        cells = np.asarray(cells)
        ys = np.asarray(ys)
        freq = np.column_stack(
            [np.bincount(cells[ys == v], minlength=144) for v in (0, 1)]
        )
        blocks.append(
            Block(mid, list(dates), list(dirs), cells, ys, list(reason), freq)
        )
    assert (
        len(blocks) == 96
        and coverage["warm"]["intended"] == 105144
        and coverage["deployment"]["intended"] == 35080
    )
    for mo, dat in detailed.items():
        leap = int(mo.endswith("-03"))
        fold = int(mo.endswith("-11"))
        dat["hours"].update(
            wall_hours=dat["hours"]["intended_hours"] + leap + fold,
            nonexistent=leap,
            ambiguous=fold,
        )
    eligible_counts = [(copies[k], len(hours[k])) for k in copies if k not in mixed]
    transport = dict(
        raw_records=n,
        distinct_timestamp_tokens=len(raw_times),
        distinct_wall_hours=len(set(hours) | mixed),
        unsupported_wall_hours=len(mixed),
        native_repeated_wall_hours=sum(n > 1 for n, _ in eligible_counts),
        exact_duplicate_native_rows=sum(n - u for n, u in eligible_counts),
        conflicting_native_wall_hours=sum(u > 1 for _, u in eligible_counts),
    )
    runs = [
        dict(
            phase=g[0],
            direction=g[1],
            status=g[2],
            start=first.isoformat(),
            end=last.isoformat(),
            hours=str(count),
        )
        for g, periods in run_rows.items()
        for first, last, count in periods
    ]
    return blocks, dict(
        detailed=detailed,
        transport=transport,
        runs=runs,
        raw_sha256=capture["raw_response_sha256"],
        gzip_sha256=capture["gzip_sha256"],
        headers=headers,
        rows=n,
        mapping_sha256=sha(folder / "field_mapping.json"),
        sample_sha256={k: h.hexdigest() for k, h in digest.items()},
        reasons_sha256={k: h.hexdigest() for k, h in reasons.items()},
        coverage=dict(coverage),
        monthly=dict(monthly),
        by_direction={
            s: {d: direc[s, d] for d in ("north", "south")} for s in coverage
        },
        physical_hours=dict(pairs),
    )


def calendar(blocks, lag):
    store = np.zeros((12, 144, 2), np.int64)
    months = []
    history = []

    def hash_ns(counts):
        value = np.stack((counts.sum(axis=-1), counts[..., 1]), axis=-1).astype(">i8")
        return hashlib.sha256(value.tobytes()).hexdigest()

    for t, b in enumerate(blocks):
        if t >= lag:
            old = blocks[t - lag]
            store[old.mid % 12] += old.counts
        shared = store.sum(axis=0)
        season = store[b.mid % 12]
        qall = store.reshape(4, 3, 144, 2).sum(axis=1)
        qcounts = qall[(b.mid % 12) // 3]
        p = (shared[:, 1] + 0.5) / (shared.sum(axis=1) + 1.0)
        q = (season[:, 1] + 32 * p) / (season.sum(axis=1) + 32)
        quarter = (qcounts[:, 1] + 32 * p) / (qcounts.sum(axis=1) + 32)
        months.append(Month(t, b.mid, q, quarter, p, sign_cells(), b.counts))
        history.append(
            dict(
                through_month=old.mid if t >= lag else None,
                issued_through=b.mid,
                valid=int(shared.sum()),
                positives=int(shared[:, 1].sum()),
                occupied_cells=int(np.sum(shared.sum(axis=1) > 0)),
                count_sha256_be_int64_n_s=dict(
                    seasonal=hash_ns(store),
                    quarter=hash_ns(qall),
                    cell144=hash_ns(shared),
                ),
            )
        )
    return months, history


def mask_fixture():
    for groups, mixed, expected in (
        ({("105", "15", "15", "25", "50")}, False, (1, 1)),
        ({("104", "15", "15", "25", "50")}, False, (-1, -1)),
        ({("105", "15", "15", "25", "50")}, True, (-1, -1)),
        ({("10", "bad", "1", "0", "35")}, False, (0, 1)),
        ({("", "1", "2", "24", "0.3")}, False, (0, -1)),
        ({("23", "1", "2", "", "20")}, False, (-1, 0)),
        (set(), False, (-1, -1)),
        ({("25", "0", "0", "25", "0"), ("26", "0", "0", "25", "1")}, False, (-1, -1)),
    ):
        assert tuple(x[0] for x in settle(groups, mixed)) == expected
    p = np.array([0.8, 0.65])
    q = np.array([0.4, 0.7])
    ys = np.array([-1, -1])
    oracle = r14.paired_bounds(p, q, ys, ys)
    vals = [
        sum(
            math.log((q[i] if r else 1 - q[i]) / (p[i] if r else 1 - p[i]))
            for i, r in enumerate(y)
        )
        for y in itertools.product([0, 1], repeat=2)
    ]
    np.testing.assert_allclose(
        oracle["unrestricted"], [min(vals), max(vals)], atol=1e-15
    )
    return True


canonical, pair, predictions = r14.canonical, r14.pair, r14.predictions
valid_state = r14.valid_state


def panel_ledger(directory, source, runs):
    b = source.blocks
    paths = {c: [] for c in CLOCKS}
    peaks = Counter()
    tested = Counter()
    counts = Counter()
    hashes = {}
    with gzip.open(directory / "panels.csv.gz", "rt", newline="") as inp:
        for (clock, t), items in itertools.groupby(
            csv.DictReader(inp), lambda r: (r["clock"], int(r["block"]))
        ):
            rows = list(items)
            block = b[t]
            run = runs[clock]
            p = {}
            assert len(paths[clock]) == t and len(rows) == len(block.dates)
            assert all(
                rec["month"] == r12.name(block.mid)
                and rec["phase"] == ("warm" if t < WARM else "scored")
                and rec["issue_time"] == block.dates[0].isoformat()
                and rec["timestamp"] == stamp.isoformat()
                and rec["direction"] == direction
                and int(rec["cell"]) == cell
                and (-1 if rec["y"] == "" else int(rec["y"])) == y
                for rec, stamp, direction, cell, y in zip(
                    rows,
                    block.dates,
                    block.direction,
                    block.cells,
                    block.outcome,
                    strict=True,
                )
            )
            for arm in LABELS:
                p[arm] = np.asarray([float(r["p_" + arm]) for r in rows])
                expected = run.forecasts[t][arm][block.cells]
                delta = float(np.max(abs(expected - p[arm])))
                assert delta < 2e-12, (clock, t, arm, delta)
                peaks[arm] = max(peaks[arm], delta)
                counts["issued"] += len(rows)
            assert np.array_equal(
                p["mixture"], 0.5 * (p["protected_two"] + p["mutable_one"])
            )
            h = hashlib.sha256()
            for col in rows[0]:
                if col.startswith("p_"):
                    h.update(p[col[2:]].astype(">f8").tobytes())
            for field in (k for k in rows[0] if k.startswith(("shadow_", "cut_"))):
                key, arm = field.split("_", 1)
                col = [r[field] for r in rows]
                slot = run.arms[arm]
                who = (
                    slot.steps[t - WARM]["new" if key == "shadow" else "core"]
                    if t >= WARM
                    else None
                )
                if who is None:
                    assert col == [""] * len(rows)
                else:
                    native = np.array(col, dtype=float)
                    target = predictions(run.months[t], who)[block.cells]
                    delta = float(np.max(abs(native - target)))
                    assert delta < 2e-12, (clock, t, arm, who, delta)
                    h.update(native.astype(">f8").tobytes())
                    tested[arm] = max(tested[arm], delta)
                    counts[key] += len(rows)
            hashes[clock, t] = h.hexdigest()
            paths[clock].append(p)
    assert all(len(i) == len(b) for i in paths.values())
    return (
        paths,
        dict(
            max_probability_discrepancy=peaks, max_shadow_discrepancy=tested, **counts
        ),
        hashes,
    )


def neighbor_ledger(directory, runs):
    seen = set()
    total = 0
    peak = 0.0
    num_ties = 0
    hits_distribution = Counter()
    with gzip.open(directory / "neighbor_losses.csv.gz", "rt", newline="") as file:
        for (clock, t, a), group in itertools.groupby(
            csv.DictReader(file), lambda r: (r["clock"], int(r["block"]), r["policy"])
        ):
            run = runs[clock]
            tr = run.arms[a].steps[t - WARM]
            r = tr["rank"]
            assert r is not None and (clock, t, a) not in seen
            seen.add((clock, t, a))
            kind = (
                a
                if a in ("protected_two", "mutable_one", "immediate")
                else "mutable_two"
            )
            states = r14.neighborhood(tr["before"], run.anchor, kind, K)
            expected = np.zeros(len(states))
            for m in r["history"]:
                expected += r14.losses_for_states(run.months[m], states)
            obs = {}
            for row in group:
                assert row["month"] == r12.name(run.months[t].mid)
                ids = tuple(map(int, row["state"].split("|"))) if row["state"] else ()
                assert ids not in obs
                obs[ids] = float(row["loss_nats"])
            assert obs.keys() == set(states)
            logged = np.array([obs[s] for s in states])
            difference = float(np.max(abs(expected - logged)))
            assert difference < 2e-8, (clock, t, a, difference)
            chosen, strict, inc, best, ties = r14.ordered_choice(
                states, logged, tr["before"]
            )
            assert chosen == r["winner"] and strict == r["strict"], (
                clock,
                t,
                a,
                chosen,
                r["winner"],
                strict,
                r["strict"],
            )
            peak = max(peak, difference)
            total += len(obs)
            num_ties += int(ties > 1)
            hits_distribution[clock, a] += 1
    want = {
        (c, t, s)
        for c in CLOCKS
        for s in (*GATES, "immediate")
        for t in range(WARM, WARM + SCORE)
        if runs[c].arms[s].steps[t - WARM]["rank"] is not None
    }
    assert want == seen
    return dict(
        searches=len(seen),
        state_losses_checked=total,
        max_state_loss_discrepancy_nats=peak,
        searches_with_tied_best=num_ties,
        by_clock={
            c: {a: hits_distribution[c, a] for a in (*GATES, "immediate")}
            for c in CLOCKS
        },
    )


def check_rank(actual, trial):
    r = trial["rank"]
    if r is None:
        assert actual is None
        return
    subset(
        actual,
        dict(
            neighborhood_size=r["n"],
            history_block_ids=r["history"],
            history_valid_rows=r["valid"],
            incumbent_state=list(trial["before"]),
            winner_state=list(r["winner"]),
            strict=r["strict"],
        ),
    )
    for key, raw in (
        ("incumbent_loss", r["inc_loss"]),
        ("winner_loss", r["new_loss"]),
        ("winner_rounded_loss", float(np.round(r["new_loss"], 10))),
        ("incumbent_rounded_loss", float(np.round(r["inc_loss"], 10))),
    ):
        if key in actual:
            close(actual[key], raw, 2e-8)


def issue_ledger(directory, source, runs, histories, panel_hashes, execution):
    b = source.blocks
    cuts = json.loads((directory / "commission.json").read_bytes())
    recs = Counter()
    final = defaultdict(list)
    doc_hash = {k: hashlib.sha256() for k in CLOCKS}

    def issue_mode(a, d, run, t):
        warm = t < WARM
        if a in (*GATES, "immediate") and not warm:
            chk = run.arms[a].steps[t - WARM]
            served = chk["served"]
            n = chk["new"]
            pending = chk["pending"]
            check_rank(d["ranking"], chk)
            if a == "immediate" and chk["before"] != chk["served"]:
                subset(
                    d["immediate_edit"],
                    dict(
                        block_id=t,
                        old_state=list(chk["before"]),
                        new_state=list(chk["served"]),
                        effective_issue_id=t,
                    ),
                )
            else:
                assert d["immediate_edit"] is None
        elif a in ("base", "anchor", "fixed") or warm:
            served = (
                ()
                if a == "base" or warm
                else canonical((run.anchor, run.fixed))
                if a == "fixed"
                else canonical((run.anchor,))
            )
            n = pending = None
            assert d["ranking"] is None
        else:
            raise AssertionError(a)
        assert (
            valid_state(d["served_state"]) == served
            and valid_state(d["nominee_state"]) == n
        )
        assert valid_state(d["cut_state"]) == (
            tuple(v for v in served if v in n) if n is not None else None
        )
        assert d["pending_review_block"] == pending
        assert d["anchor_id"] == (None if warm or a == "base" else run.anchor)

    with gzip.open(directory / "issues.jsonl.gz", "rt") as file:
        for line in file:
            row = json.loads(line)
            c = row["clock"]
            t = row["block"]
            gap = CLOCKS[c]
            ordinary = row["kind"] == "issue"
            run = runs[c]
            h = doc_hash[c]
            if ordinary:
                assert recs[c] == t
                recs[c] += 1
                if t == WARM:
                    h.update(
                        json.dumps(
                            cuts[c], sort_keys=True, separators=(",", ":")
                        ).encode()
                    )
                due = t - gap if t >= gap else None
                subset(
                    row,
                    dict(
                        month=r12.name(b[t].mid),
                        issue_time=b[t].dates[0].isoformat(),
                        due=due,
                        panel_sha256=panel_hashes[c, t],
                        phase="warm" if t < WARM else "scored",
                        pending_origins=list(
                            range(0 if due is None else due + 1, t + 1)
                        ),
                    ),
                )
                subset(row["history"], histories[c][t])
                for a, d in row["arms"].items():
                    if a != "mixture":
                        issue_mode(a, d, run, t)
                    else:
                        for g in ("protected_two", "mutable_one"):
                            assert d["components"][g] == row["arms"][g]
            else:
                assert row["kind"] == "terminal"
                due = t
                final[c].append(due)
            h.update(json.dumps(row, sort_keys=True, separators=(",", ":")).encode())
            if due is None:
                assert all(v is None for v in row["release"].values())
                continue
            for a, rel in row["release"].items():
                if a == "mixture":
                    for g in ("protected_two", "mutable_one"):
                        assert rel["components"][g] == row["release"][g]
                    continue
                block = b[due]
                subset(
                    rel,
                    dict(
                        block_id=due,
                        row_count=len(block.dates),
                        valid_count=int(block.counts.sum()),
                        terminal=not ordinary,
                    ),
                )
                ev = (
                    next((e for e in run.arms[a].events if e["origin"] == due), None)
                    if a in GATES
                    else None
                )
                if ev is None:
                    assert rel["review"] is None
                else:
                    frozen_review(a, rel["review"], ev, run.anchor)
    for c, gap in CLOCKS.items():
        assert final[c] == list(range(len(b) - gap, len(b))) and recs[c] == len(b)
    proof = {k: v.hexdigest() for k, v in doc_hash.items()}
    assert proof == execution["forecast_fingerprints"]
    return proof


def commission(directory, src, runs):
    given = json.loads((directory / "commission.json").read_bytes())
    checked = 0
    errors = Counter()
    out = {}
    for c, run in runs.items():
        ref = run.cut
        scope = given[c]
        assert scope["base"] is None
        for arm, rec in scope.items():
            if arm == "base":
                continue
            subset(
                rec,
                dict(
                    anchor_id=run.anchor,
                    eligible_residual_ids=ref["legal"].tolist(),
                    arrived_warm_block_ids=ref["released"],
                    pending_warm_block_ids=ref["pending"],
                    arrived_warm_valid_rows=sum(
                        int(src.blocks[t].counts.sum()) for t in ref["released"]
                    ),
                    selected_residual_id=run.fixed if arm == "fixed" else None,
                    bank_weights_at_cut=None,
                ),
            )
            for key, tab in (
                ("original_scores_at_cut", ref["raw"]),
                ("residual_scores_at_cut", ref["residual"] if arm == "fixed" else None),
            ):
                if tab is None:
                    assert rec[key] is None
                    continue
                discrepancy = float(np.max(abs(np.asarray(rec[key]) - tab)))
                assert discrepancy < 1e-8
                errors[key] = max(errors[key], discrepancy)
                checked += len(tab)
        out[c] = dict(
            anchor_id=run.anchor,
            fixed_residual_id=run.fixed,
            valid_arrived_at_cut=scope["fixed"]["arrived_warm_valid_rows"],
            warm_arrivals=len(ref["released"]),
            pending_warm=list(ref["pending"]),
            first_window=run.history[WARM],
        )
    return dict(clocks=out, values_checked=checked, max_abs_errors=errors)


def check_domain(directory):
    d = json.loads((directory / "domain.json").read_bytes())
    assert d["entries"] == [
        None,
        *([i, j, float(v)] for i, j in PAIRS for v in (-1, -0.5, 0.5, 1)),
    ]
    assert d["axes"] == [23, 3, 1] and set(d["policies"]) == set(LABELS)


def locks(directory):
    manifests = [
        HERE / "source/source_lock.json",
        HERE / "protocol_lock.json",
        HERE / "source/implementation_lock.json",
        ROUND / "prototype/model_lock.json",
        HERE / "implementation_lock.json",
    ]
    inputs = {}
    for path in manifests:
        d = json.loads(path.read_bytes())
        for name, expected in d["sha256"].items():
            if name not in inputs:
                assert sha(ROOT / name) == expected, (path, name)
                inputs[name] = expected
            else:
                assert inputs[name] == expected
    src = json.loads((HERE / "source/source_receipt.json").read_bytes())
    execution = json.loads((directory / "execution_receipt.json").read_bytes())
    manifest = json.loads(manifests[-1].read_bytes())
    archive = HERE / "execution_files.zip"
    assert sha(archive) == manifest["package_sha256"]
    with ZipFile(archive) as files:
        for file, digest in manifest["sha256"].items():
            if not file.endswith(".gz"):
                assert hashlib.sha256(files.read(file)).hexdigest() == digest
    for name, digest in execution["sha256"].items():
        assert sha(directory / name) == digest
    assert (
        sha(manifests[-1]) == execution["implementation_lock_sha256"]
        and execution["identical_passes"] == 3
    )
    dates = [json.loads(p.read_bytes())["locked_utc"] for p in manifests]
    binding = json.loads((HERE / "source/field_mapping.json").read_bytes())
    chain = [
        dates[0],
        dates[1],
        binding["catalog_request_utc"],
        binding["catalog_response_completed_utc"],
        binding["locked_utc"],
        src["request_setup_utc"],
        src["response_completed_utc"],
        src["preserved_utc"],
        dates[2],
        dates[4],
        execution["started_utc"],
        execution["finished_utc"],
    ]
    timeline = list(map(datetime.fromisoformat, chain))
    assert timeline == sorted(timeline) and datetime.fromisoformat(
        dates[3]
    ) <= datetime.fromisoformat(dates[4])
    return execution, dict(
        locks={str(p.relative_to(ROUND)): sha(p) for p in manifests},
        inputs=len(inputs),
        archive_sha256=sha(archive),
        execution_sha256=sha(directory / "execution_receipt.json"),
        artifact_sha256=execution["sha256"],
        results_sha256=sha(directory / "results.json"),
    )


def calendar_resources(directory, work, blocks, paths):
    # Counters and bytes follow from physically issued rows, first releases and the exact sufficient counts.
    doc = json.loads((directory / "base_costs.json").read_bytes())
    subset(
        doc,
        dict(
            timing_passes=3,
            traced_passes=1,
            ledger_sha256=sha(directory / "panels.csv.gz"),
            base_costs_source_sha256=sha(HERE / "base_costs.py"),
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
        base_costs_sha256=sha(directory / "base_costs.json"),
    )


def recorded_costs(directory, src, execution):
    timing = json.loads((directory / "timing.json").read_bytes())
    props = json.loads((directory / "allocations.json").read_bytes())
    subset(
        props,
        dict(
            panel_sha256=sha(directory / "panels.csv.gz"),
            work_sha256=sha(directory / "work.json"),
            script_sha256=sha(HERE / "profile_native.py"),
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
        profile_sha256=sha(directory / "allocations.json"),
    )


def edit_accounting(work, src, runs):
    checkpoints = [
        "last_warm_issue",
        "cut_after_due_release_before_first_scored_head_issue",
        "first_scored_issue_after_commission",
        "last_scored_issue",
        "after_terminal",
    ]
    P = len(PAIRS)
    blocks = src.blocks
    N = len(blocks)
    summary = {}
    for c, run in runs.items():
        gap = CLOCKS[c]
        A = run.anchor
        L = len(run.cut["legal"])
        p = (L - 1) // 4
        official = work["clocks"][c]
        summary[c] = {}
        both_states = {k: {} for k in ("protected_two", "mutable_one")}
        for a in ("base", "anchor", "fixed", *GATES, "immediate"):
            dynamic = a in run.arms
            gate = run.arms.get(a)
            events = {e["origin"]: e for e in gate.events} if gate else {}
            state = ()
            cut = False
            flags = {"warm": Counter(), "scored": Counter()}
            commission_work = Counter()
            queued = {}
            window = []
            arch = 0
            peak_arc = peak_queue = peak_rows = peak_blocks = peak_window = peak_cut = 0
            static = (16 * P + 8 * K) if a != "base" else 0
            peak_total = static
            issued = released = 0

            def payload():
                return sum(x[1] for x in queued.values())

            def window_bytes():
                return 36 * sum(len(blocks[t].dates) for t in window)

            def memory():
                return static + arch + payload() + window_bytes()

            def accumulate_peak(op):
                nonlocal peak_total
                peak_total = max(peak_total, memory())
                if a in both_states:
                    both_states[a][op] = memory()

            def check(label):
                snapshot = official[label]["arms"][a]
                known = next((t for t in queued if t in events), None)
                subset(
                    snapshot,
                    dict(
                        next_issue_id=issued,
                        next_release_id=released,
                        pending_blocks=list(queued),
                        pending_rows=sum(v[0] for v in queued.values()),
                        pending_payload_bytes=payload(),
                        peak_pending_payload_bytes=peak_queue,
                        pending_review_block=known,
                        peak_pending_rows=peak_rows,
                        peak_pending_blocks=peak_blocks,
                        static_array_bytes=static,
                        state_array_bytes=memory(),
                        peak_state_array_bytes=peak_total,
                        peak_archive_bytes=peak_arc,
                        archive_bytes=arch,
                        peak_cut_numeric_bytes=peak_cut,
                        snapshot_float_payload_bytes=8
                        * commission_work["cut_recorded_snapshot_values"],
                        terminal=label == "after_terminal",
                        anchor_id=A if cut and a != "base" else None,
                        eligible_residual_ids=run.cut["legal"].tolist()
                        if cut and a != "base"
                        else [],
                        score_table_entries=(K if a != "base" else 0)
                        + (L if cut and a == "fixed" else 0),
                        weight_table_entries=0,
                    ),
                )
                if dynamic:
                    subset(
                        snapshot,
                        dict(
                            served_state=list(state),
                            history_block_ids=list(window),
                            history_numeric_bytes=window_bytes(),
                            peak_history_numeric_bytes=peak_window,
                        ),
                    )
                for category, meter in (*flags.items(), ("cut_work", commission_work)):
                    actual = snapshot[category]
                    assert not set(meter) - set(actual), (
                        a,
                        label,
                        category,
                        set(meter) - set(actual),
                    )
                    for k, v in actual.items():
                        assert meter[k] == v, (c, a, label, category, k, meter[k], v)

            def release(t, terminal):
                nonlocal arch, peak_arc, state, peak_window, released
                b = blocks[t]
                n = len(b.dates)
                valid = int(b.counts.sum())
                w = flags["warm" if t < WARM else "scored"]
                if a != "base" and not cut:
                    r13.score_meter(w, "raw", valid, K, 0)
                if a == "fixed" and not cut:
                    arch += 36 * n
                    peak_arc = max(peak_arc, arch)
                    w.update(
                        warm_archive_blocks_added=1,
                        warm_archive_rows_added=n,
                        warm_archive_label_bytes_written=n,
                        warm_archive_payload_bytes_added=36 * n,
                    )
                if dynamic:
                    if len(window) == 4:
                        u = window.pop(0)
                        r = len(blocks[u].dates)
                        w.update(
                            window_evicted_blocks=1,
                            window_evicted_rows=r,
                            window_evicted_bytes=36 * r,
                        )
                    window.append(t)
                    peak_window = max(peak_window, window_bytes())
                    w.update(
                        window_appended_blocks=1,
                        window_appended_rows=n,
                        window_appended_bytes=36 * n,
                    )
                    if t in events:
                        e = events[t]
                        q = e["qualified"]
                        installed = e["installed"]
                        w.update(
                            reviews=1,
                            qualified_reviews=int(q),
                            installations=int(installed),
                            zero_valid_reviews=int(valid == 0),
                            terminal_qualified_uninstalled=int(q and terminal),
                            review_loss_rows=2 * valid,
                        )
                        replacement = e["old"] != e["core"] and e["target"] != e["core"]
                        prefix = "decision_cut_" if a in INCREMENTAL else "audit_cut_"
                        w["replacement_reviews"] += int(replacement)
                        w[prefix + "loss_rows"] += int(replacement) * valid
                        w["incremental_approvals"] += int(
                            replacement
                            and a in INCREMENTAL
                            and e["decision"] == "challenger"
                        )
                        w["fallback_approvals"] += int(e["decision"] == "fallback")
                        w["fallback_installs"] += int(
                            installed and e["decision"] == "fallback"
                        )
                        if installed:
                            edit = r14.describe_edit(e["old"], e["selected"], A)
                            state = e["selected"]
                            w[
                                {
                                    "insert": "confirmed_inserts",
                                    "delete": "confirmed_deletes",
                                }.get(edit["edit_kind"], "confirmed_replaces")
                            ] += 1
                            w["same_pair_changes"] += int(
                                edit["edit_kind"]
                                in ("reverse_on_same_pair", "resize_on_same_pair")
                            )
                w.update(
                    release_blocks=1,
                    released_rows=n,
                    valid_rows=valid,
                    missing_rows=n - valid,
                    terminal_releases=int(terminal),
                    pending_rows_released=n,
                )
                released += 1
                del queued[t]
                accumulate_peak(("release", t))

            for t, b in enumerate(blocks):
                if t >= gap:
                    release(t - gap, False)
                if t == WARM:
                    check(checkpoints[1])
                    cut = True
                    if a != "base":
                        if a == "fixed":
                            static += 16 * p + 8 * L
                        peak_cut = memory()
                        peak_total = max(peak_total, peak_cut)
                        commission_work.update(
                            original_ranking_entries=K,
                            alias_mask_tests=P,
                            excluded_original_ids=K - L,
                            cut_recorded_snapshot_values=K + (L if a == "fixed" else 0),
                        )
                        if a == "fixed":
                            commission_work.update(rank_calls=1, rank_entries=L)
                            for u in run.cut["released"]:
                                r = len(blocks[u].dates)
                                valid = int(blocks[u].counts.sum())
                                commission_work.update(
                                    archive_reread_blocks=1,
                                    archive_reread_rows=r,
                                    archive_reread_valid=valid,
                                    archive_reread_payload_bytes=36 * r,
                                    archive_released_bytes=36 * r,
                                )
                                r13.score_meter(
                                    commission_work, "residual", valid, L, A
                                )
                            arch = 0
                        if dynamic:
                            state = canonical((A,))
                w = flags["warm" if t < WARM else "scored"]
                n = len(b.dates)
                w.update(
                    issue_blocks=1,
                    issued_rows=n,
                    base_probability_reads=n,
                    validated_input_signs=27 * n,
                    pending_rows_enqueued=n,
                )
                incoming = 0
                served = ()
                if t < WARM and a != "base":
                    incoming = 35 * n
                if t >= WARM:
                    if dynamic:
                        info = gate.steps[t - WARM]
                        assert state == info["before"]
                        rank = info["rank"]
                        if rank is not None:
                            assert rank["history"] == window
                            old = info["before"]
                            limit = (
                                1
                                if a == "mutable_one" or a == "protected_two" and not A
                                else 2
                            )
                            movable = sum(
                                not (a == "protected_two" and e == A) for e in old
                            )
                            groups = movable + int(len(old) < limit)
                            valid = rank["valid"]
                            nstate = rank["n"]
                            w.update(
                                neighborhood_searches=1,
                                neighborhood_states=nstate,
                                neighborhood_state_valid_rows=nstate * valid,
                                window_reread_blocks=len(window),
                                window_reread_rows=sum(
                                    len(blocks[u].dates) for u in window
                                ),
                                window_reread_valid_rows=valid,
                                window_reread_bytes=window_bytes(),
                                historical_pair_products=P * valid,
                                historical_remainder_groups=groups,
                                historical_base_losses=valid * groups,
                                historical_offset_losses=4 * valid * groups,
                                historical_contraction_terms=2 * P * valid * groups,
                                group_candidates_computed=K * groups,
                            )
                        state = served = info["served"]
                        incoming = 35 * n
                        if a == "immediate" and state != info["before"]:
                            w["immediate_edits"] += 1
                        if info["new"] is not None:
                            w.update(
                                nominations=1,
                                trial_model_products=n * len(info["new"]),
                                shadow_rows=n,
                            )
                            incoming += 16 * n
                            core = info["core"]
                            if core in (info["before"], info["new"]):
                                w["cut_aliases"] += 1
                            else:
                                prefix = (
                                    "decision_cut_"
                                    if a in INCREMENTAL
                                    else "audit_cut_"
                                )
                                for k, num in zip(
                                    (
                                        "forecasts",
                                        "rows",
                                        "base_logit_rows",
                                        "term_products",
                                        "sigmoid_rows",
                                        "pending_bytes",
                                    ),
                                    (
                                        1,
                                        n,
                                        n,
                                        n * len(core),
                                        n * int(bool(core)),
                                        8 * n,
                                    ),
                                    strict=True,
                                ):
                                    w[prefix + k] += num
                                incoming += 8 * n
                        w["served_model_products"] += n * len(state)
                    elif a == "anchor":
                        served = canonical((A,))
                        w.update(
                            issued_anchor_term_rows=n * bool(A),
                            served_pair_products=n * bool(A),
                        )
                    elif a == "fixed":
                        served = canonical((A, run.fixed))
                        w.update(
                            anchor_issue_pair_products=n * bool(A),
                            issued_residual_term_rows=n * bool(run.fixed),
                            served_pair_products=n * bool(run.fixed),
                            issued_anchor_term_rows=n * bool(A),
                        )
                w.update(
                    served_nonempty_term_rows=n * len(served),
                    served_empty_rows=n * int(not served),
                    pending_payload_bytes_written=incoming,
                )
                queued[t] = (n, incoming)
                peak_queue = max(peak_queue, payload())
                peak_rows = max(peak_rows, sum(v[0] for v in queued.values()))
                peak_blocks = max(peak_blocks, len(queued))
                issued += 1
                accumulate_peak(("issue", t))
                if t == WARM - 1:
                    check(checkpoints[0])
                if t == WARM:
                    check(checkpoints[2])
            check(checkpoints[3])
            for t in range(N - gap, N):
                release(t, True)
            check(checkpoints[4])
            summary[c][a] = dict(
                searches=flags["scored"]["neighborhood_searches"],
                neighbor_state_evaluations=flags["scored"]["neighborhood_states"],
                valid_window_rereads=flags["scored"]["window_reread_valid_rows"],
                peak_numeric_bytes=peak_total,
                peak_pending_bytes=peak_queue,
                peak_window_bytes=peak_window,
                peak_warm_archive_bytes=peak_arc,
            )
        for label, step in zip(
            checkpoints,
            (
                (WARM - 1, "issue"),
                (WARM - gap, "release"),
                (WARM, "issue"),
                (N - 1, "issue"),
                (N - 1, "release"),
            ),
            strict=True,
        ):
            mix = official[label]["arms"]["mixture"]
            parts = [
                official[label]["arms"][a] for a in ("protected_two", "mutable_one")
            ]
            assert list(mix["components"].values()) == parts
            for phase in ("warm", "scored", "cut_work"):
                assert mix[phase] == {
                    k: parts[0][phase][k] + parts[1][phase][k] for k in parts[0][phase]
                }
            for k in (
                "static_array_bytes",
                "state_array_bytes",
                "pending_payload_bytes",
                "history_numeric_bytes",
                "entry_metadata_bytes",
                "residual_id_metadata_bytes",
                "commission_receipt_metadata_bytes",
                "snapshot_float_payload_bytes",
                "pending_rows",
            ):
                assert mix[k] == parts[0][k] + parts[1][k]
            for phase, name in (("warm", "mixture_warm"), ("scored", "mixture_scored")):
                count = parts[0][phase]["issued_rows"]
                n = parts[0][phase]["issue_blocks"]
                assert mix[name] == dict(
                    issue_blocks=n,
                    issued_rows=count,
                    mixture_additions=count,
                    mixture_multiplications=count,
                )
            ops = list(both_states["protected_two"])
            end = ops.index((step[1], step[0])) + 1
            peak = max(
                both_states["protected_two"][op] + both_states["mutable_one"][op]
                for op in ops[:end]
            )
            assert peak == mix["peak_state_array_bytes"], (
                label,
                peak,
                mix["peak_state_array_bytes"],
            )
        summary[c]["mixture"] = dict(
            independent_branches=2,
            checked_state_snapshots=5,
            combination_rows=sum(len(b.dates) for b in blocks),
        )
    return summary


def frozen_review(a, obs, e, anchor):
    s, k, t = e["old"], e["core"], e["target"]
    removed = next(iter(set(s) - set(t)), None)
    added = next(iter(set(t) - set(s)), None)
    replacement = bool(removed and added)
    action = "replace" if replacement else "delete" if removed else "insert"
    decision = dict(challenger="T", fallback="K", retain="S")[e["decision"]]
    inc = replacement and a in INCREMENTAL
    cause = (
        "no_valid"
        if not e["valid"]
        else "retain"
        if decision == "S"
        else "fallback"
        if decision == "K"
        else "incremental"
        if inc
        else "joint"
        if replacement
        else "direct"
    )
    subset(
        obs,
        dict(
            block_id=e["origin"],
            incumbent_state=list(s),
            cut_state=list(k),
            challenger_state=list(t),
            valid_count=e["valid"],
            terminal=e["terminal"],
            qualified=e["qualified"],
            installed=e["installed"],
            effective_issue_id=e["effective"],
            anchor_id=anchor,
            decision_branch=decision,
            cause=cause,
            decision_state=list(e["selected"]),
            result_state=list(e["selected"] if e["installed"] else s),
            installed_state=list(e["selected"]) if e["installed"] else None,
            removed_id=removed,
            added_id=added,
            same_pair=bool(replacement and pair(removed) == pair(added)),
            proposed_action=action,
            action=("delete" if decision == "K" else action)
            if e["installed"]
            else None,
        ),
    )
    for field, ref in (
        ("incumbent_loss", "inc_loss"),
        ("cut_loss", "cut_loss"),
        ("challenger_loss", "new_loss"),
        ("gain", "joint"),
        ("gain_st", "joint"),
        ("gain_sk", "removal"),
        ("gain_kt", "addition"),
        ("threshold", "threshold"),
    ):
        close(obs[field], e[ref], 2e-8)
    for field, v in (
        ("incremental_threshold", LOG10 if inc else None),
        ("fallback_threshold", LOG20 if inc and a == "separate" else None),
    ):
        if v is None:
            assert obs[field] is None
        else:
            close(obs[field], v)


def source_ledgers(directory, src):
    doc = json.loads((HERE / "source/coverage.json").read_bytes())
    ref = src.receipt
    subset(doc["transport"], ref["transport"])
    periods = defaultdict(lambda: defaultdict(Counter))
    for month, d in ref["detailed"].items():
        for group, vals in d.items():
            for phase in (
                month,
                month[:4],
                "warm" if month[:4] < "2023" else "deployment",
            ):
                periods[phase][group].update(vals)
    for scope in ("months", "years", "phases"):
        for name, sub in doc[scope].items():
            ref_period = periods[name]
            for group, table in sub.items():
                c = ref_period[group]
                assert set(c) <= set(table) and all(
                    v == c[k] for k, v in table.items()
                ), (name, group, c, table)
    with gzip.open(HERE / "source/direction_runs.csv.gz", "rt", newline="") as f:

        def order(r):
            return (r["phase"], r["direction"], r["status"], r["start"])

        assert sorted(csv.DictReader(f), key=order) == sorted(ref["runs"], key=order)
    for k in ("sample", "reasons"):
        assert ref[k + "_sha256"]["all"] == doc[k + "_sha256"]
        assert {s: ref[k + "_sha256"][s] for s in ("warm", "deployment")} == doc[
            "phase_" + k + "_sha256"
        ]
    for phase, rows in ref["by_direction"].items():
        actual = doc["phases"][phase]
        met = ref["physical_hours"][phase]
        assert (
            met["both_settled"] == actual["hours"]["both_valid"]
            and met["one_missing"]
            == actual["hours"]["north_only"] + actual["hours"]["south_only"]
        )
        assert met["both_missing"] == actual["hours"]["both_missing"]
        for d, s in rows.items():
            for key in ("positive", "intended", "settled", "missing"):
                assert actual[d][key] == s[key]
            assert actual[d]["explicit_zero"] == s["explicit_bicycle_zero"]
    with gzip.open(directory / "bounds_inputs.csv.gz", "rt", newline="") as f:
        reader = csv.DictReader(f)
        n = 0
        for b in src.blocks[WARM:]:
            for dt, d, y, reason in zip(
                b.dates, b.direction, b.outcome, b.reasons, strict=True
            ):
                subset(
                    next(reader),
                    dict(
                        timestamp=dt.isoformat(),
                        direction=d,
                        y="" if y < 0 else str(y),
                        reason=reason,
                    ),
                )
                n += 1
        assert next(reader, None) is None
    return dict(
        source_rows=ref["rows"],
        canonical_fields=ref["headers"],
        raw_sha256=ref["raw_sha256"],
        transport=ref["transport"],
        checked_status_runs=len(ref["runs"]),
        scored_masks=n,
        sample_sha256=ref["sample_sha256"],
        reason_sha256=ref["reasons_sha256"],
        coverage=ref["coverage"],
        direction=ref["by_direction"],
        physical_hours=ref["physical_hours"],
    )


def reconcile_group(reported, y, p):
    summary = r13.period_metrics(y, p)
    keys = reported["comparisons"]
    assert len(keys) == 78 and len({frozenset(k.split("_minus_")) for k in keys}) == 78
    summary["comparisons"] = {k: summary["comparisons"][k] for k in keys}
    for key, entry in summary["comparisons"].items():
        a, b = key.split("_minus_")
        entry["materially_changed_valid"] = int(
            np.sum((abs(p[a] - p[b]) > 1e-12) & (y >= 0))
        )
    r13.compare_numbers(reported, summary)
    u, v = p["separate"], p["joint"]
    d0 = np.log1p(-v) - np.log1p(-u)
    d1 = np.log(v) - np.log(u)
    m = y < 0
    accepted = math.fsum(np.where(y[~m] == 0, d0[~m], d1[~m]))
    lo = math.fsum(np.minimum(d0[m], d1[m])) + accepted
    hi = math.fsum(np.maximum(d0[m], d1[m])) + accepted
    b = reported["primary_bounds"]
    close(b["accepted_only_nats"], accepted, 1e-8)
    for key, val in (("lower", lo), ("upper", hi)):
        close(b["free"][key + "_nats"], val, 1e-8)
        close(b["free"][key + "_nats_per_1000_intended"], 1000 * val / len(y), 1e-8)
    return dict(
        accepted_nats=accepted,
        lower_nats=lo,
        upper_nats=hi,
        settled=int((~m).sum()),
        missing=int(m.sum()),
    )


def check_results(directory, src, runs, paths):
    doc = json.loads((directory / "results.json").read_bytes())
    aggregate = {}
    for name, digest in doc["input_sha256"].items():
        assert sha(directory / name) == digest
    for clock, run in runs.items():
        report = doc["clocks"][clock]
        cnt = 0

        def reconcile(group, indices, direction=None):
            nonlocal cnt
            ids = list(indices)
            y = np.concatenate([src.blocks[i].outcome for i in ids])
            p = {a: np.concatenate([paths[clock][i][a] for i in ids]) for a in LABELS}
            if direction is not None:
                sel = slice(int(direction == "south"), None, 2)
                y = y[sel]
                p = {a: v[sel] for a, v in p.items()}
            cnt += 1
            return reconcile_group(group, y, p)

        ix = range(WARM, len(src.blocks))
        total = reconcile(report["all"], ix)
        groups = {
            "direction": [],
            "month": [],
            "year": [],
            "direction_month": [],
            "direction_year": [],
        }
        for dr in ("north", "south"):
            groups["direction"].append(reconcile(report["directions"][dr], ix, dr))
        for yr, ids in itertools.groupby(ix, lambda i: r12.name(src.blocks[i].mid)[:4]):
            ts = list(ids)
            groups["year"].append(reconcile(report["years"][yr], ts))
            for dr in ("north", "south"):
                groups["direction_year"].append(
                    reconcile(report["years_by_direction"][yr][dr], ts, dr)
                )
        for t in ix:
            month = r12.name(src.blocks[t].mid)
            groups["month"].append(reconcile(report["months"][month], [t]))
            for dr in ("north", "south"):
                groups["direction_month"].append(
                    reconcile(report["months_by_direction"][month][dr], [t], dr)
                )
        for rows in groups.values():
            for key, val in total.items():
                close(math.fsum(r[key] for r in rows), val, 1e-8)
        losses = {
            a: math.fsum(
                table_loss(run.forecasts[t][a], src.blocks[t].counts) for t in ix
            )
            for a in LABELS
        }
        for a, loss in losses.items():
            close(report["all"]["arms"][a]["loss_nats"], loss, 1e-8)
        aggregate[clock] = dict(
            primary=total,
            periods=cnt,
            directional_primary=groups["direction"],
            comparisons_per_period=78,
            arm_loss_nats=losses,
        )
    return doc, aggregate


def bounds_witness(directory, doc, src, paths):
    target = directory / "bounds_witness.csv.gz"
    assert sha(target) == doc["bounds_witness"]["sha256"]
    n = 0
    with gzip.open(target, "rt", newline="") as f:
        reader = csv.DictReader(f)
        for c in CLOCKS:
            for t, b in enumerate(src.blocks[WARM:], WARM):
                u, v = paths[c][t]["separate"], paths[c][t]["joint"]
                deltas = np.column_stack(
                    (np.log1p(-v) - np.log1p(-u), np.log(v) - np.log(u))
                )
                for j in np.flatnonzero(b.outcome < 0):
                    row = next(reader)
                    n += 1
                    subset(
                        row,
                        dict(
                            clock=c,
                            month=r12.name(b.mid),
                            timestamp=b.dates[j].isoformat(),
                            direction=b.direction[j],
                            reason=b.reasons[j],
                        ),
                    )
                    for k, x in (
                        ("p_separate", u[j]),
                        ("p_joint", v[j]),
                        ("delta_if_y0", deltas[j, 0]),
                        ("delta_if_y1", deltas[j, 1]),
                    ):
                        close(float(row[k]), x, 1e-14)
                    for name, idx in (
                        ("min", int(np.argmin(deltas[j]))),
                        ("max", int(np.argmax(deltas[j]))),
                    ):
                        assert int(row["free_" + name + "_label"]) == idx
                        close(
                            float(row["free_" + name + "_delta"]), deltas[j, idx], 1e-14
                        )
        assert next(reader, None) is None
    assert doc["bounds_witness"]["rows"] == n
    return dict(
        missing_direction_hour_clock_rows=n,
        endpoint_witnesses=2 * n,
        sha256=sha(target),
    )


def effect(run, blocks, start, stop, before, after):
    loss = []
    counts = Counter()
    first = None
    directions = defaultdict(list)
    for t in range(start, stop):
        m = run.months[t]
        b = blocks[t]
        p = predictions(m, after)[b.cells]
        q = predictions(m, before)[b.cells]
        valid = b.outcome >= 0
        d = np.where(b.outcome == 1, np.log(q) - np.log(p), np.log1p(-q) - np.log1p(-p))
        loss.append(math.fsum(d[valid]))
        for j, dr in enumerate(("north", "south")):
            directions[dr].append(math.fsum(d[j::2][valid[j::2]]))
        material = (abs(p - q) > 1e-12) & valid
        counts.update(
            intended=len(valid),
            valid=int(valid.sum()),
            missing=int((~valid).sum()),
            materially_changed_valid=int(material.sum()),
        )
        if first is None and np.any(material):
            i = int(np.flatnonzero(material)[0])
            first = dict(timestamp=b.dates[i].isoformat(), direction=b.direction[i])
    value = math.fsum(loss)
    dr = {k: math.fsum(v) for k, v in directions.items()}
    close(value, sum(dr.values()), 1e-8)
    return dict(
        **counts, new_minus_old_nats=value, by_direction=dr, first_changed_valid=first
    )


def issued_arithmetic(m, b, state):
    if not state:
        return m.base[b.cells]
    e = np.log(m.base) - np.log1p(-m.base)
    for k in state:
        e += 0.5 * m.half_units[:, k]
    exp = np.exp(-np.abs(e))
    return np.where(e >= 0, 1 / (1 + exp), exp / (1 + exp))[b.cells]


def attribution(doc, src, runs):
    both = {}
    for c, run in runs.items():
        report = doc["clocks"][c]["attribution"]
        sums = {}
        by_arm = {}
        for a, learner in run.arms.items():
            actual = report["by_arm"][a]
            checks = []
            assert len(actual["installations"]) == len(learner.changes) and len(
                actual["reviews"]
            ) == len(learner.events)
            for e, obs in zip(learner.events, actual["reviews"], strict=True):
                frozen_review(a, obs, e, run.anchor)
                for key, ref in (
                    ("gain_recomputed_nats", "joint"),
                    ("removal_gain_recomputed_nats", "removal"),
                    ("incremental_gain_recomputed_nats", "addition"),
                ):
                    close(obs[key], e[ref], 1.0e-8)
                repl = e["old"] != e["core"] and e["target"] != e["core"]
                subset(
                    obs,
                    dict(
                        replacement=repl,
                        added_term_passed_ln10=bool(
                            repl and e["valid"] and e["addition"] >= LOG10
                        ),
                        terminal_qualification_without_exposure=e["qualified"]
                        and e["terminal"],
                    ),
                )
            for e, obs, end in zip(
                learner.changes,
                actual["installations"],
                [*[x["at"] for x in learner.changes[1:]], len(src.blocks)][
                    : len(learner.changes)
                ],
                strict=True,
            ):
                t = e["at"]
                subset(
                    obs,
                    dict(
                        effective_issue_id=t,
                        incumbent_state=list(e["old"]),
                        effective_state=list(e["new"]),
                    ),
                )
                subset(obs, r14.describe_edit(e["old"], e["new"], run.anchor))
                intervals = {}
                for key, stop in (
                    ("until_next_change", end),
                    ("through_horizon", len(src.blocks)),
                ):
                    actual_effect = obs[key]
                    v = effect(run, src.blocks, t, stop, e["old"], e["new"])
                    subset(
                        actual_effect,
                        {
                            k: v[k]
                            for k in (
                                "intended",
                                "valid",
                                "missing",
                                "materially_changed_valid",
                            )
                        },
                    )
                    close(
                        actual_effect["new_minus_old_nats"],
                        v["new_minus_old_nats"],
                        1e-8,
                    )
                    subset(
                        actual_effect,
                        {
                            "first_materially_changed_valid_unit": v[
                                "first_changed_valid"
                            ]
                        },
                    )
                    # Preserve the originally issued sigmoid operation order specifically for bitwise ties.
                    cases = [
                        (
                            i,
                            src.blocks[i],
                            issued_arithmetic(run.months[i], src.blocks[i], e["new"]),
                            issued_arithmetic(run.months[i], src.blocks[i], e["old"]),
                        )
                        for i in range(t, stop)
                    ]
                    r13.checked_effect(actual_effect, cases)
                    intervals[key] = v
                checks.append(
                    dict(
                        block=t,
                        from_state=e["old"],
                        to_state=e["new"],
                        branch=e["qualified"],
                        **intervals,
                    )
                )
            for tr, row in zip(learner.steps, actual["timeline"], strict=True):
                subset(
                    row,
                    dict(
                        block=tr["t"],
                        served_state=list(tr["served"]),
                        active_terms=len(tr["served"]),
                        installed=any(e["at"] == tr["t"] for e in learner.changes),
                    ),
                )
            sums[a] = math.fsum(
                x["through_horizon"]["new_minus_old_nats"] for x in checks
            )
            close(sums[a], actual["suffix_nats_vs_anchor"], 1e-8)
            close(sums[a], actual["observed_nats_vs_anchor"], 1e-8)
            events = learner.events
            proposed_replacements = [
                r for r in events if r["old"] != r["core"] and r["target"] != r["core"]
            ]
            summary = dict(
                scored_issues=len(learner.steps),
                reviews=len(events),
                installations=len(checks),
                qualified=sum(r["qualified"] for r in events),
                terminal_reviews=sum(r["terminal"] for r in events),
                terminal_qualified_uninstalled=sum(
                    r["terminal"] and r["qualified"] for r in events
                ),
                zero_valid_reviews=sum(r["valid"] == 0 for r in events),
                replacement_reviews=len(proposed_replacements),
                fallback_installations=sum(
                    r["decision"] == "fallback" and r["installed"] for r in events
                ),
                incremental_installations=sum(
                    a in INCREMENTAL
                    and r["decision"] == "challenger"
                    and r["installed"]
                    for r in proposed_replacements
                ),
                rejected_new_terms=sum(
                    r["decision"] != "challenger" for r in proposed_replacements
                ),
                proposed_replacement_weak_new_term=sum(
                    bool(r["valid"]) and r["addition"] < LOG10
                    for r in proposed_replacements
                ),
            )
            subset(actual["summary"], summary)
            by_arm[a] = dict(
                branches=Counter(e["decision"] for e in learner.events),
                terminal_qualified_uninstalled=sum(
                    int(e["qualified"] and e["terminal"]) for e in learner.events
                ),
                installed=checks,
            )
        delta = sums["separate"] - sums["joint"]
        close(delta, report["primary_identity"]["suffix_contribution_nats"], 1e-8)
        close(
            delta,
            doc["clocks"][c]["all"]["comparisons"]["separate_minus_joint"][
                "paired_nats"
            ],
            1e-8,
        )
        both[c] = dict(suffix_identity_nats=delta, details=by_arm)
    return both


def validate(directory):
    assert synthetic() and mask_fixture()
    execution, custody = locks(directory)
    blocks, src_doc = raw_source()
    src = SimpleNamespace(blocks=blocks, receipt=src_doc)
    source = source_ledgers(directory, src)
    check_domain(directory)
    histories = {}
    runs = {}
    for c, gap in CLOCKS.items():
        months, histories[c] = calendar(blocks, gap)
        runs[c] = replay(months, gap)
    paths, stats, hashes = panel_ledger(directory, src, runs)
    cuts = commission(directory, src, runs)
    searches = neighbor_ledger(directory, runs)
    fingerprints = issue_ledger(directory, src, runs, histories, hashes, execution)
    doc, loss = check_results(directory, src, runs, paths)
    witness = bounds_witness(directory, doc, src, paths)
    edits = attribution(doc, src, runs)
    work = json.loads((directory / "work.json").read_bytes())
    return dict(
        status="passed",
        verifier_sha256=sha(Path(__file__)),
        previous_independent_sha256=sha(PREVIOUS),
        method="Independently parsed City raw fields and enumerated physical time in UTC. Directional integer-cell counts preserve the original monthly q. Nine logit shifts per cell give all legal state losses. Each policy issues S, K and T independently for first-release decisions. Ledger cross-checks use the original floats for exact alert and tie counts.",
        custody=custody,
        source=source,
        domain=dict(cells=144, features=27, pairs=95, entries=381),
        cut=cuts,
        forecasts=stats,
        search=searches,
        fingerprints=fingerprints,
        outcomes=loss,
        endpoint_witnesses=witness,
        decisions=edits,
        structural_costs=edit_accounting(work, src, runs),
        calendar_costs=calendar_resources(directory, work, blocks, paths),
        native_resources=recorded_costs(directory, src, execution),
    )


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--directory", type=Path, default=HERE)
    args.add_argument("--output", type=Path)
    args.add_argument("--fixtures-only", action="store_true")
    opt = args.parse_args()
    if not __debug__:
        raise RuntimeError("Python assertions must be enabled")
    out = (
        dict(
            synthetic_model=synthetic(),
            synthetic_masks_and_shared_bounds=mask_fixture(),
        )
        if opt.fixtures_only
        else validate(opt.directory)
    )
    text = json.dumps(out, indent=2, allow_nan=False) + "\n"
    if opt.output:
        opt.output.write_text(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
