"""Independent four-way Seattle replay and offline audit of administrative suppression."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from datetime import datetime, timezone, timedelta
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
from types import SimpleNamespace
from urllib.parse import parse_qs, urlparse
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
ROOT = HERE.parents[3]
PREV = ROUND.parent / "round_19/evaluation/verify.py"


def digest(path):
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


assert (
    digest(PREV) == "74c48357974e2843183ad80c85bcb4e919eb0c5b23df02a52098d917f45d565b"
)
spec = importlib.util.spec_from_file_location("r20_sealed_independent_19", PREV)
r19 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r19
spec.loader.exec_module(r19)
r12 = r19.r12
read, close, check_values, subset = r19.read, r19.close, r19.check_values, r19.subset
ARMS = (
    "obs",
    "complete",
    "fit_obs",
    "gate_obs",
    "root_obs",
    "root_complete",
    "base",
    "warm_root",
    "warm_tree",
    "bank_obs",
    "bank_complete",
    "immediate",
    "month",
    "pooled",
    "product",
)
GATES = ("obs", "complete", "fit_obs", "gate_obs", "root_obs", "root_complete")
BANKS = ("bank_obs", "bank_complete")
MODES = ARMS[:-3]
SCENARIOS = ("masked", "natural")
CLOCKS = r19.CLOCKS
WARM = 96
SCORE = 8
BITS, GRID, CODES, DIRECTIONS = r19.BITS, r19.GRID, r19.CODES, r19.DIRECTIONS
STATELABEL = r19.OUTCOMES
PATTERNS = tuple(itertools.product((-1, 0, 1), repeat=2))
FEASIBLE = np.asarray(
    [
        [
            all(
                observed < 0 or observed == latent
                for observed, latent in zip(reading, state)
            )
            for state in STATELABEL
        ]
        for reading in PATTERNS
    ]
)
# Base-3 index 3*(north+1) + (south+1) enumerates every observation pattern.
PARTIAL = [i for i, (n, s) in enumerate(PATTERNS) if (n < 0) != (s < 0)]
OBS_FIT = {"obs", "fit_obs", "root_obs", "immediate", "bank_obs"}
OBS_GATE = {"obs", "gate_obs", "root_obs"}
sha = lambda data: hashlib.sha256(data).hexdigest()
fsum = math.fsum


def day_mask(stamp):
    byte = hashlib.sha256(
        ("R20-public-outage|" + stamp.date().isoformat()).encode()
    ).digest()[0]
    return (True, True) if byte < 64 else (True, False) if byte < 160 else (False, True)


def feedback(assessment, stamps, scenario, scored):
    eligible = np.ones(assessment.shape, bool)
    if scored and scenario == "masked":
        eligible[:] = [day_mask(stamp) for stamp in stamps]
    return np.where(eligible, assessment, -1).astype(np.int8), eligible


def pattern_counts(cells, y):
    codes = 3 * (y[:, 0] + 1) + y[:, 1] + 1
    return np.bincount(
        9 * np.asarray(cells, np.int64) + codes, minlength=72 * 9
    ).reshape((72, 9))


def score_pattern(prob):
    """Full projected negative logarithm for all 9 possible reports."""
    totals = prob @ FEASIBLE.T
    ans = -np.log(totals)
    ans[:, 0] = 0.0
    return ans


def evidence_cells(m, coefficient, kind):
    conditional = r19.cell_loss(m.q, m.counts, coefficient, "cond")
    if kind == "complete":
        return conditional
    p = r19.probabilities(m.q, coefficient)
    return conditional + np.sum(
        m.patterns[:, PARTIAL] * score_pattern(p)[:, PARTIAL], axis=1
    )


class Surface(r19.Surface):
    def __init__(self, months, kind, discount=False):
        super().__init__(months, "cond", discount)
        self.kind = kind
        self.north_only = 0
        self.south_only = 0
        self.empty = 0
        self.allcells = self.support.copy()
        for pos, m in enumerate(months):
            weight = 2 ** (-(len(months) - 1 - pos) / 4) if discount else 1.0
            self.north_only += int(m.patterns[:, [3, 6]].sum())
            self.south_only += int(m.patterns[:, [1, 2]].sum())
            self.empty += int(m.patterns[:, 0].sum())
            if kind == "observed":
                partial = m.patterns[:, PARTIAL]
                self.allcells += partial.sum(axis=1)
                for i, coefficient in enumerate(GRID):
                    logscore = score_pattern(r19.probabilities(m.q, coefficient))[
                        :, PARTIAL
                    ]
                    self.loss[:, i] += weight * np.sum(logscore * partial, axis=1)
        # The inherited enumerator distinguishes eligible complete discordances from training rows.
        self.criterion = "cond" if kind == "complete" else "observed"


def score_tree(m, tree, kind):
    return fsum(evidence_cells(m, GRID[r19.routing(tree)], kind))


class Policy(r19.Model):
    def __init__(self, arm, start):
        super().__init__(arm, start)
        self.mode = "refit" if arm.startswith("root_") else "grow"
        self.criterion = "observed" if arm in OBS_FIT else "complete"
        self.gate = "observed" if arm in OBS_GATE else "complete"

    def release(self, m, when, terminal):
        if m.t not in self.stages:
            return
        rev = self.stages[m.t]
        used = rev is self.active
        old = score_tree(m, rev["inc"], self.gate)
        new = score_tree(m, rev["challenger"], self.gate)
        gain = old - new
        disc = int(m.counts[:, 1:3].sum())
        valid = int(m.counts.sum())
        part = int(m.patterns[:, PARTIAL].sum())
        stop = None
        if used:
            rev["gain"] += gain
            rev["used"].append(m.t)
            rev["eligible"] += disc + part * (self.gate == "observed")
            if rev["eligible"] and rev["gain"] >= r19.BOUND:
                stop = "upper"
            elif rev["eligible"] and rev["gain"] <= -r19.BOUND:
                stop = "lower"
            elif len(rev["used"]) == 4:
                stop = "horizon"
            elif terminal and len(rev["used"]) == len(rev["sent"]):
                stop = "terminal_censored"
            if stop:
                rev["closed"] = stop
                rev["terminal"] = terminal
                if stop == "upper" and not terminal:
                    self.current = rev["challenger"]
                    rev["effective"] = when
                    self.installs.append(
                        (when, rev["origin"], rev["inc"], self.current)
                    )
                self.active = None
        self.settled.append(
            dict(
                t=m.t,
                when=when,
                origin=rev["origin"],
                applied=used,
                stop=stop,
                old=old,
                new=new,
                gain=gain,
                total=rev["gain"],
                valid=valid,
                discordant=disc,
                partial=part,
                terminal=terminal,
            )
        )


@dataclass
class Block:
    mid: int
    dates: tuple
    cells: np.ndarray
    y: np.ndarray
    counts: np.ndarray
    patterns: np.ndarray


def blocks_from(assessment, scenario, cut):
    result = []
    for t, b in enumerate(assessment):
        y, _ = feedback(b.y, b.dates, scenario, t >= cut)
        result.append(
            Block(
                b.mid,
                b.dates,
                b.cells,
                y,
                r19.complete_counts(b.cells, y),
                pattern_counts(b.cells, y),
            )
        )
    return result


def replay(blocks, delay, cut=WARM):
    # This function's complete input is precisely the dated array of publicly released feedback.
    months, calstate = r19.calendars(blocks, delay)
    for m, b in zip(months, blocks, strict=True):
        m.patterns = b.patterns
    arrived = months[: cut - delay + 1]
    surf = Surface(arrived, "complete", True)
    root = r19.history_rank(surf, r19.leaf(r19.ZERO), "refit")
    warm = root["winner"]
    tree = warm
    greedy = []
    for _ in range(3):
        rank = r19.history_rank(surf, tree, "greedy")
        greedy.append(rank)
        if not rank["strict"]:
            break
        tree = rank["winner"]
    heads = {a: Policy(a, warm) for a in (*GATES, "immediate")}
    out = []
    bank = {}
    for t, m in enumerate(months):
        if t - delay >= cut:
            for head in heads.values():
                head.release(months[t - delay], t, False)
        values = dict(base=m.q, month=m.month, pooled=m.pooled, product=m.product)
        if t < cut:
            values.update({a: m.q for a in MODES})
        else:
            recent = months[t - delay - 3 : t - delay + 1]
            surfaces = {k: Surface(recent, k) for k in ("complete", "observed")}
            cache = {}
            for a, head in heads.items():
                values[a] = head.issue(t, m, surfaces[head.criterion], cache)
            for a, tr in [("warm_root", warm), ("warm_tree", tree)]:
                values[a] = r19.probabilities(m.q, GRID[r19.routing(tr)])
            for a, k in [("bank_obs", "observed"), ("bank_complete", "complete")]:
                values[a], weights, scores = r19.fixed_bank(m, surfaces[k])
                bank[t, a] = dict(weights=weights, costs=scores)
        out.append(values)
    for t in range(len(months) - delay, len(months)):
        for h in heads.values():
            h.release(months[t], t + delay, True)
    return SimpleNamespace(
        months=months,
        history=arrived,
        warm=warm,
        tree=tree,
        greedy=greedy,
        forecasts=out,
        bank=bank,
        calstate=calstate,
        paths=heads,
        root_rank=root,
        cut=cut,
    )


def fixtures():
    assert r19.fixtures()
    rng = np.random.default_rng(395723)
    x = rng.uniform(0.001, 2.0, (72, 4))
    q = x / x.sum(axis=1)[:, None]
    ratio = np.linspace(-1.5, 1.5, 72)
    p = r19.probabilities(q, ratio)
    L = score_pattern(p)
    assert np.all(L[:, 0] == 0.0)
    for i, (n, s) in enumerate(PATTERNS):
        direct = np.array(
            [
                -math.log(
                    fsum(
                        probs[j]
                        for j, (nn, ss) in enumerate(STATELABEL)
                        if (n < 0 or n == nn) and (s < 0 or s == ss)
                    )
                )
                for probs in p
            ]
        )
        np.testing.assert_allclose(L[:, i], direct, atol=3e-13, rtol=0)
    cells = np.tile(np.arange(72, dtype=np.int16), 4)
    start = datetime(2020, 1, 1, tzinfo=timezone.utc)
    dates = tuple(start + timedelta(hours=j) for j in range(len(cells)))
    raw = rng.integers(0, 2, (len(cells), 2), dtype=np.int8)
    raw[rng.uniform(size=raw.shape) < 0.1] = -1
    available, eligible = feedback(raw, dates, "masked", True)
    alt = raw.copy()
    alt[(~eligible) & (raw >= 0)] = 1 - alt[(~eligible) & (raw >= 0)]
    masked2, _ = feedback(alt, dates, "masked", True)
    assert np.any(raw != alt) and np.array_equal(available, masked2)
    counts = r19.complete_counts(cells, available)
    patterns = pattern_counts(cells, available)
    m = SimpleNamespace(t=0, q=q, counts=counts, patterns=patterns)
    for b in (-1.0, 1.5):
        z = r19.probabilities(q, b)
        delta = np.sum(
            evidence_cells(m, b, "observed") - evidence_cells(m, 0.0, "observed")
        )
        v = 3 * (available[:, 0] + 1) + available[:, 1] + 1
        expected = fsum((score_pattern(z) - score_pattern(q))[cells, v])
        assert abs(delta - expected) < 1e-10
    # A single-sided meter may reverse an edit while never supplying eligibility for a split.
    m2 = SimpleNamespace(
        t=1, q=q, counts=np.zeros((72, 4), int), patterns=np.zeros((72, 9), int)
    )
    m2.patterns[:, PATTERNS.index((1, -1))] = 5
    surf = Surface([m2], "observed")
    ans = r19.history_rank(surf, r19.leaf(r19.ZERO), "grow")
    assert (
        ans["strict"]
        and ans["edit"] == "refit"
        and ans["eligible"] == 0
        and ans["blocked"] == 26
    )
    return dict(
        observation_patterns=9,
        hidden_mutations=int((raw != alt).sum()),
        eligibility_with_single_meter=0,
    )


def native_archive(folder, start, end):
    receipt = read(folder / "source_receipt.json")
    group = defaultdict(set)
    repeats = Counter()
    mixed = set()
    tokens = set()
    if receipt["status"] == "unavailable":
        return group, mixed, None, receipt
    zipped = folder / receipt["preserved_file"]
    raw = gzip.decompress(zipped.read_bytes())
    assert (
        digest(zipped) == receipt["gzip_sha256"]
        and sha(raw) == receipt["raw_response_sha256"]
        and len(raw) == receipt["raw_response_bytes"]
    )
    if start.year == 2026:
        u = urlparse(receipt["query_url"])
        assert (
            u.hostname in {"data.seattle.gov", "cos-data.seattle.gov"}
            and u.path == "/resource/4qej-qvrz.csv"
        )
        assert parse_qs(u.query) == {
            "$select": [",".join(r19.FIELDS)],
            "$where": [
                "date >= '2026-01-01T00:00:00' AND date < '2026-09-01T00:00:00'"
            ],
            "$order": ["date"],
            "$limit": ["100000"],
        }
    table = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    assert tuple(next(table)) == r19.FIELDS
    rows = 0
    for row in table:
        assert len(row) == 6
        rows += 1
        dt = datetime.fromisoformat(row[0])
        assert dt.tzinfo is None and start <= dt < end
        wall = dt.replace(minute=0, second=0, microsecond=0)
        tokens.add(row[0])
        if dt != wall or row[0].partition(".")[2].strip("0"):
            mixed.add(wall)
        else:
            group[wall].add(tuple(row[1:]))
            repeats[wall] += 1
    assert rows == receipt["source_records"] and rows < 100000
    valid = set(group) - mixed
    return (
        group,
        mixed,
        dict(
            raw_records=rows,
            distinct_timestamp_tokens=len(tokens),
            distinct_wall_hours=len(group.keys() | mixed),
            unsupported_wall_hours=len(mixed),
            native_repeated_wall_hours=sum(repeats[w] > 1 for w in valid),
            exact_duplicate_native_rows=sum(repeats[w] - len(group[w]) for w in valid),
            conflicting_native_wall_hours=sum(len(group[w]) > 1 for w in valid),
        ),
        receipt,
    )


@dataclass
class Assessed:
    mid: int
    dates: tuple
    cells: np.ndarray
    y: np.ndarray
    zero: np.ndarray | None = None


def public_source():
    src = HERE / "source"
    prior = PREV.parent / "source"
    start = datetime(2018, 1, 1)
    cut = datetime(2026, 1, 1)
    end = datetime(2026, 9, 1)
    hour = timedelta(hours=1)
    warm = native_archive(prior, start, cut)
    target = native_archive(src, cut, end)
    assert (
        warm[-1]["raw_response_sha256"]
        == "e0b37c4b5409eed1ac5631b8bfa83b298a5c31d214fdbaac5cfe74607da5c760"
    )
    cov = read(src / "coverage.json")
    assert warm[2] == cov["warm_transport"] and target[2] == cov["target_transport"]
    utc = lambda dt: dt.replace(tzinfo=r12.SEATTLE).astimezone(timezone.utc)
    choices = defaultdict(list)
    z = utc(start)
    while z < utc(end):
        stamp = z.astimezone(r12.SEATTLE)
        choices[stamp.replace(tzinfo=None)].append(stamp)
        z += hour
    days = {}
    phases = defaultdict(Counter)
    months = defaultdict(list)
    runs = defaultdict(list)
    sh = hashlib.sha256()
    rh = hashlib.sha256()
    for day in (cut + timedelta(days=i) for i in range((end - cut).days)):
        text = day.date().isoformat()
        key = sha(("R20-public-outage|" + text).encode())
        b = day_mask(day)
        days[text] = (
            key,
            int(key[:2], 16),
            "both" if all(b) else "north" if b[0] else "south",
        )
    with (src / "day_mask.csv").open(newline="") as f:
        assert list(csv.reader(f)) == [
            ["date", "sha256", "first_byte", "exposed"],
            *[[d, h, str(b), m] for d, (h, b, m) in days.items()],
        ]
    files = ["assessment.csv.gz", "feedback_natural.csv.gz", "feedback_masked.csv.gz"]
    nobs = 0
    from contextlib import ExitStack

    def obsname(y):
        return ("neither", "south_only", "north_only", "both")[
            2 * int(y[0] >= 0) + int(y[1] >= 0)
        ]

    with ExitStack() as stack:
        it = {
            n: csv.reader(stack.enter_context(gzip.open(src / n, "rt", newline="")))
            for n in files
        }
        short = ["timestamp", "north", "south"]
        for i, k in enumerate(files):
            assert next(it[k]) == (
                short + ["north_reason", "south_reason", "north_count", "south_count"]
                if i == 0
                else short
            )

        def check_row(k, row):
            assert next(it[k]) == ["" if x is None else str(x) for x in row], (
                k,
                row[0],
            )

        for wall, dt in sorted(choices.items()):
            if len(dt) != 1:
                continue
            d = dt[0]
            tx = d.isoformat()
            wk = wall < cut
            phase = "warm" if wk else "target"
            g, mix, transport, _ = warm if wk else target
            tokens = g.get(wall, set())
            reason = (
                "source_unavailable"
                if transport is None
                else "unsupported_resolution"
                if wall in mix
                else "absent"
                if not tokens
                else "conflict"
                if len(tokens) > 1
                else None
            )
            counts = None if reason else [r12.integer(x) for x in next(iter(tokens))]
            if counts and None not in counts and counts[0] != sum(counts[1:]):
                reason = "combined_mismatch"
            values = [None if reason else counts[i] for i in (1, 2)]
            raw = [None if x is None else int(x >= 25) for x in values]
            why = [
                reason
                or ("accepted" if v is not None else "invalid_pedestrian_direction")
                for v in values
            ]
            exposed = "both" if wk else days[tx[:10]][2]
            mask = (exposed != "south", exposed != "north")
            msk = [bit if allow else None for bit, allow in zip(raw, mask)]
            cell = 3 * d.hour + max(0, d.weekday() - 4)
            mid = r12.month_id(d.year, d.month)
            y = [-1 if v is None else v for v in raw]
            y_masked = [-1 if v is None else v for v in msk]
            check_row(files[0], [tx, *raw, *why, *values])
            check_row(files[1], [tx, *raw])
            check_row(files[2], [tx, *msk])
            rec = Counter(
                {
                    "intended": 1,
                    "natural_" + obsname(y): 1,
                    "masked_" + obsname(y_masked): 1,
                    "mask_exposes_" + exposed: 1,
                }
            )
            if counts:
                rec[
                    "incomplete_five_numeric"
                    if None in counts
                    else "complete_five_mismatch"
                    if reason
                    else "complete_five_agree"
                ] += 1
            if min(y) >= 0:
                rec["state_" + "".join(map(str, y))] += 1
            for j, k in enumerate(("north", "south")):
                yy, mm, z0 = y[j], y_masked[j], values[j]
                rec[k + "_reason_" + why[j]] += 1
                for suffix, cond in [
                    ("native_known", yy >= 0),
                    ("native_busy", yy == 1),
                    ("native_zero_count", z0 == 0),
                    ("visible_zero_count", z0 == 0 and mm >= 0),
                    ("masked_known", mm >= 0),
                    ("masked_busy", mm == 1),
                    ("withheld_known", yy >= 0 and mm < 0),
                ]:
                    rec[k + "_" + suffix] += int(cond)
                if not wk:
                    for status, on in [
                        ("native_missing", yy < 0),
                        ("native_zero_count", z0 == 0),
                        ("withheld_known", yy >= 0 and mm < 0),
                    ]:
                        rr = runs[k, status]
                        if on:
                            if rr and d.timestamp() - rr[-1][1].timestamp() == 3600:
                                rr[-1][1] = d
                                rr[-1][2] += 1
                            else:
                                rr.append([d, d, 1])
            phases[phase].update(rec)
            phases[tx[:7]].update(rec)
            if wk:
                sh.update(
                    (
                        json.dumps(
                            [tx, BITS[cell].tolist(), *raw], separators=(",", ":")
                        )
                        + "\n"
                    ).encode()
                )
                rh.update(
                    (
                        json.dumps([tx, *raw, *why], separators=(",", ":")) + "\n"
                    ).encode()
                )
            months[mid].append((d, cell, y, [v == 0 for v in values]))
            nobs += 1
        assert all(next(x, None) is None for x in it.values())
    assert nobs == 75943 and len(months) == 104 and len(days) == 243
    for k, v in phases.items():
        assert v == Counter(cov["periods"][k]), k
    assert (
        sh.hexdigest()
        == cov["warm_sample_sha256"]
        == read(prior / "coverage.json")["sample_sha256"]
    )
    assert (
        rh.hexdigest()
        == cov["warm_reasons_sha256"]
        == read(prior / "coverage.json")["reasons_sha256"]
    )
    with gzip.open(src / "direction_runs.csv.gz", "rt", newline="") as f:
        got = {tuple(r.values()) for r in csv.DictReader(f)}
    expected = {
        (k, s, b.isoformat(), e.isoformat(), str(n))
        for (k, s), spans in runs.items()
        for b, e, n in spans
    }
    assert got == expected
    for name, f in cov["artifacts"].items():
        assert (
            digest(src / name) == f["sha256"]
            and (src / name).stat().st_size == f["bytes"]
        )
        if name.endswith(".gz"):
            assert (
                sha(gzip.decompress((src / name).read_bytes())) == f["decoded_sha256"]
            )
    assessed = []
    for mid, rows in months.items():
        d, c, y, zero = zip(*rows, strict=True)
        assessed.append(
            Assessed(
                mid, d, np.asarray(c), np.asarray(y, np.int8), np.asarray(zero, bool)
            )
        )
    return assessed, dict(
        warm_sha256=warm[-1]["raw_response_sha256"],
        target_sha256=target[-1].get("raw_response_sha256"),
        warm_hours=phases["warm"]["intended"],
        target_hours=phases["target"]["intended"],
        target=phases["target"],
        target_contiguous_runs=len(got),
        mask_days=Counter(x[-1] for x in days.values()),
        file_sha256={f: cov["artifacts"][f]["sha256"] for f in files},
    )


def serv(run, a, t):
    rows = []
    cut = run.cut
    if a == "warm_tree" and t == cut:
        rows.extend(
            (cut, "warm", r["winner"], r["parent"]) for r in run.greedy if r["strict"]
        )
    if a in run.paths and t >= cut:
        head = run.paths[a]
        for at, origin, _, new in head.installs:
            if at == t:
                rank = head.steps[origin - cut]["rank"]
                if rank["edit"] == "split":
                    rows.append(
                        (
                            origin,
                            "immediate" if a == "immediate" else "confirmed",
                            new,
                            rank["parent"],
                        )
                    )
    return rows


def compact(obj):
    return json.dumps(
        obj, separators=(",", ":"), sort_keys=True, allow_nan=False
    ).encode()


def encoded(array, dtype=">f8"):
    return np.asarray(array, dtype=dtype).tobytes()


def table_reader(stack, directory, name):
    return csv.DictReader(
        stack.enter_context(gzip.open(directory / name, "rt", newline=""))
    )


def originals(directory, blocks, runs):
    from contextlib import ExitStack

    stored = defaultdict(dict)
    err = Counter()
    totals = Counter()
    commits = {}
    with ExitStack() as stack:
        panel, shadow, service, weights = [
            table_reader(stack, directory, k + ".csv.gz")
            for k in ("panels", "shadows", "split_service", "bank_weights")
        ]
        head = (
            "scenario",
            "clock",
            "phase",
            "block",
            "month",
            "issue_time",
            "timestamp",
            "cell",
            *(f"p_{a}_{k}" for a in ARMS for k in CODES),
        )
        assert tuple(panel.fieldnames) == head
        grouped = itertools.groupby(
            panel, lambda row: (row["scenario"], row["clock"], int(row["block"]))
        )
        for s in SCENARIOS:
            for c in CLOCKS:
                r = runs[s, c]
                for t, b in enumerate(blocks[s]):
                    key = (s, c, t)
                    tag, values = next(grouped)
                    assert tag == key
                    rows = list(values)
                    n = len(b.dates)
                    assert len(rows) == n
                    q = {}
                    mo = r12.name(b.mid)
                    first = b.dates[0].isoformat()
                    for i, raw in enumerate(rows):
                        subset(
                            raw,
                            dict(
                                phase="warm" if t < r.cut else "scored",
                                month=mo,
                                issue_time=first,
                                timestamp=b.dates[i].isoformat(),
                                cell=str(b.cells[i]),
                            ),
                        )
                    hasher = hashlib.sha256()
                    arm_hash = {}
                    array = np.asarray(
                        [list(row.values())[8:] for row in rows], dtype=float
                    ).reshape((n, len(ARMS), 4))
                    for i, a in enumerate(ARMS):
                        v = array[:, i, :]
                        q[a] = v
                        ref = r.forecasts[t][a][b.cells]
                        delta = float(np.max(np.abs(v - ref)))
                        err[a] = max(err[a], delta)
                        assert (
                            delta < 5e-12
                            and np.all(v > 0)
                            and np.all(abs(v.sum(axis=1) - 1) < 1e-12)
                        ), (key, a, delta)
                        binary = encoded(v)
                        hasher.update(binary)
                        arm_hash[a] = sha(binary)
                        totals["joint_forecasts"] += n
                        if a in MODES:
                            assert np.array_equal(
                                v[:, [0, 3]], r.months[t].q[b.cells][:, [0, 3]]
                            )
                    stepbits = sha(encoded(BITS[b.cells], "i1"))
                    basehash = sha(encoded(r.months[t].q[b.cells]))
                    assert basehash == arm_hash["base"]
                    if t >= r.cut:
                        stored[s, c][t] = q
                        for bank in BANKS:
                            native = []
                            for j in range(len(r19.BANK)):
                                row = next(weights)
                                subset(
                                    row,
                                    dict(
                                        scenario=s,
                                        clock=c,
                                        block=str(t),
                                        month=mo,
                                        arm=bank,
                                        expert_index=str(j),
                                    ),
                                )
                                native.append(float(row["weight"]))
                            z = np.array(native)
                            d = float(abs(z - r.bank[t, bank]["weights"]).max())
                            assert d < 3e-10 and abs(fsum(z) - 1) < 2e-13
                            err["weights"] = max(err["weights"], d)
                            hasher.update(encoded(z))
                            totals["expert_weights"] += len(z)
                    for a in MODES:
                        head_ = r.paths.get(a)
                        step = head_.steps[t - r.cut] if head_ and t >= r.cut else None

                        def get_path(tr):
                            return r19.probabilities(
                                r.months[t].q, GRID[r19.routing(tr)]
                            )[b.cells]

                        if step and step["shadow"] is not None:
                            rev = head_.stages[t]
                            trees = (rev["inc"], rev["challenger"], rev["parent"])
                            arrs = [[] for _ in trees]
                            for dt in b.dates:
                                rr = next(shadow)
                                subset(
                                    rr,
                                    dict(
                                        scenario=s,
                                        clock=c,
                                        block=str(t),
                                        month=mo,
                                        arm=a,
                                        origin=str(rev["origin"]),
                                        shadow_index=str(step["index"]),
                                        timestamp=dt.isoformat(),
                                    ),
                                )
                                for j, (tr, k) in enumerate(
                                    zip(trees, ("inc", "nom", "parent"), strict=True)
                                ):
                                    row = [rr[k + "_" + z] for z in CODES]
                                    if tr is None:
                                        assert row == [""] * 4
                                    else:
                                        arrs[j].append(list(map(float, row)))
                            for j, tr in enumerate(trees):
                                if tr is None:
                                    continue
                                x = np.asarray(arrs[j])
                                np.testing.assert_allclose(
                                    x, get_path(tr), atol=1e-11, rtol=0
                                )
                                if j == 0:
                                    assert np.array_equal(x, q[a])
                                else:
                                    hasher.update(encoded(x))
                                totals[
                                    (
                                        "incumbent_shadow",
                                        "nominee_shadow",
                                        "split_parent_shadow",
                                    )[j]
                                ] += n
                        for number, (origin, source, tr, cf) in enumerate(
                            serv(r, a, t)
                        ):
                            arr = [[], []]
                            for dt in b.dates:
                                rr = next(service)
                                subset(
                                    rr,
                                    dict(
                                        scenario=s,
                                        clock=c,
                                        block=str(t),
                                        month=mo,
                                        arm=a,
                                        source=source,
                                        origin=str(origin),
                                        comparison_index=str(number),
                                        timestamp=dt.isoformat(),
                                    ),
                                )
                                for j, prefix in enumerate(("tree", "parent")):
                                    arr[j].append(
                                        [
                                            float(rr[prefix + "_" + state])
                                            for state in CODES
                                        ]
                                    )
                            for z, tr0 in zip(arr, (tr, cf), strict=True):
                                np.testing.assert_allclose(
                                    z, get_path(tr0), atol=1e-11, rtol=0
                                )
                                hasher.update(encoded(z))
                                totals["service_vectors"] += n
                    commits[key] = dict(
                        panel_sha256=hasher.hexdigest(),
                        arm_sha256=arm_hash,
                        original_q_sha256=basehash,
                        features_sha256=stepbits,
                    )
        assert (
            next(grouped, None)
            is next(shadow, None)
            is next(service, None)
            is next(weights, None)
            is None
        )
    for c, gap in CLOCKS.items():
        # No masked target release until cut + delay. Common warm archive includes usable singleton feedback for both banks.
        for t in range(runs["natural", c].cut + gap):
            assert commits["masked", c, t] == commits["natural", c, t]
            totals["first_release_prefix_issues"] += 1
    return stored, commits, dict(matched=totals, max_absolute_error=err)


def counts_of(m):
    p = m.patterns
    return dict(
        complete=int(m.counts.sum()),
        discordant=int(m.counts[:, 1:3].sum()),
        north_only=int(p[:, [3, 6]].sum()),
        south_only=int(p[:, [1, 2]].sum()),
        neither=int(p[:, 0].sum()),
    )


def audit_rank(note, rank, t, r, fit, gate):
    r19.rank_check(note, rank, t)
    if rank is None:
        return
    counts = Counter()
    constant = 0
    for j, u in enumerate(rank["history"]):
        m = r.months[u]
        counts.update(counts_of(m))
        # Remove complete-row aggregate-state contribution from all candidates alike.
        wp = (
            2 ** (-(len(rank["history"]) - 1 - j) / 4)
            if t == r.cut and len(rank["history"]) > 4
            else 1.0
        )
        nc = m.counts
        qq = m.q
        constant += wp * fsum(
            (
                -nc[:, 0] * np.log(qq[:, 0])
                - nc[:, 3] * np.log(qq[:, 3])
                - (nc[:, 1] + nc[:, 2]) * np.log(qq[:, 1] + qq[:, 2])
            )
        )
    k = counts["discordant"] + (counts["north_only"] + counts["south_only"]) * (
        fit == "observed"
    )
    check_values(
        note,
        rank_objective=fit,
        confirm_objective=gate,
        north_only_rows=counts["north_only"],
        south_only_rows=counts["south_only"],
        neither_rows=counts["neither"],
        score_rows=k,
        ineligible_split_candidates=rank["blocked"] * len(GRID) ** 2,
        complete_constant_loss=constant,
    )
    if fit == "observed":
        check_values(
            note,
            raw_observed_incumbent_loss=rank["losses"][rank["inc"]] + constant,
            raw_observed_winner_loss=rank["losses"][rank["winner"]] + constant,
            raw_observed_parent_loss=rank["parent_loss"] + constant
            if rank["parent"]
            else None,
        )


def components(m, cell_prob):
    mat = score_pattern(cell_prob)
    loss = fsum(mat.ravel() * m.patterns.ravel())
    disc = fsum(r19.score_matrix(cell_prob, "conditional").ravel() * m.counts.ravel())
    joint = fsum((-np.log(cell_prob)).ravel() * m.counts.ravel())
    single = fsum(mat[:, PARTIAL].ravel() * m.patterns[:, PARTIAL].ravel())
    return dict(
        complete_loss=disc,
        complete_joint_loss=joint,
        single_loss=single,
        observed_loss=loss,
    )


def note_for(r, a, t):
    if t < r.cut:
        return (None if a in BANKS else r19.leaf(r19.ZERO)), None
    if a in r.paths:
        step = r.paths[a].steps[t - r.cut]
        return step["served"], step
    return (
        None
        if a in BANKS
        else r19.leaf(r19.ZERO)
        if a == "base"
        else r.tree
        if a == "warm_tree"
        else r.warm
    ), None


def gate_of(a):
    return "observed" if a in OBS_GATE or a in ("immediate", "bank_obs") else "complete"


def issue_checks(row, r, t):
    hist = {}
    nr = Counter()
    for a, meta in row["arms"].items():
        tr, step = note_for(r, a, t)
        assert r19.treeval(meta["tree"]) == tr
        rank = step["rank"] if step else None
        fit = "observed" if a in OBS_FIT else "complete"
        gate = gate_of(a)
        audit_rank(meta["ranking"], rank, t, r, fit, gate)
        hist[a] = rank["history"] if rank else None
        if rank:
            nr.update(
                searches=1,
                candidates=rank["candidate_count"],
                eligible=rank["eligible"],
                blocked=rank["blocked"],
            )
        if step and step["shadow"] is not None:
            rv = r.paths[a].stages[t]
            assert (
                r19.treeval(meta["shadow_tree"]) == rv["challenger"]
                and r19.treeval(meta["parent_tree"]) == rv["parent"]
                and r19.treeval(meta["nominee_tree"])
                == (rv["challenger"] if rv["origin"] == t else None)
            )
            check_values(meta, review_origin=rv["origin"], shadow_index=step["index"])
        else:
            assert all(
                meta[k] is None
                for k in (
                    "shadow_tree",
                    "parent_tree",
                    "nominee_tree",
                    "review_origin",
                    "shadow_index",
                )
            )
        assert meta["pending_review_block"] == (step["active"] if step else None)
        if a == "immediate" and rank and rank["strict"]:
            z = meta["immediate_edit"]
            check_values(
                z,
                origin=t,
                block_id=t,
                effective_issue_id=t,
                edit=rank["edit"],
                predicate=rank["predicate"],
                path=list(rank["path"]),
            )
            assert (
                r19.treeval(z["incumbent_tree"]) == rank["inc"]
                and r19.treeval(z["nominee_tree"]) == rank["winner"]
                and r19.treeval(z["parent_tree"]) == rank["parent"]
            )
            nr["immediate_edits"] += 1
        else:
            assert meta["immediate_edit"] is None
        for note, (org, src, serving, cf) in zip(
            meta["service_comparisons"], serv(r, a, t), strict=True
        ):
            check_values(note, origin=org, block_id=t, source=src)
            assert (
                r19.treeval(note["tree"]) == serving
                and r19.treeval(note["parent_tree"]) == cf
            )
    return hist, nr


def release_checks(events, r, b, t, tail):
    m = r.months[t]
    mask = counts_of(m)
    tally = Counter()
    component_cache = {}

    def measured(tree):
        if tree is None:
            return None
        if tree not in component_cache:
            component_cache[tree] = components(
                m, r19.probabilities(m.q, GRID[r19.routing(tree)])
            )
        return component_cache[tree]

    counts = {name + "_count": v for name, v in mask.items()}
    yhash = sha(encoded(b.y, "i1"))
    for a, v in events.items():
        check_values(
            v,
            block_id=t,
            row_count=len(b.y),
            terminal=tail,
            feedback_sha256=yhash,
            reading_zero_count=int((b.y == 0).sum()),
            reading_one_count=int((b.y == 1).sum()),
            **counts,
        )
        check_values(v["served_scores"], **components(m, r.forecasts[t][a]))
        tally["score_receipts"] += 1
        h = r.paths.get(a)
        step = next((q for q in h.settled if q["t"] == t), None) if h else None
        if step:
            rv = h.stages[t]
            stage = v["progress"]
            ap = step["applied"]
            cf = rv["parent"]
            inc = rv["inc"]
            nom = rv["challenger"]
            old = measured(inc)
            new = measured(nom)
            par = measured(cf)
            check_values(
                stage,
                block_id=t,
                origin=rv["origin"],
                shadow_index=rv["sent"].index(t) + 1,
                used=ap,
                discarded=not ap,
                terminal=tail,
                rank_objective=h.criterion,
                confirm_objective=h.gate,
                **counts,
            )
            scalar = (
                lambda p: None
                if p is None
                else p["complete_loss"]
                + (p["single_loss"] if h.gate == "observed" else 0)
            )
            if ap:
                prefix = rv["used"][: rv["used"].index(t) + 1]
                cum = Counter()
                for j in prefix:
                    cum.update(counts_of(r.months[j]))
                check_values(
                    stage,
                    gain=step["gain"],
                    incumbent_loss=step["old"],
                    nominee_loss=step["new"],
                    parent_loss=scalar(par),
                    incumbent_observed_loss=old["observed_loss"],
                    nominee_observed_loss=new["observed_loss"],
                    parent_observed_loss=par["observed_loss"] if par else None,
                    cumulative_gain=step["total"],
                    panels_used=len(prefix),
                    **{"cumulative_" + k: v for k, v in cum.items()},
                )
                tally["used_stages"] += 1
            else:
                assert all(
                    stage[k] is None
                    for k in (
                        "gain",
                        "cumulative_gain",
                        "incumbent_loss",
                        "nominee_loss",
                        "parent_loss",
                        "parent_observed_loss",
                        "incumbent_observed_loss",
                        "nominee_observed_loss",
                    )
                )
                tally["discarded_stages"] += 1
            if step["stop"]:
                rev = v["review"]
                check_values(
                    rev,
                    reason=rv["closed"],
                    qualified=rv["closed"] == "upper",
                    terminal=tail,
                    installed=rv["effective"] is not None,
                    effective_issue_id=rv["effective"],
                    issued_issue_ids=rv["sent"],
                    discarded_issue_ids=rv["sent"][len(rv["used"]) :],
                    edit=rv["rank"]["edit"],
                    rank_objective=h.criterion,
                    confirm_objective=h.gate,
                    cumulative_gain=rv["gain"],
                    panels_used=len(rv["used"]),
                    **{"cumulative_" + k: v for k, v in cum.items()},
                )
                assert (
                    r19.treeval(rev["incumbent_tree"]) == inc
                    and r19.treeval(rev["nominee_tree"]) == nom
                    and r19.treeval(rev["parent_tree"]) == cf
                )
                for k, tr in (("incumbent", inc), ("nominee", nom), ("parent", cf)):
                    tt = (
                        [
                            components(
                                r.months[i],
                                r19.probabilities(r.months[i].q, GRID[r19.routing(tr)]),
                            )
                            for i in rv["used"]
                        ]
                        if tr
                        else []
                    )
                    check_values(
                        rev,
                        **{
                            k + "_observed_loss": fsum(z["observed_loss"] for z in tt)
                            if tr
                            else None,
                            k + "_loss": fsum(scalar(z) for z in tt) if tr else None,
                        },
                    )
                check_values(
                    rev,
                    split_gain_over_parent=rev["parent_loss"] - rev["nominee_loss"]
                    if cf
                    else None,
                )
                tally[rv["closed"]] += 1
                if rv["effective"] is not None:
                    tally["installs"] += 1
            else:
                assert v["review"] is None
        else:
            assert v["progress"] is None and v["review"] is None
        for note, (org, src, serving, cf) in zip(
            v["split_service"], serv(r, a, t), strict=True
        ):
            obj = gate_of(a)
            i = score_tree(m, serving, obj)
            j = score_tree(m, cf, obj)
            check_values(
                note,
                origin=org,
                source=src,
                block_id=t,
                terminal=tail,
                confirm_objective=obj,
                **counts,
                tree_loss=i,
                parent_loss=j,
                gain_over_parent=j - i,
                tree_observed_loss=measured(serving)["observed_loss"],
                parent_observed_loss=measured(cf)["observed_loss"],
            )
            tally["split_service"] += 1
    return tally


def event_ledger(directory, blocks, runs, issued):
    from contextlib import ExitStack

    cut = read(directory / "commission.json")
    nr = Counter()
    fingerprints = {}
    decisions = {}
    with ExitStack() as stack:
        sources = [
            map(json.loads, stack.enter_context(gzip.open(directory / name, "rt")))
            for name in (
                "issues.jsonl.gz",
                "commitments.jsonl.gz",
                "calendar_counts.jsonl.gz",
            )
        ]
        issue, chain, calendar = sources
        for s in SCENARIOS:
            for c, gap in CLOCKS.items():
                r = runs[s, c]
                B = blocks[s]
                end = len(B)
                dig = hashlib.sha256()
                prev = "0" * 64

                def event(expected):
                    nonlocal prev
                    z = next(chain)
                    check_values(z, scenario=s, clock=c, previous=prev, **expected)
                    signed = dict(z)
                    sig = signed.pop("sha256")
                    assert sha(compact(signed)) == sig
                    prev = sig
                    dig.update(compact(z))
                    return sig

                cutsc = cut.get("scenarios", cut)[s]
                sealed = cutsc.get("clocks", cutsc)[c]
                for a, z in sealed.items():
                    check_values(
                        z,
                        arrived_warm_block_ids=[m.t for m in r.history],
                        pending_warm_block_ids=list(range(len(r.history), r.cut)),
                    )
                    if a == "base" or a in BANKS:
                        assert z["root_ranking"] is None and z["warm_rankings"] == []
                        continue
                    audit_rank(
                        z["root_ranking"], r.root_rank, r.cut, r, "complete", gate_of(a)
                    )
                    assert r19.treeval(z["root_tree"]) == r.warm and r19.treeval(
                        z["tree"]
                    ) == (r.tree if a == "warm_tree" else r.warm)
                    for rec, rank in zip(
                        z["warm_rankings"],
                        r.greedy if a == "warm_tree" else (),
                        strict=True,
                    ):
                        audit_rank(rec, rank, r.cut, r, "complete", gate_of(a))
                for t, tail in itertools.chain(
                    ((t, False) for t in range(end)),
                    ((u, True) for u in range(end - gap, end)),
                ):
                    rec = next(issue)
                    due = t if tail else t - gap if t >= gap else None
                    check_values(
                        rec,
                        scenario=s,
                        clock=c,
                        kind="terminal" if tail else "issue",
                        block=t,
                        month=r12.name(B[t].mid),
                        due=due,
                    )
                    if due is not None:
                        b = B[due]
                        mask = counts_of(r.months[due])
                        check_values(
                            rec["calendar_release"],
                            block_id=due,
                            rows=len(b.dates),
                            complete=mask["complete"],
                            states=b.counts.sum(axis=0).tolist(),
                        )
                        sig = event(
                            dict(
                                kind="release",
                                origin=due,
                                terminal=tail,
                                rows=len(b.y),
                                feedback_sha256=sha(encoded(b.y, "i1")),
                                mask_sha256=sha(encoded(b.y >= 0, "u1")),
                                release_receipt_sha256=sha(compact(rec["release"])),
                            )
                        )
                        assert sig == rec["due_commit"]
                        nr.update(release_checks(rec["release"], r, b, due, tail))
                        nr["released_blocks"] += 1
                    else:
                        assert (
                            all(v is None for v in rec["release"].values())
                            and rec["due_commit"] is rec["calendar_release"] is None
                        )
                    if not tail:
                        b = B[t]
                        hist, tallies = issue_checks(rec, r, t)
                        nr.update(tallies)
                        if t == r.cut:
                            dig.update(compact(sealed))
                        sig = event(
                            dict(
                                kind="issue",
                                origin=t,
                                rows=len(b.dates),
                                history_block_ids=hist,
                                commissioned_sha256=sha(compact(sealed))
                                if t == r.cut
                                else None,
                                metadata_sha256=sha(compact(rec["arms"])),
                                **issued[s, c, t],
                            )
                        )
                        check_values(
                            rec,
                            issue_commit=sig,
                            panel_sha256=issued[s, c, t]["panel_sha256"],
                            phase="warm" if t < r.cut else "scored",
                            issue_time=b.dates[0].isoformat(),
                            pending_origins=list(range(max(0, t - gap + 1), t + 1)),
                        )
                        cal = next(calendar)
                        check_values(
                            cal, scenario=s, clock=c, block=t, month=r12.name(b.mid)
                        )
                        for name, fld in (
                            ("pooled", "overall"),
                            ("quarter", "quarter"),
                            ("month_of_year", "month"),
                        ):
                            assert sha(encoded(cal[name], ">i8")) == r.calstate[t][fld]
                        nr["issued_blocks"] += 1
                    else:
                        assert (
                            rec["pending_origins"] == list(range(t + 1, end))
                            and rec["arms"] == {}
                        )
                    dig.update(compact(rec))
                fingerprints[s, c] = dig.hexdigest()
                decisions[s, c] = {
                    a: dict(
                        confirmed=Counter(v["closed"] for v in h.reviews),
                        installed=len(h.installs),
                    )
                    for a, h in r.paths.items()
                }
        assert all(next(src, None) is None for src in sources)
    return {s: {c: fingerprints[s, c] for c in CLOCKS} for s in SCENARIOS}, dict(
        counts=nr,
        by_scenario={s: {c: decisions[s, c] for c in CLOCKS} for s in SCENARIOS},
    )


def costs(work, blocks, runs):
    """Reprice all three work phases including live buffers, score workspace and calendar queues."""
    n = [len(b.dates) for b in blocks]
    end = len(n)
    calendar = ("base", "month", "pooled", "product")
    E = len(r19.BANK)
    inspections = Counter()

    def verify_cal(name, snap, pending, issued, released):
        fixed = 72 * 4 * 8 * ({"base": 5, "month": 13, "pooled": 1, "product": 5}[name])
        pn = sum(n[t] for t in pending)
        peak = max([0] + [sum(n[max(0, i - gap + 1) : i + 1]) for i in range(issued)])
        total = sum(n[:issued])
        rows = sum(n[:released])
        valid = sum(int(b.counts.sum()) for b in blocks[:released])
        d = sum(int(b.counts[:, 1:3].sum()) for b in blocks[:released])
        exp = dict(
            issued_blocks=issued,
            issued_hours=total,
            joint_probability_values=4 * total,
            computed_pooled_state_entries=288 * issued,
            computed_group_state_entries=288 * issued * (name != "pooled"),
            product_case_values=4 * total * (name == "product"),
            releases=released,
            released_hours=rows,
            complete_updates=valid,
            discordant_updates=d,
            unavailable_pairs=rows - valid,
        )
        check_values(
            snap,
            mode=name,
            work=exp,
            pending_origins=list(pending),
            pending_bytes=pn,
            current_numeric_bytes=fixed + pn,
            fixed_state_bytes=fixed,
            peak_numeric_bytes=fixed + peak,
            arrived_complete_pairs=valid,
        )

    for c, gap in CLOCKS.items():
        run = runs[c]
        steps = work["clocks"][c]
        for label, i, u in [
            ("last_warm_issue", WARM, WARM - gap),
            ("cut_after_due_release", WARM, WARM - gap + 1),
            ("first_scored_issue", WARM + 1, WARM - gap + 1),
            ("last_scored_issue", end, end - gap),
            ("after_terminal", end, end),
        ]:
            for a in calendar:
                verify_cal(a, steps[label]["calendars"][a], range(u, i), i, u)
                inspections["calendar_snapshots"] += 1
        for a in MODES:
            model = run.paths.get(a)
            fit_obs = a in OBS_FIT
            gate_obs = gate_of(a) == "observed"
            bank = a in BANKS
            is_raw_warm = a != "base"
            pools = {k: Counter() for k in ("warm", "cut_work", "scored")}
            pending = {}
            hist = []
            archive = []
            bank_ids = []
            peaks = Counter()
            scratch = peak_cut = 0
            cut = False

            def sizes():
                pa = sum(pending.values())
                ar = sum(60 * n[j] for j in archive)
                hi = sum(60 * n[j] for j in hist)
                bs = E * 8 * len(bank_ids)
                return dict(
                    pending_payload_bytes=pa,
                    archive_bytes=ar,
                    history_bytes=hi,
                    bank_score_vector_bytes=bs,
                    state_array_bytes=pa + ar + hi + bs + E * 8 * bank,
                    pending_rows=sum(n[j] for j in pending),
                )

            def peak():
                for k, v in sizes().items():
                    peaks["peak_" + k] = max(peaks["peak_" + k], v)

            def check(key):
                rec = steps[key]["arms"][a]
                for scope, pool in pools.items():
                    assert set(pool) <= set(rec[scope])
                    expected = {k: pool[k] for k in rec[scope]}
                    assert expected == rec[scope], (
                        c,
                        a,
                        key,
                        scope,
                        {
                            k: (v, rec[scope][k])
                            for k, v in expected.items()
                            if v != rec[scope][k]
                        },
                    )
                    inspections["native_work_fields"] += len(expected)
                check_values(
                    rec,
                    **sizes(),
                    **peaks,
                    peak_cut_numeric_bytes=peak_cut,
                    peak_group_workspace_bytes=scratch,
                    bank_prior_bytes=E * 8 * bank,
                    bank_entries=E * bank,
                    bank_raw_stump_options=3146 * bank,
                    bank_unique_stump_functions=E * bank,
                    bank_stump_duplicates=(3146 - E) * bank,
                    history_block_ids=hist,
                    pending_blocks=list(pending),
                    delay=gap,
                    width=26,
                    warm_blocks=WARM,
                    terminal=key == "after_terminal",
                )
                assert (rec["bank_metadata_bytes"] > 0) == bank
                inspections["native_snapshots"] += 1

            def append(j, w):
                if len(hist) == 4:
                    hist.pop(0)
                    w["history_blocks_evicted"] += 1
                hist.append(j)
                w.update(history_blocks_appended=1, history_bytes_written=60 * n[j])

            def rank(r, w, prepare, discount):
                nonlocal scratch
                partial = (
                    sum(int(blocks[i].patterns[:, PARTIAL].sum()) for i in r["history"])
                    if fit_obs and not discount
                    else 0
                )
                e = r["discordant"] + partial
                w["ineligible_split_candidates"] += 121 * r["blocked"]
                if prepare:
                    w.update(
                        fit_constant_complete_rows=r["complete"],
                        score_offset_rows=11 * e,
                        observed_fit_single_rows=partial,
                        observed_fit_single_marginalizations=partial * 11,
                        observed_fit_compatible_state_terms=partial * 22,
                    )
                    scratch = max(scratch, e * (230 if partial else 148 + 8 * discount))
                w.update(
                    rankings=1,
                    ranked_candidates=r["candidate_count"],
                    candidate_score_rows=e * r["candidate_count"],
                    eligible_splits=r["eligible"],
                    ineligible_splits=r["blocked"],
                    distinct_partitions=r["partitions"],
                    distinct_score_partitions=r["distinct_score_partitions"],
                )
                for k, v in r["extra_work"].items():
                    if k == "workspace":
                        scratch = max(scratch, v)
                    else:
                        w[k] += v

            def release(j, tail):
                nonlocal scratch
                w = pools["warm" if j < WARM else "scored"]
                del pending[j]
                co = int(blocks[j].counts.sum())
                di = int(blocks[j].counts[:, 1:3].sum())
                counts = counts_of(run.months[j])
                ns = counts["north_only"] + counts["south_only"]
                e = di + ns * gate_obs
                w.update(
                    north_only_rows=counts["north_only"],
                    south_only_rows=counts["south_only"],
                    neither_rows=counts["neither"],
                    reading_zero_cells=int((blocks[j].y == 0).sum()),
                    reading_one_cells=int((blocks[j].y == 1).sum()),
                    served_score_panels=1,
                    feedback_digest_bytes=2 * n[j],
                )
                distinct = 1
                serving = note_for(run, a, j)[0]
                for _, _, new, old in serv(run, a, j):
                    distinct += (new != serving) + (old != serving)
                w.update(
                    release_blocks=1,
                    released_rows=n[j],
                    complete_rows=co,
                    discordant_rows=di,
                    terminal_releases=int(tail),
                )
                if model and j in model.stages:
                    ex = next(z for z in model.settled if z["t"] == j)
                    rev = model.stages[j]
                    if ex["applied"]:
                        distinct += 1 + int(
                            rev["parent"] is not None and rev["parent"] != serving
                        )
                        w.update(
                            active_comparison_single_rows=2 * ns * gate_obs,
                            active_parent_single_rows=ns
                            * gate_obs
                            * (rev["parent"] is not None),
                        )
                        w.update(
                            used_shadow_panels=1,
                            comparison_loss_rows=2 * e,
                            parent_comparison_loss_rows=e * (rev["parent"] is not None),
                        )
                        if ex["stop"]:
                            stat = {
                                "upper": "upper_crossings",
                                "lower": "lower_crossings",
                                "horizon": "horizon_stops",
                                "terminal_censored": "terminal_censored",
                            }[ex["stop"]]
                            w[stat] += 1
                            w.update(
                                confirmations=1,
                                installs=int(rev["effective"] is not None),
                                terminal_qualified_uninstalled=int(
                                    tail and ex["stop"] == "upper"
                                ),
                            )
                    else:
                        w.update(discarded_shadow_panels=1, discarded_shadow_rows=n[j])
                service_count = len(serv(run, a, j))
                w.update(
                    service_comparison_loss_rows=2 * e * service_count,
                    active_service_single_rows=2 * ns * gate_obs * service_count,
                    score_stream_evaluations=distinct,
                    score_stream_complete_joint_rows=co * distinct,
                    score_stream_discordant_rows=di * distinct,
                    score_stream_single_marginalizations=ns * distinct,
                )
                if bank:
                    if len(bank_ids) == 4:
                        bank_ids.pop(0)
                        w["bank_scores_evicted"] += 1
                    bank_ids.append(j)
                    extra_bank = ns if a == "bank_obs" else 0
                    di += extra_bank
                    w.update(
                        observed_bank_single_rows=extra_bank,
                        observed_bank_single_marginalizations=11 * extra_bank,
                        bank_dense_single_expert_rows=E * extra_bank,
                    )
                    w.update(
                        bank_score_offset_rows=di * 11,
                        split_score_projection_cells=di * 26 * 11,
                        bank_scores_appended=1,
                        bank_expert_rows_scored=di * E,
                    )
                    scratch = max(
                        scratch, di * (11 + 26) * 8 + 2 * 26 * 11 * 8 + 26 * 110 * 8
                    )
                elif not cut and is_raw_warm:
                    archive.append(j)
                    w.update(
                        warm_archive_blocks=1,
                        warm_archive_rows=n[j],
                        warm_archive_bytes=n[j] * 60,
                    )
                elif model:
                    append(j, w)
                peak()

            def route(tr, w, j, actual=False):
                nr = n[j]
                cells = blocks[j].cells
                tests = sum(
                    len(path) * int(mask[cells].sum())
                    for leaf_, path, mask, _ in r19.regions(tr)
                    if r19.isleaf(leaf_)
                )
                w.update(routed_forecast_rows=nr, routed_predicate_tests=tests)
                if actual:
                    w.update(
                        served_nonbase_leaf_rows=nr * (tr != r19.leaf(r19.ZERO)),
                        served_nonzero_offset_rows=int(
                            (r19.routing(tr)[cells] != r19.ZERO).sum()
                        ),
                    )

            peak()
            for t, num in enumerate(n):
                if t >= gap:
                    release(t - gap, False)
                if t == WARM:
                    check("cut_after_due_release")
                    w = pools["cut_work"]
                    peak_cut = sizes()["state_array_bytes"]
                    ab = 60 * sum(n[j] for j in archive)
                    if is_raw_warm and not bank:
                        w.update(
                            cut_reread_blocks=len(archive),
                            cut_reread_rows=ab // 60,
                            cut_reread_bytes=ab,
                            warm_fit_builds=1,
                        )
                        rank(run.root_rank, w, True, True)
                        if a == "warm_tree":
                            for r in run.greedy:
                                rank(r, w, False, True)
                                w.update(
                                    warm_greedy_searches=1, warm_splits=int(r["strict"])
                                )
                    w["warm_archive_released_bytes"] += ab
                    if model:
                        for j in archive[-4:]:
                            append(j, w)
                    archive = []
                    cut = True
                    peak()
                w = pools["warm" if t < WARM else "scored"]
                w.update(
                    issue_blocks=1,
                    issued_rows=num,
                    validated_features=26 * num,
                    base_read_values=4 * num,
                )
                actual = t >= WARM and is_raw_warm and not bank
                step = model.steps[t - WARM] if model and t >= WARM else None
                extra = 0
                include_served = False
                if step:
                    r = step["rank"]
                    if r:
                        hrows = sum(n[i] for i in hist)
                        w.update(
                            history_reread_blocks=len(hist),
                            history_reread_rows=hrows,
                            history_reread_bytes=60 * hrows,
                        )
                        rank(r, w, True, False)
                        if r["strict"]:
                            w[
                                "immediate_edits" if a == "immediate" else "nominations"
                            ] += 1
                    elif step["active"] is not None and step["shadow"] is None:
                        w["cap_waits"] += 1
                if actual:
                    tr = (
                        step["served"]
                        if step
                        else run.tree
                        if a == "warm_tree"
                        else run.warm
                    )
                    route(tr, w, t, True)
                    if step and step["shadow"] is not None:
                        rev = model.stages[t]
                        include_served = True
                        extra += 1
                        route(rev["challenger"], w, t)
                        if rev["parent"] and rev["parent"] != tr:
                            extra += 1
                            route(rev["parent"], w, t)
                        w.update(shadow_panels=1, shadow_rows=num)
                    for _, _, left, right in serv(run, a, t):
                        w["service_comparisons"] += 1
                        for x in (left, right):
                            if x == tr:
                                include_served = True
                            else:
                                extra += 1
                                route(x, w, t)
                if bank and t >= WARM:
                    w.update(
                        bank_weight_reads=E * len(bank_ids),
                        bank_weights_normalized=E,
                        bank_expert_rows_issued=num * E,
                        bank_row_offset_probabilities=num * 11,
                        bank_probability_contraction_cells=num * 26 * 11,
                    )
                    scratch = max(
                        scratch, num * (3 * 11 + 26) * 8 + (26 * 121 + 2 * 26 * 11) * 8
                    )
                raw = is_raw_warm if t < WARM else bool(model or bank)
                w["pending_served_bytes_added"] += 32 * num * int(not include_served)
                pending[t] = num * (58 * raw + 32 * (extra + 1))
                w["pending_payload_bytes_written"] += pending[t]
                peak()
                if t == WARM - 1:
                    check("last_warm_issue")
                if t == WARM:
                    check("first_scored_issue")
            check("last_scored_issue")
            for j in range(end - gap, end):
                release(j, True)
            check("after_terminal")
    return inspections


def counterfactual_fixture():
    rng = np.random.default_rng(682303)
    assess = []
    cells = np.arange(72)
    start = datetime(2020, 1, 1, tzinfo=r12.SEATTLE)
    for j in range(13):
        dates = tuple(start + timedelta(days=6 * j, hours=i) for i in range(72))
        y = rng.integers(0, 2, (72, 2), dtype=np.int8)
        if j >= 5:
            y[:, 0] = np.where(BITS[:, 6], 1, 0)
        assess.append(Assessed(2020 * 12 + j, dates, cells, y))
    changed = []
    count = 0
    for i, b in enumerate(assess):
        _, mask = feedback(b.y, b.dates, "masked", i >= 5)
        y = b.y.copy()
        y[~mask] = 1 - y[~mask]
        count += int(np.sum(y != b.y))
        changed.append(replace(b, y=y))
    original = blocks_from(assess, "masked", 5)
    other = blocks_from(changed, "masked", 5)
    assert count and all(
        np.array_equal(x.y, z.y) for x, z in zip(original, other, strict=True)
    )
    checked = 0
    for delay in CLOCKS.values():
        a = replay(original, delay, 5)
        b = replay(other, delay, 5)
        for t in range(len(assess)):
            assert a.calstate[t] == b.calstate[t]
            for arm in ARMS:
                assert np.array_equal(a.forecasts[t][arm], b.forecasts[t][arm])
                checked += 1
        for arm in a.paths:
            assert a.paths[arm].steps == b.paths[arm].steps
    return dict(
        altered_known_hidden_bits=count, identical_synthetic_issued_arrays=checked
    )


def intervention(assessment, blocks):
    nchanged = 0
    for t, (a, b) in enumerate(zip(assessment, blocks, strict=True)):
        _, permitted = feedback(a.y, a.dates, "masked", t >= WARM)
        alt = a.y.copy()
        hidden = (~permitted) & (alt >= 0)
        nchanged += int(hidden.sum())
        alt[hidden] = 1 - alt[hidden]
        fed, _ = feedback(alt, a.dates, "masked", t >= WARM)
        assert sha(encoded(fed, "i1")) == sha(encoded(b.y, "i1"))
    return dict(
        actual_withheld_known_bits_inverted=nchanged,
        public_masked_release_blocks_unchanged=len(blocks),
    )


def numeric_outcomes(directory, assessment, fb, original):
    from contextlib import ExitStack

    report = read(directory / "results.json")
    assert report["original_panel_sha256"] == digest(directory / "panels.csv.gz")
    tally = Counter()
    results = {}
    all_paths = {}
    for name in ("bounds_witness.csv.gz", "schedule.csv.gz", "schedule_ties.csv.gz"):
        assert report[name]["sha256"] == digest(directory / name)
    with ExitStack() as stack:
        selections, ties, witness = [
            table_reader(stack, directory, name)
            for name in (
                "schedule.csv.gz",
                "schedule_ties.csv.gz",
                "bounds_witness.csv.gz",
            )
        ]
        for s in SCENARIOS:
            for c in CLOCKS:
                choices = defaultdict(list)
                probs = defaultdict(list)
                stamps = []
                ym = []
                labels = []
                for t, b in enumerate(assessment[WARM:], WARM):
                    dates = [x.isoformat() for x in b.dates]
                    keys = [
                        [
                            hashlib.sha256(
                                f"BGT-R15-allocation-v1|{text}|{d}".encode()
                            ).digest()
                            for d in ("north", "south")
                        ]
                        for text in dates
                    ]
                    mo = r12.name(b.mid)
                    n = len(b.y)
                    feas = r19.possible(b.y)
                    common = None
                    stamps.extend(dates)
                    ym.extend([mo] * n)
                    labels.extend(b.y)
                    q = original[s, c][t]
                    for a, v in q.items():
                        probs[a].append(v)
                    for design in r19.DESIGNS:
                        for a in ARMS:
                            sel, ix, z, best = r19.plan(
                                q[a],
                                dates,
                                keys,
                                design,
                                common if design == "fixed_base_hours" else None,
                            )
                            choices[design, a].append(sel)
                            if design == "exclusive" and a == "base":
                                common = ix
                            applicable = (
                                common if design == "fixed_base_hours" else np.arange(n)
                            )
                            boundary = z[ix[-1], best[ix[-1]]]
                            selected = int((z[ix, best[ix]] == boundary).sum())
                            rec = next(ties)
                            subset(
                                rec,
                                dict(
                                    scenario=s,
                                    clock=c,
                                    month=mo,
                                    arm=a,
                                    design=design,
                                    intended_hours=str(n),
                                    scanned_hours=str(len(applicable)),
                                    direction_ties=str(
                                        int(
                                            (z[applicable, 0] == z[applicable, 1]).sum()
                                        )
                                    ),
                                    budget=str(len(ix)),
                                    score_tie_selected_at_boundary=str(selected),
                                    score_tie_unselected_at_boundary=str(
                                        int(
                                            (
                                                z[applicable, best[applicable]]
                                                == boundary
                                            ).sum()
                                        )
                                        - selected
                                    ),
                                ),
                            )
                            tally["tie_receipts"] += 1
                            gains = r19.payoff(sel, design == "marginal")
                            for rank, i in enumerate(ix, 1):
                                row = next(selections)
                                d = best[i]
                                known = min(b.y[i]) >= 0
                                state = b.y[i, 0] + 2 * b.y[i, 1]
                                values = gains[i, feas[i]]
                                lo = int(values.min())
                                hi = int(values.max())
                                subset(
                                    row,
                                    dict(
                                        scenario=s,
                                        clock=c,
                                        month=mo,
                                        arm=a,
                                        design=design,
                                        rank=str(rank),
                                        issue_time=dates[0],
                                        timestamp=dates[i],
                                        direction=DIRECTIONS[d],
                                        tie_sha256=keys[i][d].hex(),
                                        complete=str(bool(known)),
                                        feasible_states="|".join(
                                            k for k, ok in zip(CODES, feas[i]) if ok
                                        ),
                                        y_north="" if b.y[i, 0] < 0 else str(b.y[i, 0]),
                                        y_south="" if b.y[i, 1] < 0 else str(b.y[i, 1]),
                                        complete_hit=str(int(gains[i, state]))
                                        if known
                                        else "",
                                        hit_if_identified=str(lo) if lo == hi else "",
                                        hit_lower=str(lo),
                                        hit_upper=str(hi),
                                    ),
                                )
                                assert float(row["objective_p"]) == z[i, d]
                                tally["slots"] += 1
                p = {k: np.vstack(x) for k, x in probs.items()}
                ch = {k: np.concatenate(x) for k, x in choices.items()}
                y = np.asarray(labels)
                yyyymm = np.asarray(ym)
                feas = r19.possible(y)
                known = (y >= 0).all(axis=1)
                all_paths[s, c] = (p, ch)
                for family, names in [("schedule", r19.DESIGNS), ("loss", r19.LOSSES)]:
                    for k in names:
                        if family == "schedule":
                            ll, rr = ch[k, "obs"], ch[k, "complete"]
                            delta = r19.payoff(ll, k == "marginal") - r19.payoff(
                                rr, k == "marginal"
                            )
                        else:
                            delta = r19.score_matrix(p["obs"], k) - r19.score_matrix(
                                p["complete"], k
                            )
                        _, _, low, high = r19.sharp(delta, feas)
                        for i in np.flatnonzero(~known):
                            row = next(witness)
                            subset(
                                row,
                                dict(
                                    scenario=s,
                                    clock=c,
                                    month=ym[i],
                                    timestamp=stamps[i],
                                    quantity=family + "_" + k,
                                    y_north="" if y[i, 0] < 0 else str(y[i, 0]),
                                    y_south="" if y[i, 1] < 0 else str(y[i, 1]),
                                    feasible_states="|".join(
                                        code for code, ok in zip(CODES, feas[i]) if ok
                                    ),
                                    first_choice=DIRECTIONS[ll[i]]
                                    if family == "schedule" and ll[i] >= 0
                                    else "",
                                    second_choice=DIRECTIONS[rr[i]]
                                    if family == "schedule" and rr[i] >= 0
                                    else "",
                                    min_state=CODES[low[i]],
                                    max_state=CODES[high[i]],
                                ),
                            )
                            close(
                                float(row["min_delta"]), float(delta[i, low[i]]), 2e-12
                            )
                            close(
                                float(row["max_delta"]), float(delta[i, high[i]]), 2e-12
                            )
                            tally["witnesses"] += 1
                all_feedback = np.vstack([b.y for b in fb[s][WARM:]])
                rep = report["scenarios"][s]["clocks"][c]
                for mo in [None, *dict.fromkeys(ym)]:
                    ix = (yyyymm == mo) if mo else np.ones(len(y), bool)
                    sub = rep["months"][mo] if mo else rep["all"]
                    obs = y[ix]
                    given = all_feedback[ix]
                    xx = {a: v[ix] for a, v in p.items()}
                    ss = {k: v[ix] for k, v in ch.items()}
                    within_group(sub, obs, xx, ss, yyyymm[ix])
                    retained = np.asarray(
                        [
                            day_mask(d) if s == "masked" else (True, True)
                            for b in assessment[WARM:]
                            for d in b.dates
                        ]
                    )[ix]
                    zeros = np.vstack([b.zero for b in assessment[WARM:]])[ix]
                    check_availability(sub["availability"], obs, given, retained, zeros)
                    fine = {
                        a: score_pattern(v)[
                            np.arange(len(v)), 3 * (given[:, 0] + 1) + given[:, 1] + 1
                        ]
                        for a, v in xx.items()
                    }
                    for a in ARMS:
                        check_coarse(
                            sub["arms"][a]["supplied_loss"], fine[a], given, obs
                        )
                    for a, b in itertools.combinations(ARMS, 2):
                        check_coarse(
                            sub["comparisons"][a + "_minus_" + b]["supplied_loss"],
                            fine[a] - fine[b],
                            given,
                            obs,
                        )
                    tally["within_group_pairs"] += math.comb(len(ARMS), 2)
                re = rep["all"]
                results[s, c] = dict(
                    complete=re["complete_pairs"],
                    intended=re["intended_hours"],
                    budget=re["budget"],
                    primary=re["comparisons"]["obs_minus_complete"]["schedules"][
                        "exclusive"
                    ],
                    joint_loss=re["comparisons"]["obs_minus_complete"]["loss"]["joint"],
                    same_feedback_loss_difference=re["comparisons"][
                        "obs_minus_complete"
                    ]["supplied_loss"]["loss_nats"],
                )
        assert all(next(rr, None) is None for rr in (selections, ties, witness))
    costs = read(directory / "schedule_costs.json")
    assert costs["original_panel_sha256"] == digest(directory / "panels.csv.gz")
    for s, group in costs["scenarios"].items():
        for c, rec in group.items():
            for name, v in rec.items():
                assert (
                    v["calls"] == SCORE
                    and len(v["pass_ns"]) == 3
                    and min(v["pass_ns"]) > 0
                    and v["median_ns"] == statistics.median(v["pass_ns"])
                    and 0 <= v["traced_temporary"] <= v["traced_peak_above_entry"]
                )
                tally["schedule_prices"] += 1
    for c in CLOCKS:
        for mo in [None, *dict.fromkeys(ym)]:
            ix = yyyymm == mo if mo else np.ones(len(y), bool)
            obs = y[ix]
            feas = r19.possible(obs)
            who = np.flatnonzero((obs >= 0).all(axis=1))
            states = obs[who, 0] + 2 * obs[who, 1]
            all_fb = {s: np.vstack([b.y for b in fb[s][WARM:]])[ix] for s in SCENARIOS}
            rep = report["telemetry"]["clocks"][c]
            sub = rep["months"][mo] if mo else rep["all"]
            check_values(sub, intended_hours=len(obs), complete_pairs=len(who))
            for a, entry in sub["arms"].items():
                x, ref = (all_paths[s, c][0][a][ix] for s in SCENARIOS)
                check_values(
                    entry,
                    joint_forecasts_differ=int((x != ref).any(axis=1).sum()),
                    joint_material_differences=int(
                        (abs(x - ref).max(axis=1) > 1e-12).sum()
                    ),
                )
                for k in r19.LOSSES:
                    delta = r19.score_matrix(x, k) - r19.score_matrix(ref, k)
                    lo, hi, *_ = r19.sharp(delta, feas)
                    v = fsum(delta[who, states])
                    check_values(
                        entry["loss"][k],
                        observed_nats=v if len(who) else None,
                        sum_complete_delta_nats=v,
                        lower_nats=lo,
                        upper_nats=hi,
                    )
                scores = {}
                for sc, f in all_fb.items():
                    patt = 3 * (f[:, 0] + 1) + f[:, 1] + 1
                    v = score_pattern(x)[np.arange(len(obs)), patt]
                    w = score_pattern(ref)[np.arange(len(obs)), patt]
                    scores[sc] = (v, w)
                    check_coarse(entry["common_coarsened_loss"][sc], v - w, f, obs)
                check_values(
                    entry,
                    own_different_masks_delta_nats=fsum(
                        scores["masked"][0] - scores["natural"][1]
                    ),
                )
                for k in r19.DESIGNS:
                    l, r = (all_paths[sc, c][1][k, a][ix] for sc in SCENARIOS)
                    check_pair_slots(entry["schedules"][k], k, l, r, obs, feas)
                tally["between_scenario_pairs"] += 1
    return dict(
        counts=tally,
        scenarios={s: {c: results[s, c] for c in CLOCKS} for s in SCENARIOS},
    )


def check_pair_slots(rec, design, l, r, y, feas):
    known = (y >= 0).all(axis=1)
    i = np.flatnonzero(known)
    state = y[i, 0] + 2 * y[i, 1]
    left = l >= 0
    right = r >= 0

    def tally(delta):
        return (
            int(delta[i, state].sum()),
            int(np.where(feas, delta, 2).min(axis=1).sum()),
            int(np.where(feas, delta, -2).max(axis=1).sum()),
        )

    d = r19.payoff(l, design == "marginal") - r19.payoff(r, design == "marginal")
    v, lo, hi = tally(d)
    union = int((known & (left | right)).sum())
    check_values(
        rec,
        shared_slot=int((left & (l == r)).sum()),
        shared_hour=int((left & right).sum()),
        opposite_on_shared=int((left & right & (l != r)).sum()),
        first_only_hours=int((left & ~right).sum()),
        second_only_hours=int((right & ~left).sum()),
        complete_selected_union=union,
        observed_complete_hit_difference=v,
        observed_hit_difference=v if union else None,
        lower=lo,
        upper=hi,
    )
    for name, mask in [
        ("same_slot", left & (l == r)),
        ("opposite_shared_hour", left & right & (l != r)),
        ("first_only_hour", left & ~right),
        ("second_only_hour", ~left & right),
    ]:
        v, lo, hi = tally(d * mask[:, None])
        check_values(
            rec["parts"][name],
            hours=int(mask.sum()),
            complete=int((mask & known).sum()),
            observed_sum=v,
            lower=lo,
            upper=hi,
        )
    for j, di in enumerate(DIRECTIONS):
        v, lo, hi = tally(
            r19.payoff(np.where(l == j, l, -1), design == "marginal")
            - r19.payoff(np.where(r == j, r, -1), design == "marginal")
        )
        check_values(
            rec["by_direction"][di],
            complete_hit_difference=v,
            lower=lo,
            upper=hi,
            shared_slot=int(((l == j) & (r == j)).sum()),
            first_only_slot=int(((l == j) & (r != j)).sum()),
            second_only_slot=int(((r == j) & (l != j)).sum()),
        )


def check_coarse(rec, x, fb, assessed):
    def cats(y):
        return (y[:, 0] >= 0).astype(int) + 2 * (y[:, 1] >= 0)

    fc, ac = cats(fb), cats(assessed)
    names = ("neither", "north_only", "south_only", "both")

    def stats(z, sel):
        n = int(sel.sum())
        v = fsum(x[sel])
        check_values(z, hours=n, loss_nats=v, nats_per_hour=v / n if n else None)

    n = int((fc > 0).sum())
    value = fsum(x)
    check_values(
        rec,
        hours=len(x),
        any_feedback_hours=n,
        loss_nats=value,
        nats_per_intended=value / len(x),
        nats_per_hour_with_feedback=value / n if n else None,
    )
    for k, name in enumerate(names):
        stats(rec["by_feedback"][name], fc == k)
        for j, other in enumerate(names):
            stats(rec["by_assessment_and_feedback"][other][name], (ac == j) & (fc == k))


def within_group(report, y, p, choices, months):
    known = (y >= 0).all(axis=1)
    discord = known & (y[:, 0] != y[:, 1])
    feas = r19.possible(y)
    n = len(y)
    n_complete = int(known.sum())
    n_dis = int(discord.sum())
    i = np.flatnonzero(known)
    state = y[:, 0] + 2 * y[:, 1]
    s = state[known]
    check_values(
        report,
        intended_hours=n,
        complete_pairs=n_complete,
        missing_either=n - n_complete,
        complete_discordant=n_dis,
        north_only_observed=int(((y[:, 0] >= 0) & (y[:, 1] < 0)).sum()),
        south_only_observed=int(((y[:, 1] >= 0) & (y[:, 0] < 0)).sum()),
        neither_observed=int((y < 0).all(axis=1).sum()),
    )
    assert report["complete_state_counts"] == {
        code: int((s == j).sum()) for j, code in enumerate(CODES)
    }
    budget = ceiling = lower = upper = 0
    for mm in np.unique(months):
        mask = months == mm
        k = int(mask.sum()) // 10
        budget += k
        ceiling += min(k, int((mask & discord).sum()))
        lower += min(k, int((mask & ~(feas[:, 0] | feas[:, 3])).sum()))
        upper += min(k, int((mask & (feas[:, 1] | feas[:, 2])).sum()))
    check_values(
        report,
        budget=budget,
        hindsight_complete_exclusive_hits=ceiling,
        hindsight_full_exclusive_lower=lower,
        hindsight_full_exclusive_upper=upper,
    )
    mats = {a: {k: r19.score_matrix(p[a], k) for k in r19.LOSSES} for a in ARMS}
    hits = {k: r19.payoff(v, k[0] == "marginal") for k, v in choices.items()}

    def score(obs, x, k, pair):
        amount = fsum(x[i, s])
        lo, hi, *_ = r19.sharp(x, feas)
        keys = (
            ("observed_nats", "sum_complete_delta_nats", "lower_nats", "upper_nats")
            if pair
            else (
                "complete_total_nats",
                "sum_complete_nats",
                "full_lower_nats",
                "full_upper_nats",
            )
        )
        check_values(
            obs,
            **dict(
                zip(keys, (amount if n_complete else None, amount, lo, hi), strict=True)
            ),
            nats_per_complete_pair=amount / n_complete if n_complete else None,
            complete_nats_per_intended_hour=amount / n,
            nats_per_discordant_pair=amount / n_dis
            if k == "conditional" and n_dis
            else None,
        )

    for a in ARMS:
        obs = report["arms"][a]
        for k in r19.LOSSES:
            score(obs["loss"][k], mats[a][k], k, False)
        for d, di in enumerate(DIRECTIONS):
            z = p[a][:, d + 1] + p[a][:, 3]
            avail = y[:, d] >= 0
            partial = avail & ~known
            loss = np.where(y[:, d] == 1, -np.log(z), -np.log1p(-z))
            check_values(
                obs["direct_marginals"][di],
                available_labels=int(avail.sum()),
                partial_only_labels=int(partial.sum()),
                complete_labels=n_complete,
                positives_available=int((y[:, d] == 1).sum()),
                positives_partial=int((partial & (y[:, d] == 1)).sum()),
                positives_complete=int((known & (y[:, d] == 1)).sum()),
                available_loss_nats=fsum(loss[avail]) if avail.any() else None,
                partial_loss_nats=fsum(loss[partial]) if partial.any() else None,
                complete_direction_loss_nats=fsum(loss[known]) if n_complete else None,
                nats_per_available=fsum(loss[avail]) / int(avail.sum())
                if avail.any()
                else None,
            )
        for design in r19.DESIGNS:
            action = choices[design, a]
            val = hits[design, a]
            lo = np.where(feas, val, 2).min(axis=1)
            hi = np.where(feas, val, -2).max(axis=1)
            rec = obs["schedules"][design]
            for side, sub in (
                (None, rec["all"]),
                *[(d, rec["by_direction"][di]) for d, di in enumerate(DIRECTIONS)],
            ):
                pick = action >= 0 if side is None else action == side
                j = np.flatnonzero(pick)
                v = np.flatnonzero(pick & known)
                a_ = action[j]
                valid_action = action[v]
                z = state[v]
                check_values(
                    sub,
                    shifts=len(j),
                    complete_shifts=len(v),
                    incomplete_shifts=len(j) - len(v),
                    complete_hits=int(val[v, z].sum()),
                    identified_hits=int(lo[j].sum()),
                    identified_zero=int((hi[j] == 0).sum()),
                    unresolved=int((lo[j] != hi[j]).sum()),
                    possible_hits_upper=int(hi[j].sum()),
                    predicted_hits=fsum(
                        p[a][j, 1 + a_] + (p[a][j, 3] if design == "marginal" else 0.0)
                    ),
                    both_quiet=int((z == 0).sum()),
                    both_busy=int((z == 3).sum()),
                    selected_direction_only=int((z == 1 + valid_action).sum()),
                    missed_opposite_only=int((z == 2 - valid_action).sum()),
                )
    for a, b in itertools.combinations(ARMS, 2):
        rec = report["comparisons"][a + "_minus_" + b]
        for k in r19.LOSSES:
            score(rec["loss"][k], mats[a][k] - mats[b][k], k, True)
        check_values(
            rec,
            joint_forecasts_differ=int((p[a] != p[b]).any(axis=1).sum()),
            joint_material_differences=int(
                (abs(p[a] - p[b]).max(axis=1) > 1e-12).sum()
            ),
        )
        for design in r19.DESIGNS:
            l = choices[design, a]
            r = choices[design, b]
            d = hits[design, a] - hits[design, b]
            left = l >= 0
            right = r >= 0
            cats = {
                "same_slot": left & (l == r),
                "opposite_shared_hour": left & right & (l != r),
                "first_only_hour": left & ~right,
                "second_only_hour": right & ~left,
            }
            lo = np.where(feas, d, 2).min(axis=1)
            hi = np.where(feas, d, -2).max(axis=1)
            sub = rec["schedules"][design]
            check_values(
                sub,
                shared_slot=int(cats["same_slot"].sum()),
                shared_hour=int((left & right).sum()),
                opposite_on_shared=int(cats["opposite_shared_hour"].sum()),
                first_only_hours=int(cats["first_only_hour"].sum()),
                second_only_hours=int(cats["second_only_hour"].sum()),
                complete_selected_union=int(((left | right) & known).sum()),
                observed_complete_hit_difference=int(d[i, s].sum()),
                has_complete_selected_union=bool(((left | right) & known).any()),
                observed_hit_difference=int(d[i, s].sum())
                if ((left | right) & known).any()
                else None,
                lower=int(lo.sum()),
                upper=int(hi.sum()),
            )
            for name, cat in cats.items():
                known_cat = np.flatnonzero(cat & known)
                check_values(
                    sub["parts"][name],
                    hours=int(cat.sum()),
                    complete=len(known_cat),
                    observed_sum=int(d[known_cat, state[known_cat]].sum()),
                    lower=int(lo[cat].sum()),
                    upper=int(hi[cat].sum()),
                )
            for j, side in enumerate(DIRECTIONS):
                aonly = np.where(l == j, l, -1)
                bonly = np.where(r == j, r, -1)
                delta = r19.payoff(aonly, design == "marginal") - r19.payoff(
                    bonly, design == "marginal"
                )
                lmin, lmax, *_ = r19.sharp(delta, feas)
                check_values(
                    sub["by_direction"][side],
                    complete_hit_difference=int(delta[i, s].sum()),
                    lower=int(lmin),
                    upper=int(lmax),
                    shared_slot=int(((l == j) & (r == j)).sum()),
                    first_only_slot=int(((l == j) & (r != j)).sum()),
                    second_only_slot=int(((r == j) & (l != j)).sum()),
                )
    return report["comparisons"]["obs_minus_complete"]


def isolated_canary(directory):
    """Replay the sealed masked worker with an altered evaluator file planted at the denied path."""
    import os
    import shutil
    import subprocess
    import tempfile

    lock = read(HERE / "implementation_lock.json")
    src = HERE / "source"
    entry = HERE.relative_to(ROOT)
    mutations = 0
    plain = io.StringIO(newline="")
    with gzip.open(src / "assessment.csv.gz", "rt", newline="") as f:
        records = csv.DictReader(f)
        w = csv.DictWriter(plain, fieldnames=records.fieldnames, lineterminator="\n")
        w.writeheader()
        for row in records:
            date = datetime.fromisoformat(row["timestamp"])
            if date.year == 2026:
                for k, allow in zip(("north", "south"), day_mask(date)):
                    if not allow and row[k] != "":
                        row[k] = str(1 - int(row[k]))
                        row[k + "_count"] = "25" if row[k] == "1" else "0"
                        mutations += 1
            w.writerow(row)
    poison = plain.getvalue().encode()
    src_hash = sha(gzip.decompress((src / "assessment.csv.gz").read_bytes()))
    poison_hash = sha(poison)
    assert mutations > 0 and src_hash != poison_hash
    with tempfile.TemporaryDirectory(prefix="r20-verified-inputs-") as private:
        stage = Path(private)
        outputs = stage / "output"
        inputs = list(lock["runtime_modules"])
        with ZipFile(HERE / "execution_files.zip") as z:
            for name in inputs:
                dest = stage / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(z.read(name))
                assert digest(dest) == lock["sha256"][name]
        shutil.copyfile(src / "feedback_masked.csv.gz", stage / "feedback.csv.gz")
        (stage / "assessment.csv.gz").write_bytes(gzip.compress(poison, mtime=0))
        (stage / "counter_raw.csv.gz").write_bytes(
            gzip.compress(b"withheld raw canary", mtime=0)
        )
        (stage / "alternate_scenario_feedback.csv.gz").write_bytes(
            gzip.compress(b"withheld alternate scenario canary", mtime=0)
        )
        config = dict(
            inputs=[*inputs, "feedback.csv.gz"],
            module=str(entry / "worker.py"),
            scenario="masked",
            action="issue",
            arguments=[
                "--feedback",
                str(stage / "feedback.csv.gz"),
                "--output-dir",
                str(outputs),
                "--scenario",
                "masked",
            ],
        )
        (stage / "boundary_config.json").write_text(json.dumps(config))
        env = {
            k: os.environ[k]
            for k in ("PATH", "LANG", "LC_ALL", "SYSTEMROOT")
            if k in os.environ
        }
        env.update(
            {
                k: "1"
                for k in (
                    "VECLIB_MAXIMUM_THREADS",
                    "OMP_NUM_THREADS",
                    "OPENBLAS_NUM_THREADS",
                    "MKL_NUM_THREADS",
                )
            }
        )
        subprocess.run(
            [sys.executable, "-I", "-B", str(stage / entry / "isolate.py")],
            cwd=stage,
            env=env,
            check=True,
            stdout=subprocess.PIPE,
        )
        rec = read(outputs / "worker_receipt.json")
        recorded = read(directory / "execution_receipt.json")["scenario_receipts"][
            "masked"
        ]
        assert rec == recorded
        for name, v in rec["sha256"].items():
            assert digest(outputs / name) == v
        bound = read(outputs / "boundary.json")
        assert bound == read(directory / "boundary.json")["scenarios"]["masked"]
    return dict(
        changed_known_assessment_bits=mutations,
        clean_assessment_decoded_sha256=src_hash,
        mutated_assessment_decoded_sha256=poison_hash,
        verified_unchanged_native_artifacts=len(rec["sha256"]),
        native_masked_fingerprints=rec["forecast_fingerprints"],
        denied_planted_files=bound["denied_data_probes"],
    )


def resource_receipts(directory, fb):
    lock = read(HERE / "implementation_lock.json")
    data = read(directory / "timing.json")["scenarios"]
    prices = read(directory / "standalone_costs.json")
    work = read(directory / "work.json")["scenarios"]
    proof = Counter()
    assert prices["execution_receipt_sha256"] == digest(
        directory / "execution_receipt.json"
    )
    see = read(directory / "boundary.json")["scenarios"]
    for s in SCENARIOS:
        n = [len(b.y) for b in fb[s]]
        times = data[s]
        cost = prices["scenarios"][s]["clocks"]
        W = work[s]
        assert len(times["passes"]) == 3
        for action, record in [("issue", see[s]), ("price", prices["boundary"][s])]:
            check_values(
                record,
                scenario=s,
                action=action,
                unexpected_denials=[],
                isolated_interpreter=True,
            )
            allowed = (
                set(lock["runtime_modules"])
                | {"feedback.csv.gz"}
                | ({"expectations.json"} if action == "price" else set())
            )
            assert (
                set(record["allowed_project_inputs"]) == allowed
                and "feedback.csv.gz" in record["opened_project_inputs"]
                and set(record["opened_project_inputs"]) <= allowed
            )
            assert set(record["denied_data_probes"]) == {
                "assessment.csv.gz",
                "counter_raw.csv.gz",
                "alternate_scenario_feedback.csv.gz",
            }
            assert all(
                name.endswith(".py") or name in ("feedback.csv.gz", "expectations.json")
                for name in allowed
            )
            proof["isolated_workers"] += 1
        for j, (b, gr) in enumerate(zip(fb[s], W["calendar_grids"], strict=True)):
            check_values(
                gr,
                block=j,
                month=r12.name(b.mid),
                intended_hours=n[j],
                feature_bytes=26 * n[j],
                cell_bytes=n[j],
                ambiguous=int(b.dates[0].month == 11),
                nonexistent=int(b.dates[0].month == 3),
            )
        for c, gap in CLOCKS.items():
            ops = dict(
                construct=[],
                warm_issue=n[:WARM],
                warm_release=n[:WARM],
                cut_issue=n[WARM : WARM + 1],
                scored_issue=n[WARM + 1 :],
                scored_release=n[WARM:-gap],
                terminal_release=n[-gap:],
            )
            times_c = []
            for p, pass_ in enumerate(times["passes"]):
                assert pass_["order"] == list(
                    MODES[3 * p :] + MODES[: 3 * p]
                ) and pass_["clock_order"] == (
                    list(reversed(CLOCKS)) if p == 1 else list(CLOCKS)
                )
                native = pass_["clocks"][c]
                assert set(native["elapsed_ns"]) == set(MODES) | {
                    "calendar_" + a for a in ("base", "month", "pooled", "product")
                }
                times_c.append(native["elapsed_ns"])
                for a, v in native["elapsed_ns"].items():
                    for op, rows in ops.items():
                        assert (
                            native["calls"][a][op]
                            == (1 if op == "construct" else len(rows))
                            and native["cases"][a][op] == sum(rows)
                            and v[op] > 0
                        )
                        proof["timed_operation_arithmetic"] += 1
                    if a in MODES:
                        assert (
                            0 < native["cut_commission_subset_ns"][a] <= v["cut_issue"]
                        )
            for a, med in times["medians"][c].items():
                assert med == {
                    op: statistics.median(x[a][op] for x in times_c) for op in ops
                }
            end = W["clocks"][c]["after_terminal"]
            for a, entry in cost[c].items():
                batches = entry["passes_ns"]
                assert len(batches) == 3 and all(
                    set(b) == set(ops) and min(b.values()) > 0 for b in batches
                )
                assert entry["median_ns"] == {
                    op: statistics.median(b[op] for b in batches) for op in ops
                }
                branch = end["arms"][a] if a in MODES and a != "base" else {}
                cal = end["calendars"][
                    a if a in ("pooled", "product", "month") else "base"
                ]
                check_values(
                    entry,
                    calendar_peak_numeric_bytes=cal["peak_numeric_bytes"],
                    head_peak_numeric_bytes=branch.get("peak_state_array_bytes", 0),
                    head_peak_group_workspace_bytes=branch.get(
                        "peak_group_workspace_bytes", 0
                    ),
                )
                for key, op, denom in [
                    (
                        "median_scored_issue_us_per_hour",
                        ("cut_issue", "scored_issue"),
                        sum(n[WARM:]),
                    ),
                    (
                        "median_post_cut_issue_us_per_hour",
                        ("scored_issue",),
                        sum(n[WARM + 1 :]),
                    ),
                    (
                        "median_scored_release_us_per_hour",
                        ("scored_release", "terminal_release"),
                        sum(n[WARM:]),
                    ),
                ]:
                    assert (
                        statistics.median(sum(v[k] for k in op) for v in batches)
                        / (1000 * denom)
                        == entry[key]
                    )
                tr = entry["trace"]
                assert (
                    0
                    <= tr["temporary_above_endpoints_bytes"]
                    <= tr["over_entry_bytes"]
                    <= tr["total_traced_bytes"]
                )
                proof["standalone_prices"] += 1
    for name, size in read(directory / "audit_storage.json")["file_bytes"].items():
        assert (directory / name).stat().st_size == size
    return proof


def check_availability(rec, y, fb, retained, zeros):
    names = ("neither", "north_only", "south_only", "both")

    def cats(v):
        return (v[:, 0] >= 0).astype(int) + 2 * (v[:, 1] >= 0)

    ac, fc = cats(y), cats(fb)
    check_values(
        rec,
        hours=len(y),
        assessment={k: int((ac == i).sum()) for i, k in enumerate(names)},
        feedback={k: int((fc == i).sum()) for i, k in enumerate(names)},
        cross={
            k: {
                name: int(((ac == i) & (fc == j)).sum()) for j, name in enumerate(names)
            }
            for i, k in enumerate(names)
        },
    )
    for i, k in enumerate(DIRECTIONS):
        known = y[:, i] >= 0
        allow = retained[:, i]
        supplied = fb[:, i] >= 0
        check_values(
            rec["by_direction"][k],
            assessment_known=int(known.sum()),
            naturally_unknown=int((~known).sum()),
            assessment_busy=int((y[:, i] == 1).sum()),
            recorded_zero=int(zeros[:, i].sum()),
            supplied_known=int(supplied.sum()),
            supplied_busy=int((fb[:, i] == 1).sum()),
            supplied_recorded_zero=int((supplied & zeros[:, i]).sum()),
            withheld_known=int((known & ~allow).sum()),
            suppressed_already_unknown=int((~known & ~allow).sum()),
            retained_but_unknown=int((~known & allow).sum()),
        )


def custody(directory):
    reg = HERE / "protocol_lock.json"
    src = HERE / "source/source_lock.json"
    source_impl = src.parent / "implementation_lock.json"
    model = ROUND / "prototype/model_lock.json"
    impl = HERE / "implementation_lock.json"
    service = HERE / "service_analysis_lock.json"
    locks = (reg, src, source_impl, model, impl, service)
    for path in locks:
        for k, v in read(path)["sha256"].items():
            assert digest(ROOT / k) == v, (path, k)
    assert (
        digest(impl)
        == "60d6c2e6f9948b73ab755de018fa092c22341bd48929f4ed3327e962d020cabf"
    )
    seal = read(impl)
    check_values(
        seal,
        registration_sha256=digest(reg),
        source_lock_sha256=digest(source_impl),
        model_lock_sha256=digest(model),
        model_package_sha256=digest(ROUND / "prototype/shared_model.zip"),
        package_sha256=digest(HERE / "execution_files.zip"),
    )
    with ZipFile(HERE / "execution_files.zip") as z:
        assert set(seal["runtime_modules"]) <= set(z.namelist()) and all(
            sha(z.read(name)) == seal["sha256"][name] for name in z.namelist()
        )
    original = read(directory / "execution_receipt.json")
    check_values(
        original,
        status="passed",
        identical_passes=3,
        implementation_lock_sha256=digest(impl),
        protocol_lock_sha256=digest(reg),
    )
    for k, v in original["sha256"].items():
        assert digest(directory / k) == v
    acquired = read(src.parent / "source_receipt.json")
    check_values(
        acquired,
        source_lock_sha256=digest(src),
        evaluation_protocol_lock_sha256=digest(reg),
    )
    dates = [
        read(src)["sealed_utc"],
        read(reg)["locked_utc"],
        acquired["request_started_utc"],
        acquired["file_received_utc"],
        acquired["preserved_utc"],
        read(source_impl)["sealed_utc"],
        seal["locked_utc"],
        original["started_utc"],
        original["finished_utc"],
    ]
    assert list(map(datetime.fromisoformat, dates)) == sorted(
        map(datetime.fromisoformat, dates)
    )
    assert datetime.fromisoformat(read(model)["locked_utc"]) <= datetime.fromisoformat(
        seal["locked_utc"]
    )
    domain = read(directory / "domain.json")
    assert [r19.treeval(v) for v in domain["bank_entries"]] == list(r19.BANK)
    check_values(
        domain,
        arms=list(ARMS),
        offsets=GRID.tolist(),
        state_order=list(CODES),
        raw_stumps=3146,
        raw_plus_base=3147,
        distinct_stump_functions=2871,
        predicates=[f"hour>={h}" for h in range(1, 24)]
        + ["weekday", "Saturday", "Sunday"],
    )
    for s, wr in original["scenario_receipts"].items():
        check_values(
            wr,
            scenario=s,
            identical_passes=3,
            feedback_sha256=digest(src.parent / f"feedback_{s}.csv.gz"),
            forecast_fingerprints=original["forecast_fingerprints"][s],
        )
    repeat = read(directory / "reproduction.json")
    assert repeat["verified"] and repeat["original_execution_receipt_sha256"] == digest(
        directory / "execution_receipt.json"
    )
    other = repeat["second_execution_receipt"]
    same = repeat["byte_identical_sha256"]
    assert other["forecast_fingerprints"] == original["forecast_fingerprints"] and set(
        original["deterministic"]
    ) <= set(same)
    for k, v in same.items():
        assert digest(directory / k) == v and (
            k not in original["deterministic"]
            or other["sha256"][k] == v == original["sha256"][k]
        )
    return original, dict(
        locks={str(p.relative_to(ROUND)): digest(p) for p in locks},
        registered_input_digests=sum(len(read(p)["sha256"]) for p in locks),
        implementation_members=len(seal["sha256"]),
        original_execution_sha256=digest(directory / "execution_receipt.json"),
        results_sha256=digest(directory / "results.json"),
        reproduction_sha256=digest(directory / "reproduction.json"),
        identical_reproduction_artifacts=len(same),
    )


def check_mechanism(directory, blocks, runs):
    rec = read(directory / "mechanism.json")
    for k, v in (rec["ledger_sha256"] | rec["output_sha256"]).items():
        assert digest(directory / k) == v
    for s, v in rec["feedback_sha256"].items():
        assert digest(HERE / "source" / f"feedback_{s}.csv.gz") == v
    streams = {}
    for k, n in rec["output_rows"].items():
        with (directory / k).open(newline="") as f:
            streams[k] = list(csv.DictReader(f))
        assert len(streams[k]) == n

    def compare(row, **fields):
        for k, v in fields.items():
            if isinstance(v, (float, np.floating)):
                close(float(row[k]), v, 2e-8)
            else:
                assert row[k] == ("" if v is None else str(v)), (k, row[k], v)

    for s in SCENARIOS:
        for c in CLOCKS:
            r = runs[s, c]
            b = blocks[s]
            end = len(b)

            @lru_cache(None)
            def metric(t, tr):
                m = r.months[t]
                d = components(m, r19.probabilities(m.q, GRID[r19.routing(tr)]))
                return dict(
                    complete=d["complete_loss"],
                    single=d["single_loss"],
                    joint=d["complete_joint_loss"],
                    coarsened=d["observed_loss"],
                    observed=d["complete_loss"] + d["single_loss"],
                )

            def span(row, tag, ids, old, new):
                x = Counter()
                x["months"] = len(ids)
                x["intended"] = sum(len(b[t].y) for t in ids)
                for t in ids:
                    x.update(counts_of(r.months[t]))
                for k in ("complete", "single", "joint", "coarsened", "observed"):
                    x[k + "_gain"] = fsum(
                        metric(t, old)[k] - metric(t, new)[k] for t in ids
                    )
                for k in (
                    "complete",
                    "discordant",
                    "north_only",
                    "south_only",
                    "neither",
                ):
                    x.setdefault(k, 0)
                compare(row, **{tag + "_" + k: v for k, v in x.items()})

            for a in [*GATES, "immediate", "base", "warm_root", "warm_tree"]:
                h = r.paths.get(a)
                scoped = lambda f: [
                    x
                    for x in streams[f]
                    if (x["scenario"], x["clock"], x["arm"]) == (s, c, a)
                ]
                init = (
                    r.tree
                    if a == "warm_tree"
                    else r19.leaf(r19.ZERO)
                    if a == "base"
                    else r.warm
                )
                edits = (
                    {at: (org, old, new) for at, org, old, new in h.installs}
                    if h
                    else {}
                )
                changes = sorted({r.cut, *edits})
                gate = gate_of(a)
                for row, t, u in zip(
                    scoped("state_runs.csv"), changes, (*changes[1:], end), strict=True
                ):
                    _, old, new = edits.get(t, (None, init, init))
                    compare(row, start=t, end=u - 1, leaves=r19.leaves(new))
                    assert (
                        r19.treeval(json.loads(row["tree"])) == new
                        and r19.treeval(json.loads(row["previous_tree"])) == old
                    )
                    span(row, "service", range(t, u), old, new)
                    span(row, "suffix", range(t, end), old, new)
                reports = scoped("review_service.csv")
                revs = {x["origin"]: x for x in h.reviews} if h else {}
                assert len(reports) == (
                    len(edits) if a == "immediate" else len(revs)
                ) and len({v["origin"] for v in reports}) == len(reports)
                for row in reports:
                    org = int(row["origin"])
                    rv = revs.get(org)
                    t = rv["effective"] if rv else org
                    old = h.steps[org - r.cut]["rank"]["inc"]
                    new = h.steps[org - r.cut]["rank"]["winner"]
                    u = (
                        next((j for j in changes if j > t), end)
                        if t is not None
                        else end
                    )
                    compare(
                        row,
                        effective=t,
                        reason=rv["closed"] if rv else "immediate",
                        installed=t is not None,
                        issued=len(rv["sent"]) if rv else 0,
                        used=len(rv["used"]) if rv else 0,
                        discarded=len(rv["sent"]) - len(rv["used"]) if rv else 0,
                        gain=rv["gain"] if rv else None,
                    )
                    span(row, "service", range(t, u) if t is not None else (), old, new)
                    span(
                        row, "suffix", range(t, end) if t is not None else (), old, new
                    )
                for row in scoped("stage_service.csv"):
                    t = int(row["block"])
                    rv = h.stages[t]
                    ex = next(ex for ex in h.settled if ex["t"] == t)
                    old, new = metric(t, rv["inc"]), metric(t, rv["challenger"])
                    compare(
                        row,
                        origin=rv["origin"],
                        used=ex["applied"],
                        terminal=ex["terminal"],
                        confirmation_gain=ex["gain"],
                        complete_gain=old["complete"] - new["complete"],
                        singleton_gain=old["single"] - new["single"],
                        coarsened_gain=old["coarsened"] - new["coarsened"],
                        **counts_of(r.months[t]),
                    )
                expected_fits = {}
                if a != "base":
                    expected_fits["warm_root", r.cut, 0] = r.root_rank
                if a == "warm_tree":
                    expected_fits.update(
                        {("warm", r.cut, j): rank for j, rank in enumerate(r.greedy, 1)}
                    )
                if h:
                    expected_fits.update(
                        {
                            ("scored", step["t"], 0): step["rank"]
                            for step in h.steps
                            if step["rank"]
                        }
                    )
                for row in scoped("fit_support.csv"):
                    ph = row["phase"]
                    j = int(row["block"])
                    z = expected_fits.pop((ph, j, int(row["step"])))
                    objective = (
                        "observed" if ph == "scored" and a in OBS_FIT else "complete"
                    )
                    count = Counter()
                    for u in z["history"]:
                        count.update(counts_of(r.months[u]))
                    effective = count["discordant"] + (
                        count["north_only"] + count["south_only"]
                    ) * (objective == "observed")
                    assert json.loads(row["history"]) == z["history"]
                    compare(
                        row,
                        rank_objective=objective,
                        rank_complete_rows=count["complete"],
                        rank_discordant_rows=count["discordant"],
                        rank_north_only_rows=count["north_only"],
                        rank_south_only_rows=count["south_only"],
                        rank_neither_rows=count["neither"],
                        scored_rows=effective,
                        ineligible_split_candidates=121 * z["blocked"],
                        ineligible_splits=z["blocked"],
                        eligible_splits=z["eligible"],
                        distinct_discordant_partitions=z["partitions"],
                        distinct_score_partitions=z["distinct_score_partitions"],
                        candidate_count=z["candidate_count"],
                        edit=z["edit"],
                        strict=z["strict"],
                        history_gain=z["losses"][z["inc"]] - z["losses"][z["winner"]],
                    )
                assert not expected_fits
                for row in scoped("split_parent.csv"):
                    t = int(row["origin"])
                    src = row["source"]
                    candidate = r19.treeval(json.loads(row["split"]))
                    rank = (
                        next(z for z in r.greedy if z["winner"] == candidate)
                        if src == "warm"
                        else h.steps[t - r.cut]["rank"]
                    )
                    parent = rank["parent"]
                    assert r19.treeval(json.loads(row["parent"])) == parent
                    mask = next(
                        z[2] for z in r19.regions(rank["inc"]) if z[1] == rank["path"]
                    )
                    dis = sum(
                        (
                            r.months[j].counts[:, 1:3].sum(axis=1)
                            for j in rank["history"]
                        ),
                        np.zeros(72, int),
                    )
                    low = mask & (BITS[:, rank["predicate"]] == 0)
                    hi = mask & ~low
                    at = t if src in ("immediate", "warm") else revs[t]["effective"]
                    compare(
                        row,
                        historical_discordant_low=int(dis[low].sum()),
                        historical_discordant_high=int(dis[hi].sum()),
                        historical_gain_vs_parent=rank["parent_loss"]
                        - rank["losses"][candidate],
                        first_service=at,
                        gain_vs_parent=metric(at, parent)[gate]
                        - metric(at, candidate)[gate]
                        if at is not None
                        else None,
                        coarsened_gain_vs_parent=metric(at, parent)["coarsened"]
                        - metric(at, candidate)["coarsened"]
                        if at is not None
                        else None,
                    )
    return dict(
        file_rows=rec["output_rows"],
        mechanism_sha256=digest(directory / "mechanism.json"),
    )


def main():
    cli = argparse.ArgumentParser(
        description=__doc__,
        epilog="Use --output verification.json for a deterministic receipt. The masked canary makes a temporary offline replay from the sealed package.",
    )
    cli.add_argument(
        "--directory",
        type=Path,
        default=HERE,
        help="original output ledgers and receipts",
    )
    cli.add_argument(
        "--output",
        type=Path,
        help="write the final receipt at this path; defaults to stdout",
    )
    cli.add_argument(
        "--fixtures-only",
        action="store_true",
        help="only run fabricated likelihood, support and hidden-assessment perturbations",
    )
    args = cli.parse_args()
    d = args.directory
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    synthetic = fixtures() | counterfactual_fixture()
    if args.fixtures_only:
        print(json.dumps(synthetic, indent=2))
        return
    receipt = dict(
        verified=True,
        verifier_sha256=digest(Path(__file__)),
        prior_independent_verifier_sha256=digest(PREV),
        synthetic=synthetic,
    )
    official, receipt["custody"] = custody(d)
    assessment, receipt["source"] = public_source()
    fb = {s: blocks_from(assessment, s, WARM) for s in SCENARIOS}
    receipt["mask_intervention"] = intervention(assessment, fb["masked"])
    runs = {(s, c): replay(fb[s], gap) for s in SCENARIOS for c, gap in CLOCKS.items()}
    observed, commitments, receipt["forecasts"] = originals(d, fb, runs)
    fps, receipt["events"] = event_ledger(d, fb, runs, commitments)
    assert fps == official["forecast_fingerprints"]
    receipt["forecast_fingerprints"] = fps
    w = read(d / "work.json")["scenarios"]
    receipt["native_work"] = {
        s: costs(w[s], fb[s], {c: runs[s, c] for c in CLOCKS}) for s in SCENARIOS
    }
    receipt["mechanism"] = check_mechanism(d, fb, runs)
    receipt["resources"] = resource_receipts(d, fb)
    receipt["outcomes"] = numeric_outcomes(d, assessment, fb, observed)
    receipt["isolated_native_perturbation"] = isolated_canary(d)
    receipt["scope"] = (
        "Native perturbation and recorded Python file-open isolation apply to the sealed trusted program. Independent reconstruction used the two frozen raw editions and only scenario-specific first-due releases. Timings and traced allocations were checked for arithmetic and provenance. No complete target pair permits an observed full-state result."
    )
    content = json.dumps(receipt, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(content)
    else:
        sys.stdout.write(content)


if __name__ == "__main__":
    main()
