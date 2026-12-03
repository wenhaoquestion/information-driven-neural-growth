"""Independent release-clock, one-edit search, and partial-identification audit.

From the project root, run .venv/bin/python -B
research/growth_coordination_20261120/round_14/evaluation/verify.py [--output PATH].
Use --fixtures-only for a data-free check.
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

import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
ROOT = HERE.parents[3]
PREVIOUS = ROUND.parent / "round_13/evaluation/verify.py"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


assert (
    sha(PREVIOUS) == "a2dcb46733d803b570108debecf585d38568c0e2b3236b5a93a921daad5fd003"
)
spec = importlib.util.spec_from_file_location("r14_prior_independent", PREVIOUS)
r13 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r13
spec.loader.exec_module(r13)
r12 = r13.prior
close, subset = r13.close, r13.subset
PAIRS = tuple(r13.PAIRS)
K = 1 + 4 * len(PAIRS)
LABELS = (
    "mutable_two",
    "protected_two",
    "mutable_one",
    "immediate",
    "fixed",
    "anchor",
    "base",
    "mixture",
    "quarter",
    "cell72",
)
GATES = ("mutable_two", "protected_two", "mutable_one")
CLOCKS = {"delayed": 2, "prompt": 1}
WARM = 96
SCORE = 12


def pair(entry):
    return (entry - 1) // 4


def canonical(entries):
    return tuple(sorted(e for e in entries if e))


@lru_cache(maxsize=512)
def neighborhood(model, anchor, kind, k):
    """Build every one-edit neighbor explicitly. Deduplication preserves equal-feature IDs."""
    two = kind in ("mutable_two", "immediate", "protected_two")
    protected = kind == "protected_two"
    capacity = 2 if two and (not protected or anchor) else 1
    if protected and anchor:
        assert anchor in model
    assert (
        model == canonical(model)
        and len(model) <= capacity
        and len({pair(x) for x in model}) == len(model)
    )
    states = {model}
    survivors = [
        tuple(v for v in model if v != old)
        for old in model
        if not (protected and old == anchor)
    ]
    states.update(survivors)
    # A replacement is deletion followed by one nonempty insertion; the unchanged state is present.
    for remainder in [*survivors, *([model] if len(model) < capacity else [])]:
        occupied = {pair(e) for e in remainder}
        for entry in range(1, k):
            if pair(entry) not in occupied:
                states.add(canonical((*remainder, entry)))
    return tuple(sorted(states, key=lambda t: (len(t), t)))


@dataclass
class Strata:
    block: int
    mid: int
    base: np.ndarray
    signs: np.ndarray
    half_units: np.ndarray
    loss_by_shift: np.ndarray
    counts: np.ndarray


def compile_month(month, pairs):
    q = month.base
    counts = month.counts
    eta = np.log(q) - np.log1p(-q)
    shifted = eta[:, None] + np.arange(-4, 5) * 0.5
    # n0/n1 and the original 72 issued probabilities are sufficient for all states,
    # including two terms on different pairs whose signed values happen to coincide.
    tab = counts[:, 0, None] * np.logaddexp(0.0, shifted) + counts[
        :, 1, None
    ] * np.logaddexp(0.0, -shifted)
    if pairs:
        i, j = np.asarray(pairs).T
        products = month.signs[:, i] * month.signs[:, j]
        delta = (products[:, :, None] * np.array([-2, -1, 1, 2], np.int8)).reshape(
            (len(q), -1)
        )
    else:
        delta = np.zeros((len(q), 0), np.int8)
    half = np.column_stack((np.zeros(len(q), np.int8), delta))
    return Strata(month.t, month.mid, q, month.signs, half, tab, counts)


def predictions(m, state):
    if not state:
        return m.base
    units = m.half_units[:, state].sum(axis=1)
    return m.base / (m.base + (1 - m.base) * np.exp(-units * 0.5))


def losses_for_states(month, states):
    if not states:
        return np.array([])
    ids = np.zeros((len(states), 2), int)
    for i, s in enumerate(states):
        ids[i, : len(s)] = s
    indices = 4 + month.half_units[:, ids[:, 0]] + month.half_units[:, ids[:, 1]]
    return np.take_along_axis(month.loss_by_shift, indices, axis=1).sum(axis=0)


def ordered_choice(states, losses, incumbent):
    values = np.round(losses, 10)
    where = int(np.argmin(values))
    inc = states.index(incumbent)
    # States are presorted by cardinality and original IDs. Strict rounded comparison
    # can preserve a larger state even when a simpler state is the tie winner.
    return (
        states[where],
        bool(values[where] < values[inc]),
        float(losses[inc]),
        float(losses[where]),
        int(np.sum(values == values[where])),
    )


class Search:
    def __init__(self, anchor, kind, k):
        self.anchor = anchor
        self.kind = kind
        self.k = k
        self.state = canonical([anchor])
        self.pending = None
        self.trace = []
        self.installs = []
        self.reviews = []

    def issue(self, month, history):
        before = self.state
        candidate = None
        rank = None
        if self.pending is None:
            states = neighborhood(before, self.anchor, self.kind, self.k)
            score = np.zeros(len(states))
            for m in history:
                score += losses_for_states(m, states)
            best, strict, base, winner, ties = ordered_choice(states, score, before)
            hist = [m.block for m in history]
            rank = dict(
                choice=best,
                strict=strict,
                inc_loss=base,
                best_loss=winner,
                ties=ties,
                count=len(states),
                history=hist,
                eligible_rows=sum(int(m.counts.sum()) for m in history),
            )
            if strict:
                if self.kind == "immediate":
                    self.state = best
                    self.installs.append(
                        dict(at=month.block, source=month.block, old=before, new=best)
                    )
                else:
                    candidate = best
                    self.pending = dict(
                        block=month.block,
                        old=before,
                        new=best,
                        p0=predictions(month, before).copy(),
                        p1=predictions(month, best).copy(),
                        rank=rank,
                    )
        self.trace.append(
            dict(
                t=month.block,
                before=before,
                after=self.state,
                candidate=candidate,
                rank=rank,
                pending=None if self.pending is None else self.pending["block"],
            )
        )
        return self.state, candidate

    def release(self, t, m, terminal):
        if self.pending is None or self.pending["block"] != m.block:
            return
        frozen = self.pending
        self.pending = None

        def loss(x):
            return math.fsum(
                -m.counts[:, 0] * np.log1p(-x) - m.counts[:, 1] * np.log(x)
            )

        inc = loss(frozen["p0"])
        cand = loss(frozen["p1"])
        n = int(m.counts.sum())
        gain = inc - cand
        qual = n > 0 and gain >= math.log(10.0)
        accepted = qual and not terminal
        event = dict(
            origin=m.block,
            effective=t if accepted else None,
            old=frozen["old"],
            new=frozen["new"],
            inc_loss=inc,
            new_loss=cand,
            gain=gain,
            valid=n,
            terminal=terminal,
            qualified=qual,
            installed=accepted,
        )
        self.reviews.append(event)
        if accepted:
            self.state = frozen["new"]
            self.installs.append(
                dict(at=t, source=m.block, old=frozen["old"], new=frozen["new"])
            )


@dataclass
class Replay:
    anchor: int
    fixed: int
    states: dict
    probability: list
    commission: dict
    months: list
    history: list


def replay(months, gap, cut, pairs=PAIRS):
    k = 1 + 4 * len(pairs)
    all_ids = np.arange(k)
    raw_score = np.zeros(k)
    states = {}
    outputs = []
    anchor = second = None
    cut_receipt = {}
    held = []
    hids = []
    strata = [compile_month(m, pairs) for m in months]
    for t, (m, s) in enumerate(zip(months, strata, strict=True)):
        due = t - gap
        if due >= 0:
            released = strata[due]
            for ctl in states.values():
                ctl.release(t, released, False)
            held = (*held[-3:], released)
            if t <= cut:
                table = r13.expert_table(months[due], pairs)
                r13.gain_update(raw_score, r13.monthly_losses(table, released.counts))
        if t == cut:
            anchor = r13.winner(raw_score, all_ids)
            legal = r13.domain(anchor, pairs)
            res = np.zeros(len(legal))
            for j in range(due + 1):
                original = months[j]
                table = r13.expert_table(original, pairs, anchor)
                r13.gain_update(res, r13.monthly_losses(table, original.counts))
            second = r13.winner(res, legal)
            for kind in (*GATES, "immediate"):
                states[kind] = Search(anchor, kind, k)
            cut_receipt = dict(
                anchor=anchor,
                second=second,
                raw=raw_score.copy(),
                res=res.copy(),
                legal=legal,
                arrived=list(range(due + 1)),
                pending=list(range(due + 1, t)),
            )
        probs = {"base": m.base, "quarter": m.quarter, "cell72": m.cells72}
        if t < cut:
            probs.update({a: m.base for a in LABELS if a not in probs})
        else:
            for kind, ctl in states.items():
                state, _ = ctl.issue(s, held)
                probs[kind] = predictions(s, state)
            probs["anchor"] = predictions(s, canonical((anchor,)))
            probs["fixed"] = predictions(s, canonical((anchor, second)))
            probs["mixture"] = 0.5 * (probs["protected_two"] + probs["mutable_one"])
        hids.append([m.block for m in held])
        outputs.append(probs)
    for j in range(len(months) - gap, len(months)):
        for ctl in states.values():
            ctl.release(j + gap, strata[j], True)
    return Replay(anchor, second, states, outputs, cut_receipt, strata, hids)


def paired_bounds(p, q, y, bracket):
    # Every accepted label and common completion is shared by both policies.
    neg = np.log1p(-q) - np.log1p(-p)
    pos = np.log(q) - np.log(p)
    known = y >= 0
    unseen = ~known

    def endpoints(mask):
        zeros = mask == 0
        ones = mask == 1
        free = mask < 0
        fixed = math.fsum(neg[zeros]) + math.fsum(pos[ones])
        lo = fixed + math.fsum(np.minimum(neg[free], pos[free]))
        hi = fixed + math.fsum(np.maximum(neg[free], pos[free]))
        width = math.fsum(abs(neg[free] - pos[free]))
        close(hi - lo, width, 1e-8)
        for take_one, value in ((pos < neg, lo), (pos > neg, hi)):
            labels = np.where(free, take_one, ones)
            assert np.array_equal(labels[~free], ones[~free])
            close(math.fsum(np.where(labels, pos, neg)), value, 1e-8)
        return [lo, hi]

    observed = math.fsum(np.where(y[known] == 1, pos[known], neg[known]))
    assert not np.any((bracket >= 0) & known & (y != bracket))
    alt = np.where(known, y, bracket)
    a = endpoints(y)
    b = endpoints(alt)
    assert a[0] <= b[0] + 1e-9 and b[1] <= a[1] + 1e-9
    return dict(
        settled_nats=observed,
        unrestricted=a,
        bracketed=b,
        missing=int(unseen.sum()),
        bracket_negative=int(np.sum(unseen & (alt == 0))),
        bracket_positive=int(np.sum(unseen & (alt == 1))),
        free_under_bracket=int(np.sum(alt < 0)),
    )


def fixtures():
    pairs = ((0, 1), (2, 3))
    k = 9
    assert (2,) in neighborhood((1,), 1, "mutable_one", k)
    assert (2,) not in neighborhood((1,), 1, "protected_two", k)
    assert (1, 5) in neighborhood((1,), 1, "protected_two", k)
    assert all(len(s) <= 1 for s in neighborhood((1,), 0, "protected_two", k))
    # Three all-missing hours can force both fixed labels under the bracket
    # and leave a third free. Enumerate every freely assignable completion.
    p = np.array([0.2, 0.6, 0.8])
    q = np.array([0.6, 0.2, 0.9])
    y = np.full(3, -1)
    b = np.array([0, 1, -1])
    bounds = paired_bounds(p, q, y, b)
    for field, allowed in (
        ("unrestricted", list(itertools.product([0, 1], repeat=3))),
        ("bracketed", [(0, 1, 0), (0, 1, 1)]),
    ):
        direct = [
            sum(
                math.log((q[i] if value else 1 - q[i]) / (p[i] if value else 1 - p[i]))
                for i, value in enumerate(labels)
            )
            for labels in allowed
        ]
        np.testing.assert_allclose(
            bounds[field], [min(direct), max(direct)], atol=1e-15, rtol=0
        )
    states = ((), (1,), (5,), (1, 5))
    best, strict, *_ = ordered_choice(
        states, np.array([5.0, 5.0 - 1e-12, 5.0 + 1e-12, 5.0]), (1, 5)
    )
    assert best == () and not strict
    best, strict, *_ = ordered_choice(states, np.array([5.0, 4.9, 4.9, 4.9]), (1, 5))
    assert best == (1,) and not strict
    best, strict, *_ = ordered_choice(
        states, np.array([5.0, 4.9 - 4e-10, 4.9, 4.9]), (1, 5)
    )
    assert best == (1,) and strict
    z = 2 * np.array(list(itertools.product([0, 1], repeat=4)), np.int8) - 1
    q = 0.46 + 0.07 * z[:, 0]
    ab = z[:, 0] * z[:, 1]
    cd = z[:, 2] * z[:, 3]
    months = []
    for t in range(18):
        eta = 2 * ab if t < 5 else 2 * ab - 2 * cd if t < 10 else -2 * cd
        pos = np.rint(35 / (1 + np.exp(-eta))).astype(int)
        cnt = np.column_stack((35 - pos, pos))
        if t in (4, 8):
            cnt *= 0
        months.append(r13.Month(t, t, q, q, q, z, cnt))
    for gap in (1, 2):
        rec = replay(months, gap, 6, pairs)
        assert rec.anchor == 4 and rec.history[6] == list(range(6 - gap - 3, 7 - gap))
        assert any(
            4 in s["rank"]["history"]
            for s in rec.states["mutable_two"].trace
            if s["rank"]
        )
        for t, prob in enumerate(rec.probability):
            assert np.array_equal(
                prob["mixture"], 0.5 * (prob["protected_two"] + prob["mutable_one"])
            )
        assert rec.states["mutable_two"].installs and rec.states["mutable_one"].installs
        for ctl in rec.states.values():
            for event in ctl.reviews:
                assert (
                    not event["installed"]
                    or event["effective"] == event["origin"] + gap
                )
        for month in rec.months:
            states = neighborhood((4,), 4, "mutable_two", k)
            lev = losses_for_states(month, states)
            for i, state in enumerate(states):
                if state:
                    q1 = predictions(month, state)
                else:
                    q1 = month.base
                cost = math.fsum(
                    -month.counts[:, 0] * np.log1p(-q1)
                    - month.counts[:, 1] * np.log(q1)
                )
                close(lev[i], cost, 2e-12)
    return True


@dataclass
class Source:
    blocks: list
    bracket: list
    reasons: list
    receipt: dict


def original_observations(folder, start, end):
    receipt = json.loads((folder / "source_receipt.json").read_bytes())
    path = folder / receipt["preserved_file"]
    assert sha(path) == receipt["gzip_sha256"]
    raw = gzip.decompress(path.read_bytes())
    assert hashlib.sha256(raw).hexdigest() == receipt["raw_response_sha256"]
    assert len(raw) == receipt["raw_response_bytes"]
    rr = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    assert next(rr) == ["date", "spokane_st_bridge_total", "east", "west"]
    source = defaultdict(set)
    mixed = set()
    count = 0
    for row in rr:
        count += 1
        assert len(row) == 4
        t = datetime.fromisoformat(row[0])
        assert t.tzinfo is None and start <= t.year < end
        hour = t.replace(minute=0, second=0, microsecond=0)
        if t != hour:
            mixed.add(hour)
        else:
            source[hour].add(tuple(row[1:]))
    assert 0 < count < 100000
    return (
        source,
        mixed,
        dict(
            raw_sha256=receipt["raw_response_sha256"],
            gzip_sha256=receipt["gzip_sha256"],
            rows=count,
            mixed_wall_hours=len(mixed),
        ),
    )


def classify_options(values, mixed):
    if mixed:
        return -1, -1, "unsupported_resolution", None
    if not values:
        return -1, -1, "absent", None
    if len(values) != 1:
        return -1, -1, "conflict", None
    total, left, right = map(r12.integer, next(iter(values)))
    if total is None:
        return -1, -1, "invalid_total", None
    if left is not None and right is not None and left + right != total:
        values = (int(total >= 50), int(left + right >= 50))
        return (
            -1,
            values[0] if values[0] == values[1] else -1,
            "side_mismatch",
            (total, left + right),
        )
    label = int(total >= 50)
    return label, label, "accepted", None


def data(*, warm_only=False):
    start = 2017
    end = 2025 if warm_only else 2026
    archived = ROUND.parent / "round_13/evaluation/source"
    sources = [original_observations(archived, 2017, 2025)]
    if not warm_only:
        sources.append(original_observations(HERE / "source", 2025, 2026))
    assert (
        sources[0][2]["raw_sha256"]
        == "3f61336f4e95dacf7433623393b28724c9a7c85876d53c405e08900131fdf725"
    )
    zone = r12.SEATTLE
    first = datetime(start, 1, 1, tzinfo=zone).astimezone(timezone.utc)
    last = datetime(end, 1, 1, tzinfo=zone).astimezone(timezone.utc)
    wall_clock = defaultdict(list)
    H = r12.HOUR
    for h in range((last - first) // H):
        t = (first + h * H).astimezone(zone)
        wall_clock[t.replace(tzinfo=None)].append(t)
    digest = {v: hashlib.sha256() for v in ("all", "warm", "deployment")}
    bracket_digest = {v: hashlib.sha256() for v in digest}
    counts = defaultdict(Counter)
    monthly_stats = defaultdict(Counter)
    months = defaultdict(list)

    def update_hash(h, key, obj):
        line = (json.dumps(obj, separators=(",", ":")) + "\n").encode()
        h["all"].update(line)
        h[key].update(line)

    for wall, possible in sorted(wall_clock.items()):
        if len(possible) != 1:
            continue
        t = possible[0]
        i = int(t.year >= 2025)
        stage = "deployment" if i else "warm"
        rows, mixed, _ = sources[i]
        y, b, reason, pair = classify_options(rows.get(wall, set()), wall in mixed)
        mid = r12.month_id(t.year, t.month)
        c = 3 * t.hour + max(0, t.weekday() - 4)
        z = ((r12.signed_cells(t.month)[c] + 1) // 2).tolist()
        opts = [b] if b >= 0 else [0, 1]
        update_hash(digest, stage, [t.isoformat(), z, y if y >= 0 else None])
        update_hash(
            bracket_digest, stage, [t.isoformat(), y if y >= 0 else None, opts, reason]
        )
        v = counts[stage]
        v.update(
            intended=1, settled=int(y >= 0), positive=int(y == 1), missing=int(y < 0)
        )
        v["reason_" + reason] += 1
        if y < 0:
            v["missing_bracket_" + ("free" if b < 0 else str(b))] += 1
        month_counts = monthly_stats[r12.name(mid)]
        month_counts.update(
            intended=1, settled=int(y >= 0), unsettled=int(y < 0), positive=int(y == 1)
        )
        if y < 0:
            month_counts[reason] += 1
            month_counts[
                {
                    -1: "bracket_free_excluded",
                    0: "bracket_fixed_negative_excluded",
                    1: "bracket_fixed_positive_excluded",
                }[b]
            ] += 1
            if reason == "side_mismatch":
                month_counts[
                    {
                        -1: "mismatch_straddles",
                        0: "mismatch_both_below",
                        1: "mismatch_both_at_least_threshold",
                    }[b]
                ] += 1
        else:
            total, east, west = map(r12.integer, next(iter(rows[wall])))
            month_counts.update(
                total_zero=int(total == 0),
                east_zero=int(east == 0),
                west_zero=int(west == 0),
                east_unavailable=int(east is None),
                west_unavailable=int(west is None),
                east_zero_west_positive=int(east == 0 and (west or 0) > 0),
                west_zero_east_positive=int(west == 0 and (east or 0) > 0),
            )
        months[mid].append((t, c, y, b, reason, pair))
    blocks = []
    brackets = []
    reasons = []
    for mid, group in sorted(months.items()):
        dates, cells, labels, allowed, cause, readings = zip(*group, strict=True)
        c = np.asarray(cells)
        y = np.asarray(labels)
        freq = np.column_stack([np.bincount(c[y == v], minlength=72) for v in (0, 1)])
        blocks.append(r12.Block(mid, list(dates), c, y, freq))
        brackets.append(np.asarray(allowed))
        reasons.append((cause, readings))
    fingerprint = {k: v.hexdigest() for k, v in digest.items()}
    assert (
        fingerprint["warm"]
        == "ebe1e96dda53a7fa808d3b0e1fe80c23406694b228855e7a9b09c2a0c9cf6fca"
    )
    assert counts["warm"]["intended"] == 70112
    if not warm_only:
        assert counts["deployment"]["intended"] == 8758
    return Source(
        blocks,
        brackets,
        reasons,
        dict(
            editions=[a[2] for a in sources],
            coverage=dict(counts),
            months=dict(monthly_stats),
            sample_sha256=fingerprint,
            bracket_sha256={k: v.hexdigest() for k, v in bracket_digest.items()},
        ),
    )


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
                and int(rec["cell"]) == cell
                and (-1 if rec["y"] == "" else int(rec["y"])) == y
                for rec, stamp, cell, y in zip(
                    rows, block.dates, block.cells, block.outcome, strict=True
                )
            )
            for arm in LABELS:
                p[arm] = np.asarray([float(r["p_" + arm]) for r in rows])
                expected = run.probability[t][arm][block.cells]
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
            for arm in GATES:
                col = [r["shadow_" + arm] for r in rows]
                slot = run.states[arm]
                who = slot.trace[t - WARM]["candidate"] if t >= WARM else None
                if who is None:
                    assert col == [""] * len(rows)
                else:
                    native = np.array(col, dtype=float)
                    target = predictions(run.months[t], who)[block.cells]
                    delta = float(np.max(abs(native - target)))
                    assert delta < 2e-12, (clock, t, arm, who, delta)
                    h.update(native.astype(">f8").tobytes())
                    tested[arm] = max(tested[arm], delta)
                    counts["shadow"] += len(rows)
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


def source_ledgers(directory, source):
    coverage = json.loads((HERE / "source/coverage.json").read_bytes())
    assert coverage["sample_sha256"] == source.receipt["sample_sha256"]["all"]
    for name, meter in source.receipt["months"].items():
        actual = coverage["months"][name]
        for key, val in meter.items():
            assert actual.get(key, 0) == val, (name, key, val, actual.get(key))
    assert source.receipt["bracket_sha256"]["all"] == coverage["bracket_sha256"]
    for s in ("warm", "deployment"):
        assert (
            coverage["phase_bracket_sha256"][s] == source.receipt["bracket_sha256"][s]
        )
        assert coverage["phase_sample_sha256"][s] == source.receipt["sample_sha256"][s]
        exp = source.receipt["coverage"][s]
        for key in ("intended", "settled", "positive"):
            assert coverage["phases"][s].get(key, 0) == exp[key]
    path = directory / "bounds_inputs.csv.gz"
    j = 0
    with gzip.open(path, "rt", newline="") as f:
        rows = csv.DictReader(f)
        for t, b in enumerate(source.blocks[WARM:], WARM):
            causes, _ = source.reasons[t]
            for stamp, y, a, reason in zip(
                b.dates, b.outcome, source.bracket[t], causes, strict=True
            ):
                rec = next(rows)
                j += 1
                assert rec["timestamp"] == stamp.isoformat() and rec["labels"] == (
                    "01" if a < 0 else str(a)
                )
                assert (
                    rec["reason"] == reason
                    and (-1 if rec["y"] == "" else int(rec["y"])) == y
                )
        assert next(rows, None) is None
    assert j == 8758
    with gzip.open(HERE / "source/brackets_2025.csv.gz", "rt", newline="") as fp:
        native = csv.DictReader(fp)
        for t, month in enumerate(source.blocks[WARM:], WARM):
            cause, total_sensor = source.reasons[t]
            for stamp, y, label, r, sensors in zip(
                month.dates,
                month.outcome,
                source.bracket[t],
                cause,
                total_sensor,
                strict=True,
            ):
                row = next(native)
                subset(
                    row,
                    dict(
                        timestamp=stamp.isoformat(),
                        official_y="" if y < 0 else str(y),
                        allowed_y="0|1" if label < 0 else str(label),
                        reason=r,
                        reported_total_if_mismatch=""
                        if sensors is None
                        else str(sensors[0]),
                        direction_sum_if_mismatch=""
                        if sensors is None
                        else str(sensors[1]),
                    ),
                )
        assert next(native, None) is None
    return dict(bounds_ledger_sha256=sha(path), checked_scored_eligibility_masks=j)


def check_results(directory, source, runs, paths):
    result = json.loads((directory / "results.json").read_bytes())
    totals = {}
    groups = Counter()
    for name, d in result["input_sha256"].items():
        assert sha(directory / name) == d
    for clock, run in runs.items():
        report = result["clocks"][clock]

        def reconcile(reported, idx):
            y = np.concatenate([source.blocks[t].outcome for t in idx])
            p = {a: np.concatenate([paths[clock][t][a] for t in idx]) for a in LABELS}
            bounds = paired_bounds(
                p["mutable_two"],
                p["protected_two"],
                y,
                np.concatenate([source.bracket[t] for t in idx]),
            )
            summary = r13.period_metrics(y, p)
            sub = reported["comparisons"]
            assert (
                len(sub) == 45
                and len({frozenset(k.split("_minus_")) for k in sub}) == 45
            )
            summary["comparisons"] = {k: summary["comparisons"][k] for k in sub}
            for key, contrast in summary["comparisons"].items():
                left, right = key.split("_minus_")
                contrast["materially_changed_valid"] = int(
                    np.sum((np.abs(p[left] - p[right]) > 1e-12) & (y >= 0))
                )
            r13.compare_numbers(reported, summary)
            given = reported["primary_bounds"]
            close(given["accepted_only_nats"], bounds["settled_nats"])
            subset(
                given,
                dict(
                    intended=len(y),
                    settled=int(np.sum(y >= 0)),
                    missing=bounds["missing"],
                    bracket_fixed_negative_excluded=bounds["bracket_negative"],
                    bracket_fixed_positive_excluded=bounds["bracket_positive"],
                    bracket_free_excluded=bounds["free_under_bracket"],
                ),
            )
            for field, key in (("free", "unrestricted"), ("bracket", "bracketed")):
                close(given[field]["lower_nats"], bounds[key][0], 1e-8)
                close(given[field]["upper_nats"], bounds[key][1], 1e-8)
                for label, num in zip(("lower", "upper"), bounds[key], strict=True):
                    close(
                        given[field][label + "_nats_per_1000_intended"],
                        1000 * num / len(y),
                        1e-8,
                    )
            groups[clock] += 1
            return bounds

        per_month = [
            reconcile(report["months"][r12.name(b.mid)], [t])
            for t, b in enumerate(source.blocks[WARM:], WARM)
        ]
        indices = range(WARM, len(source.blocks))
        totals[clock] = reconcile(report["all"], indices)
        reconcile(report["years"]["2025"], indices)
        for bound in ("unrestricted", "bracketed"):
            for j in range(2):
                close(
                    totals[clock][bound][j],
                    math.fsum(m[bound][j] for m in per_month),
                    1e-8,
                )
        independent = {}
        for a in LABELS:
            monthly = []
            for t in indices:
                v = run.probability[t][a]
                neg, pos = source.blocks[t].counts.T
                monthly.extend(-neg * np.log1p(-v) - pos * np.log(v))
            loss = math.fsum(monthly)
            independent[a] = loss
            close(loss, report["all"]["arms"][a]["loss_nats"], 1e-8)
        totals[clock]["independent_arm_loss_nats"] = independent
    return result, dict(
        overall=totals, validated_periods=dict(groups), comparisons_per_period=45
    )


def boundary_fixture():
    f = json.loads((ROUND / "prototype/boundary.json").read_bytes())
    pairs = tuple(map(tuple, f["pairs"]))
    cut = f["warm_blocks"]
    months = []
    for t, r in enumerate(f["rows"]):
        q = np.asarray(r["q"])
        z = np.asarray(r["z"])
        y = np.asarray(r["y"])
        n = np.column_stack((y == 0, y == 1)).astype(int)
        months.append(r13.Month(t, t, q, q, q, z, n))
    count = 0
    for clock, ref in f["clocks"].items():
        gap = int(clock)
        run = replay(months, gap, cut, pairs)
        assert (
            run.anchor == ref["anchor"]
            and run.commission["arrived"] == ref["arrived"]
            and run.commission["pending"] == ref["pending"]
        )
        np.testing.assert_allclose(
            run.commission["raw"], ref["original_scores"], rtol=0, atol=1e-11
        )
        for mode, steps in ref["paths"].items():
            ctl = run.states[mode]
            review = {e["origin"]: e for e in ctl.reviews}
            for tv in steps:
                t = tv["at"]
                if tv["review"]:
                    e = review[t - gap]
                    other = tv["review"]
                    assert (e["old"], e["new"], e["qualified"], e["installed"]) == (
                        tuple(other["incumbent"]),
                        tuple(other["challenger"]),
                        other["qualified"],
                        other["installed"],
                    )
                    close(e["gain"], other["gain"], 1e-11)
                if tv["terminal"]:
                    continue
                tr = ctl.trace[t - cut]
                assert tr["after"] == tuple(tv["served"])
                assert tr["pending"] == tv["pending"] and tr["candidate"] == (
                    None if tv["challenger"] is None else tuple(tv["challenger"])
                )
                np.testing.assert_allclose(
                    run.probability[t][mode], tv["issued"], rtol=0, atol=1e-15
                )
                if tr["candidate"] is not None:
                    np.testing.assert_allclose(
                        predictions(run.months[t], tr["candidate"]),
                        tv["shadow"],
                        rtol=0,
                        atol=1e-15,
                    )
                r = tr["rank"]
                opt = tv["search"]
                if r is None:
                    assert opt is None
                    continue
                assert (
                    r["count"] == opt["count"]
                    and r["history"] == opt["window"]
                    and r["choice"] == tuple(opt["winner"])
                    and r["strict"] == opt["improves"]
                )
                close(r["inc_loss"], opt["incumbent_loss"], 1e-11)
                close(r["best_loss"], opt["winner_loss"], 1e-11)
                if opt["states"]:
                    our = neighborhood(
                        tr["before"], run.anchor, mode, 1 + 4 * len(pairs)
                    )
                    states = tuple(tuple(obj["ids"]) for obj in opt["states"])
                    assert states == our
                    obj = np.zeros(len(our))
                    for j in r["history"]:
                        obj += losses_for_states(run.months[j], our)
                    np.testing.assert_allclose(
                        obj, [v["loss"] for v in opt["states"]], rtol=0, atol=1e-11
                    )
                    count += len(our)
    return count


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
    chain = [
        dates[0],
        dates[1],
        src["request_setup_utc"],
        src["first_response_file_completed_utc"],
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


def check_domain(directory):
    d = json.loads((directory / "domain.json").read_bytes())
    assert d["entries"] == [
        None,
        *([i, j, float(v)] for i, j in PAIRS for v in (-1, -0.5, 0.5, 1)),
    ]
    assert d["axes"] == [23, 11, 3] and set(d["policies"]) == set(LABELS)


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
            *(m for m in LABELS if m not in ("quarter", "cell72")),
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
        profiled_head_replays=16,
        stored_artifact_bytes=total,
        uncompressed_bytes=decoded,
        profile_sha256=sha(directory / "allocations.json"),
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
            tr = run.states[a].trace[t - WARM]
            r = tr["rank"]
            assert r is not None and (clock, t, a) not in seen
            seen.add((clock, t, a))
            states = neighborhood(tr["before"], run.anchor, a, K)
            expected = np.zeros(len(states))
            for m in r["history"]:
                expected += losses_for_states(run.months[m], states)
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
            chosen, strict, inc, best, ties = ordered_choice(
                states, logged, tr["before"]
            )
            assert chosen == r["choice"] and strict == r["strict"], (
                clock,
                t,
                a,
                chosen,
                r["choice"],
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
        if runs[c].states[s].trace[t - WARM]["rank"] is not None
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


def valid_state(x):
    if x is None:
        return None
    s = tuple(x)
    assert s == canonical(s) and len({pair(entry) for entry in s}) == len(s)
    return s


def check_rank(actual, trial):
    r = trial["rank"]
    if r is None:
        assert actual is None
        return
    subset(
        actual,
        dict(
            neighborhood_size=r["count"],
            history_block_ids=r["history"],
            history_valid_rows=r["eligible_rows"],
            incumbent_state=list(trial["before"]),
            winner_state=list(r["choice"]),
            strict=r["strict"],
        ),
    )
    for key, raw in (
        ("incumbent_loss", r["inc_loss"]),
        ("winner_loss", r["best_loss"]),
        ("winner_rounded_loss", float(np.round(r["best_loss"], 10))),
        ("incumbent_rounded_loss", float(np.round(r["inc_loss"], 10))),
    ):
        if key in actual:
            close(actual[key], raw, 2e-8)


def frozen_review(obs, expected):
    subset(
        obs,
        dict(
            block_id=expected["origin"],
            incumbent_state=list(expected["old"]),
            challenger_state=list(expected["new"]),
            terminal=expected["terminal"],
            installed=expected["installed"],
            qualified=expected["qualified"],
            effective_issue_id=expected["effective"],
            valid_count=expected["valid"],
        ),
    )
    close(obs["gain"], expected["gain"], 2e-8)
    close(obs["incumbent_loss"], expected["inc_loss"], 2e-8)
    close(obs["challenger_loss"], expected["new_loss"], 2e-8)
    close(obs["threshold"], math.log(10.0))
    removed = next(iter(set(expected["old"]) - set(expected["new"])), None)
    added = next(iter(set(expected["new"]) - set(expected["old"])), None)
    change = "insert" if removed is None else "delete" if added is None else "replace"
    subset(
        obs,
        dict(
            proposed_action=change,
            action=change if expected["installed"] else None,
            removed_id=removed,
            added_id=added,
            same_pair=bool(removed and added and pair(removed) == pair(added)),
        ),
    )


def issue_ledger(directory, source, runs, histories, panel_hashes, execution):
    b = source.blocks
    cuts = json.loads((directory / "commission.json").read_bytes())
    recs = Counter()
    final = defaultdict(list)
    doc_hash = {k: hashlib.sha256() for k in CLOCKS}

    def issue_mode(a, d, run, t):
        warm = t < WARM
        if a in (*GATES, "immediate") and not warm:
            chk = run.states[a].trace[t - WARM]
            served = chk["after"]
            n = chk["candidate"]
            pending = chk["pending"]
            check_rank(d["ranking"], chk)
            if a == "immediate" and chk["before"] != chk["after"]:
                subset(
                    d["immediate_edit"],
                    dict(
                        block_id=t,
                        old_state=list(chk["before"]),
                        new_state=list(chk["after"]),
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
                    next((e for e in run.states[a].reviews if e["origin"] == due), None)
                    if a in GATES
                    else None
                )
                if ev is None:
                    assert rel["review"] is None
                else:
                    frozen_review(rel["review"], ev)
    for c, gap in CLOCKS.items():
        assert final[c] == list(range(len(b) - gap, len(b))) and recs[c] == len(b)
    proof = {k: v.hexdigest() for k, v in doc_hash.items()}
    assert proof == execution["forecast_fingerprints"]
    return proof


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
        wall = n + int(mo in (3, 11))
        subset(
            rec,
            dict(
                month=r12.name(b.mid),
                intended=n,
                wall_hours=wall,
                ambiguous_wall_hours=int(mo == 11),
                nonexistent_wall_hours=int(mo == 3),
                fold_candidates_constructed=2 * wall,
                calendar_predicate_values=37 * n,
                cell_assignments=n,
                calendar_array_bytes=38 * n,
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
                cell_probability_evaluations=72 * issued,
            )
            for a, g in (("cell72", 1), ("quarter", 5), ("seasonal", 13)):
                extra = int(g != 1)
                subset(
                    actual["by_policy"][a],
                    dict(
                        **common,
                        state_cells=72 * g,
                        state_array_bytes=16 * 72 * g,
                        count_additions=2 * (1 + extra) * settled,
                        issued_probabilities=ni,
                        smoothed_probability_evaluations=72 * issued * extra,
                        probability_gathers=ni,
                        issue_output_bytes=8 * ni,
                    ),
                )
            subset(
                actual["shared"],
                dict(
                    **common,
                    state_cells=17 * 72,
                    state_array_bytes=17 * 72 * 16,
                    count_additions=6 * settled,
                    label_validity_checks=nr,
                    intended_rows=ni,
                    prior_multiplications=72 * issued,
                    smoothed_probability_evaluations=144 * issued,
                    probability_gathers=3 * ni,
                    issue_output_bytes=24 * ni,
                ),
            )
        for a, g in (("cell72", 1), ("quarter", 5), ("base", 13)):
            actual = doc["clocks"][clock][a]
            actual_work = actual["work"]
            common_bytes = 16 * 72 * g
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
                    cell_probability_evaluations=72,
                    smoothed_probability_evaluations=72 * int(g != 1),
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


def bound_witness(directory, result, source, paths):
    path = directory / "bounds_witness.csv.gz"
    assert result["bounds_witness"]["sha256"] == sha(path)
    count = 0
    with gzip.open(path, "rt", newline="") as f:
        rows = csv.DictReader(f)
        for c in CLOCKS:
            for t, b in enumerate(source.blocks[WARM:], WARM):
                causes, _ = source.reasons[t]
                missing = np.flatnonzero(b.outcome < 0)
                p = paths[c][t]["mutable_two"]
                q = paths[c][t]["protected_two"]
                d0 = np.log1p(-q) - np.log1p(-p)
                d1 = np.log(q) - np.log(p)
                for i in missing:
                    row = next(rows)
                    count += 1
                    labels = source.bracket[t][i]
                    subset(
                        row,
                        dict(
                            clock=c,
                            month=r12.name(b.mid),
                            timestamp=b.dates[i].isoformat(),
                            reason=causes[i],
                            official_y="",
                            allowed_labels="01" if labels < 0 else str(labels),
                        ),
                    )
                    for key, val in (
                        ("delta_if_y0", d0[i]),
                        ("delta_if_y1", d1[i]),
                        ("p_mutable_two", p[i]),
                        ("p_protected_two", q[i]),
                    ):
                        close(float(row[key]), val, 1e-14)
                    for regime in ("free", "bracket"):
                        force = int(labels) if regime == "bracket" else -1
                        options = [force] if force >= 0 else [0, 1]
                        deltas = [d0[i], d1[i]]
                        for key, extreme in (("min", min), ("max", max)):
                            lab = extreme(options, key=lambda e: deltas[e])
                            assert int(row[regime + "_" + key + "_label"]) == lab
                            close(
                                float(row[regime + "_" + key + "_delta"]),
                                deltas[lab],
                                1e-14,
                            )
        assert next(rows, None) is None
    assert count == result["bounds_witness"]["rows"]
    return dict(
        witness_rows=count,
        per_row_feasible_label_assignments=4 * count,
        sha256=sha(path),
    )


def describe_edit(before, after, anchor):
    removed = sorted(set(before) - set(after))
    added = sorted(set(after) - set(before))
    assert max(len(removed), len(added)) == 1
    if not removed:
        kind = "insert"
    elif not added:
        kind = "delete"
    elif pair(removed[0]) != pair(added[0]):
        kind = "replace_pair"
    elif ((removed[0] - 1) % 4 < 2) != ((added[0] - 1) % 4 < 2):
        kind = "reverse_on_same_pair"
    else:
        kind = "resize_on_same_pair"
    return dict(
        edit_kind=kind,
        removed_ids=removed,
        added_ids=added,
        retired_original_entry=bool(anchor and anchor in removed),
        restored_original_entry=bool(anchor and anchor in added),
        retired_original_pair=bool(
            anchor
            and pair(anchor) in {pair(x) for x in before}
            and pair(anchor) not in {pair(x) for x in after}
        ),
    )


def attribution_checks(result, source, runs, paths):
    blocks = source.blocks
    N = len(blocks)
    answer = {}
    for c, run in runs.items():
        report = result["clocks"][c]["attribution"]
        sums = {}
        details = {}

        def compatible(t, state):
            m = run.months[t]
            b = blocks[t]
            if not state:
                return paths[c][t]["base"]
            eta = np.log(m.base) - np.log1p(-m.base)
            for idx in state:
                eta += m.half_units[:, idx] * 0.5
            e = np.exp(-np.abs(eta))
            y = np.where(eta >= 0, 1.0 / (1.0 + e), e / (1.0 + e))
            return y[b.cells]

        for a, gate in run.states.items():
            arm = report["by_arm"][a]
            assert len(gate.installs) == len(arm["installations"]) and len(
                gate.reviews
            ) == len(arm["reviews"])
            for x, f in zip(arm["reviews"], gate.reviews, strict=True):
                frozen_review(x, f)
                subset(x, describe_edit(f["old"], f["new"], run.anchor))
                close(x["gain_recomputed_nats"], f["gain"], 1e-8)
            suffix = []
            log = []
            for j, (ev, x) in enumerate(
                zip(gate.installs, arm["installations"], strict=True)
            ):
                t = ev["at"]
                subset(
                    x,
                    dict(
                        effective_issue_id=t,
                        incumbent_state=list(ev["old"]),
                        nominee_state=list(ev["new"]),
                    ),
                )
                edit = describe_edit(ev["old"], ev["new"], run.anchor)
                subset(x, edit)
                scores = {}
                for field, stop in (
                    (
                        "until_next_change",
                        gate.installs[j + 1]["at"] if j + 1 < len(gate.installs) else N,
                    ),
                    ("through_horizon", N),
                ):
                    cases = [
                        (
                            n,
                            blocks[n],
                            compatible(n, ev["new"]),
                            compatible(n, ev["old"]),
                        )
                        for n in range(t, stop)
                    ]
                    scores[field] = r13.checked_effect(x[field], cases)
                    # Independent compiled stratum loss table uses the original q for these counterfactuals.
                    v = math.fsum(
                        float(
                            np.diff(
                                losses_for_states(run.months[n], (ev["old"], ev["new"]))
                            )[0]
                        )
                        for n in range(t, stop)
                    )
                    close(scores[field], v, 1e-8)
                suffix.append(scores["through_horizon"])
                log.append(
                    dict(
                        at=t,
                        month=r12.name(blocks[t].mid),
                        old=ev["old"],
                        new=ev["new"],
                        kind=edit["edit_kind"],
                        **scores,
                    )
                )
            for t, (trace, expected) in enumerate(
                zip(arm["timeline"], gate.trace, strict=True), WARM
            ):
                subset(
                    trace,
                    dict(
                        block=t,
                        month=r12.name(blocks[t].mid),
                        served_state=list(expected["after"]),
                        active_terms=len(expected["after"]),
                        installed=any(e["at"] == t for e in gate.installs),
                    ),
                )
            sums[a] = math.fsum(suffix)
            close(sums[a], arm["suffix_nats_vs_anchor"], 1e-8)
            close(sums[a], arm["observed_nats_vs_anchor"], 1e-8)
            details[a] = dict(
                first_two_term=next(
                    (
                        r12.name(blocks[tr["t"]].mid)
                        for tr in gate.trace
                        if len(tr["after"]) == 2
                    ),
                    None,
                ),
                first_retired_anchor=next(
                    (
                        x["month"]
                        for x in log
                        if run.anchor
                        and run.anchor in x["old"]
                        and run.anchor not in x["new"]
                    ),
                    None,
                ),
                reviews=len(gate.reviews),
                terminal_unserved_qualifications=sum(
                    e["qualified"] and e["terminal"] for e in gate.reviews
                ),
                installations=log,
            )
            subset(
                arm["summary"],
                dict(
                    first_two_term_month=details[a]["first_two_term"],
                    first_retired_original_month=details[a]["first_retired_anchor"],
                    reviews=len(gate.reviews),
                    installations=len(log),
                    qualified=sum(e["qualified"] for e in gate.reviews),
                    terminal_reviews=sum(e["terminal"] for e in gate.reviews),
                    terminal_qualified_uninstalled=details[a][
                        "terminal_unserved_qualifications"
                    ],
                ),
            )
        diff = sums["mutable_two"] - sums["protected_two"]
        identity = report["primary_identity"]
        close(diff, identity["suffix_contribution_nats"], 1e-8)
        close(diff, identity["observed_mutable_two_minus_protected_two_nats"], 1e-8)
        answer[c] = dict(
            by_policy=details,
            summed_suffix_difference_nats=diff,
            observed_delta_nats=identity[
                "observed_mutable_two_minus_protected_two_nats"
            ],
        )
    return answer


def commission(directory, src, runs):
    given = json.loads((directory / "commission.json").read_bytes())
    checked = 0
    errors = Counter()
    out = {}
    for c, run in runs.items():
        ref = run.commission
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
                    arrived_warm_block_ids=ref["arrived"],
                    pending_warm_block_ids=ref["pending"],
                    arrived_warm_valid_rows=sum(
                        int(src.blocks[t].counts.sum()) for t in ref["arrived"]
                    ),
                    selected_residual_id=run.fixed if arm == "fixed" else None,
                    bank_weights_at_cut=None,
                ),
            )
            for key, tab in (
                ("original_scores_at_cut", ref["raw"]),
                ("residual_scores_at_cut", ref["res"] if arm == "fixed" else None),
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
            warm_arrivals=len(ref["arrived"]),
            pending_warm=list(ref["pending"]),
            first_window=run.history[WARM],
        )
    return dict(clocks=out, values_checked=checked, max_abs_errors=errors)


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
        L = len(run.commission["legal"])
        p = (L - 1) // 4
        official = work["clocks"][c]
        summary[c] = {}
        both_states = {k: {} for k in ("protected_two", "mutable_one")}
        for a in ("base", "anchor", "fixed", *GATES, "immediate"):
            dynamic = a in run.states
            gate = run.states.get(a)
            events = {e["origin"]: e for e in gate.reviews} if gate else {}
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
                return 46 * sum(len(blocks[t].dates) for t in window)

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
                        eligible_residual_ids=run.commission["legal"].tolist()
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
                    arch += 46 * n
                    peak_arc = max(peak_arc, arch)
                    w.update(
                        warm_archive_blocks_added=1,
                        warm_archive_rows_added=n,
                        warm_archive_label_bytes_written=n,
                        warm_archive_payload_bytes_added=46 * n,
                    )
                if dynamic:
                    if len(window) == 4:
                        u = window.pop(0)
                        r = len(blocks[u].dates)
                        w.update(
                            window_evicted_blocks=1,
                            window_evicted_rows=r,
                            window_evicted_bytes=46 * r,
                        )
                    window.append(t)
                    peak_window = max(peak_window, window_bytes())
                    w.update(
                        window_appended_blocks=1,
                        window_appended_rows=n,
                        window_appended_bytes=46 * n,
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
                        if installed:
                            edit = describe_edit(e["old"], e["new"], A)
                            state = e["new"]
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
                            for u in run.commission["arrived"]:
                                r = len(blocks[u].dates)
                                valid = int(blocks[u].counts.sum())
                                commission_work.update(
                                    archive_reread_blocks=1,
                                    archive_reread_rows=r,
                                    archive_reread_valid=valid,
                                    archive_reread_payload_bytes=46 * r,
                                    archive_released_bytes=46 * r,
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
                    validated_input_signs=37 * n,
                    pending_rows_enqueued=n,
                )
                incoming = 0
                served = ()
                if t < WARM and a != "base":
                    incoming = 45 * n
                if t >= WARM:
                    if dynamic:
                        info = gate.trace[t - WARM]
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
                            valid = rank["eligible_rows"]
                            nstate = rank["count"]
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
                        state = served = info["after"]
                        incoming = 45 * n
                        if a == "immediate" and state != info["before"]:
                            w["immediate_edits"] += 1
                        if info["candidate"] is not None:
                            w.update(
                                nominations=1,
                                trial_model_products=n * len(info["candidate"]),
                                shadow_rows=n,
                            )
                            incoming += 16 * n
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


def validate(directory):
    assert fixtures()
    illustration = boundary_fixture()
    execution, custody = locks(directory)
    src = data()
    source_check = source_ledgers(directory, src)
    check_domain(directory)
    runs = {}
    history = {}
    for c, lag in CLOCKS.items():
        months, history[c] = r13.months_from_calendar(src.blocks, lag)
        runs[c] = replay(months, lag, WARM)
    paths, issued, hashes = panel_ledger(directory, src, runs)
    neighbors = neighbor_ledger(directory, runs)
    fingerprints = issue_ledger(directory, src, runs, history, hashes, execution)
    cuts = commission(directory, src, runs)
    report, results = check_results(directory, src, runs, paths)
    witnesses = bound_witness(directory, report, src, paths)
    events = attribution_checks(report, src, runs, paths)
    work = json.loads((directory / "work.json").read_bytes())
    base = calendar_resources(directory, work, src.blocks, paths)
    cost = recorded_costs(directory, src, execution)
    native = edit_accounting(work, src, runs)
    return dict(
        status="passed",
        method="Pinned raw four-column Spokane editions, physical UTC enumeration, integer 72-cell label counts, and original monthly q. Direct legal-state enumeration with 9 discrete logit shifts; independent releases, fresh evidence, paired label completions and cost accounting.",
        verifier_sha256=sha(Path(__file__)),
        previous_independent_sha256=sha(PREVIOUS),
        custody=custody,
        source=src.receipt,
        bound_masks=source_check,
        synthetic_boundary_state_totals=illustration,
        cuts=cuts,
        neighborhoods=neighbors,
        issued_probabilities=issued,
        fingerprints=fingerprints,
        loss_and_bounds=results,
        witness=witnesses,
        transitions=events,
        work=native,
        calendar_work=base,
        native_resources=cost,
        scope="Exact decision thresholds and numerical equality refer to the issued floats after independent parity. Missing labels remain withheld from training. Bounds condition on each clock's frozen issued forecasts. Timing medians and allocation receipts verify recorded runs.",
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory", type=Path, default=HERE)
    p.add_argument("--output", type=Path)
    p.add_argument(
        "--fixtures-only",
        action="store_true",
        help="run only small synthetic input suites",
    )
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError("Python assertions must be enabled")
    out = (
        dict(fixture_success=fixtures(), boundary_state_totals=boundary_fixture())
        if args.fixtures_only
        else validate(args.directory)
    )
    body = json.dumps(out, indent=2, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(body)
    else:
        sys.stdout.write(body)


if __name__ == "__main__":
    main()
