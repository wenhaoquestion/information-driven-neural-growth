"""Reconstruct Seattle's release-clock models directly from the four pinned raw CSV editions.

Run from the project root with
.venv/bin/python -B research/growth_coordination_20261120/round_12/evaluation/verify.py
and add --output PATH to save the JSON receipt. Use --fixtures-only for a data-free run.
"""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from functools import lru_cache
import gzip
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import statistics
import sys
from zoneinfo import ZoneInfo
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
ROOT = COORD.parents[1]
HOUR = timedelta(hours=1)
SEATTLE = ZoneInfo("America/Los_Angeles")
AXIS = (0,) * 23 + (1,) * 11 + (2,) * 3
PAIRS = [(i, j) for i, j in itertools.combinations(range(37), 2) if AXIS[i] != AXIS[j]]
OFFSETS = (-1.0, -0.5, 0.5, 1.0)
DECAY = 2.0 ** (-0.25)
THRESHOLD = math.log(10.0)
K = 1 + 4 * len(PAIRS)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def close(a, b, tol=1e-9):
    assert math.isfinite(a) and math.isfinite(b) and abs(a - b) <= tol, (a, b, tol)


def subset(actual, expected):
    for k, v in expected.items():
        assert actual[k] == v, (k, actual[k], v)


def integer(value):
    try:
        v = Decimal(value)
    except (InvalidOperation, ValueError):
        return None
    return int(v) if v.is_finite() and v >= 0 and v == v.to_integral_value() else None


def month_id(year, month):
    return 12 * year + month - 1


def name(i):
    y, m = divmod(i, 12)
    return f"{y:04d}-{m + 1:02d}"


@dataclass
class Block:
    mid: int
    dates: list
    cells: np.ndarray
    outcome: np.ndarray
    counts: np.ndarray


def archives(through_warm=False):
    editions = [
        (COORD / "round_09/evaluation/new_source", 2017, 2021),
        (COORD / "round_10/evaluation/source", 2021, 2023),
        (COORD / "round_11/evaluation/source", 2023, 2025),
    ]
    if not through_warm:
        editions.append((HERE / "source", 2025, 2026))
    by_wall = defaultdict(set)
    rows = Counter()
    hashes = []
    fields = ["date", "fremont_bridge", "fremont_bridge_nb", "fremont_bridge_sb"]
    for folder, start, end in editions:
        receipt = json.loads((folder / "source_receipt.json").read_bytes())
        path = folder / receipt["preserved_file"]
        assert digest(path) == receipt["gzip_sha256"]
        raw = gzip.decompress(path.read_bytes())
        sha = hashlib.sha256(raw).hexdigest()
        hashes.append(sha)
        assert sha == receipt["raw_response_sha256"]
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
        assert reader.fieldnames == fields
        for row in reader:
            wall = datetime.fromisoformat(row["date"])
            assert start <= wall.year < end and not any(
                (wall.minute, wall.second, wall.microsecond, wall.tzinfo)
            )
            by_wall[wall].add(tuple(row[k] for k in fields[1:]))
            rows[start] += 1
        assert 0 < rows[start] < 100000
    assert hashes[:3] == [
        "8ebc6a71748d1e3881ebe4f2f9860964c8eaae44a1141588d18181c497c8d1e5",
        "7862f523545d6a8b86c0765ab6e01e457f0569777f80d10f4aa2b94aed11e58d",
        "2664a446472baf3fd4fdb9183485ec04fae6d6fd633eab106c56e254e0da0c6c",
    ]
    return by_wall, hashes


def panels(through_warm=False):
    raw, hashes = archives(through_warm)
    start = datetime(2017, 1, 1, tzinfo=SEATTLE).astimezone(timezone.utc)
    end = datetime(2025 if through_warm else 2026, 1, 1, tzinfo=SEATTLE).astimezone(
        timezone.utc
    )
    physical = defaultdict(list)
    for h in range((end - start) // HOUR):
        t = (start + h * HOUR).astimezone(SEATTLE)
        physical[t.replace(tzinfo=None)].append(t)
    hourly = defaultdict(list)
    coverage = defaultdict(Counter)
    sample_hash = hashlib.sha256()
    for wall, instants in sorted(physical.items()):
        mid = month_id(wall.year, wall.month)
        ts = instants[0]
        c = coverage["warm" if wall.year < 2025 else "deployment"]
        if len(instants) != 1:
            c["ambiguous_wall_hours"] += 1
            continue
        y = -1
        c["intended"] += 1
        rec = raw.get(wall, set())
        if len(rec) == 1:
            total, east, west = map(integer, next(iter(rec)))
            if total is not None and (
                west is None or east is None or west + east == total
            ):
                y = int(total >= 100)
        c["settled"] += y != -1
        c["positive"] += y == 1
        day = 0 if wall.weekday() < 5 else wall.weekday() - 4
        hourly[mid].append((ts, 3 * wall.hour + day, y))
        bits = (
            [int(wall.hour >= j) for j in range(1, 24)]
            + [int(wall.month >= j) for j in range(2, 13)]
            + [int(day == j) for j in range(3)]
        )
        sample_hash.update(
            (
                json.dumps(
                    [ts.isoformat(), bits, int(y) if y >= 0 else None],
                    separators=(",", ":"),
                )
                + "\n"
            ).encode()
        )
    blocks = {}
    for m, items in hourly.items():
        dates, cells, y = zip(*items)
        cells = np.array(cells)
        y = np.array(y)
        valid = y >= 0
        total = np.bincount(cells[valid], minlength=72)
        pos = np.bincount(cells[y == 1], minlength=72)
        blocks[m] = Block(m, list(dates), cells, y, np.column_stack((total - pos, pos)))
    return blocks, dict(
        raw_sha256=hashes,
        sample_sha256=sample_hash.hexdigest(),
        coverage={k: dict(c) for k, c in coverage.items()},
    )


class Calendar:
    def __init__(self):
        self.count = np.zeros((12, 72, 2), np.int64)

    def issue(self, mid):
        month = mid % 12
        counts = self.count
        base = (counts[:, :, 1].sum(axis=0) + 0.5) / (counts.sum(axis=(0, 2)) + 1.0)
        quarter = counts[3 * (month // 3) : 3 * (month // 3 + 1)].sum(axis=0)
        q = (counts[month, :, 1] + 32.0 * base) / (counts[month].sum(axis=1) + 32.0)
        alt = (quarter[:, 1] + 32.0 * base) / (quarter.sum(axis=1) + 32.0)
        return base, q, alt

    def release(self, mid, counts):
        self.count[mid % 12] += counts

    def signatures(self):
        def hash_counts(c):
            counts = np.stack((c.sum(axis=-1), c[..., 1]), axis=-1)
            return hashlib.sha256(counts.astype(">i8").tobytes()).hexdigest()

        return {
            "cell72": hash_counts(self.count.sum(axis=0)),
            "seasonal": hash_counts(self.count),
            "quarter": hash_counts(self.count.reshape(4, 3, 72, 2).sum(axis=1)),
        }


@lru_cache(maxsize=12)
def signed_cells(month):
    signs = []
    for h, d in itertools.product(range(24), range(3)):
        signs.append(
            [h >= v for v in range(1, 24)]
            + [month >= v for v in range(2, 13)]
            + [i == d for i in range(3)]
        )
    return 2 * np.asarray(signs, np.int8) - 1


@dataclass
class Forecasts:
    q: np.ndarray
    patterns: np.ndarray
    logits: np.ndarray
    p: np.ndarray


def issued(q, signs, pairs=PAIRS):
    q = np.asarray(q, float)
    base = np.array([math.log(v) - math.log1p(-v) for v in q])
    if pairs:
        left, right = np.array(pairs).T
        pattern = signs[:, left] * signs[:, right]
        delta = (pattern[:, :, None] * np.array(OFFSETS)).reshape(len(signs), -1)
    else:
        pattern = np.empty((len(signs), 0))
        delta = pattern
    logits = np.column_stack((base, base[:, None] + delta))
    p = np.exp(-np.logaddexp(0.0, -logits))
    p[:, 0] = q
    return Forecasts(q, pattern, logits, p)


def costs(f, counts):
    n0, n1 = counts.T
    # Integral of per-hour log loss against the integer outcome histogram. A
    # cell's forecast is fixed for the entire issue and independent of its labels.
    return n0 @ np.logaddexp(0.0, f.logits) + n1 @ np.logaddexp(0.0, -f.logits)


@dataclass
class Open:
    issued: int
    incumbent: int
    challenger: int
    forecast: Forecasts


class Policy:
    def __init__(self, k, mode):
        self.mode = mode
        self.score = np.zeros(k)
        self.inc = 0
        self.pending = None
        self.fills = []
        self.reviews = []
        self.nominated = []
        self.skip = []
        self.work = Counter()
        self.trace = []

    def release(self, mid, block, curved, counts, settle_only=False, loss=None):
        loss = costs(curved, counts) if loss is None else loss
        valid = int(counts.sum())
        if self.pending is not None and self.pending.issued == block:
            review = self.pending
            saved = costs(review.forecast, counts)
            gain = float(saved[review.incumbent] - saved[review.challenger])
            passes = valid > 0 and gain >= THRESHOLD
            self.reviews.append(
                dict(
                    test_block=block,
                    release=mid,
                    old=review.incumbent,
                    new=review.challenger,
                    valid=valid,
                    gain=gain,
                    qualifies=passes,
                    settlement_only=settle_only,
                    incumbent_loss=float(saved[review.incumbent]),
                    nominee_loss=float(saved[review.challenger]),
                )
            )
            self.pending = None
            if passes and not settle_only:
                self.fills.append(
                    dict(
                        at=mid,
                        tested=block,
                        old=self.inc,
                        new=review.challenger,
                        gain=gain,
                    )
                )
                self.inc = review.challenger
        stop = (self.mode == "permanent" and bool(self.fills)) or (
            self.mode == "fixed" and self.work["cut_fixes"]
        )
        if not stop:
            self.score *= DECAY
            self.score += loss[0] - loss
            self.work["score_updates"] += 1
        return loss

    def issue(self, mid, f, fresh):
        ranked = np.round(self.score, 12)
        best = int(np.argmax(ranked))
        if self.mode == "follow":
            self.inc = best
            return best, None
        if not fresh:
            return self.inc, None
        if self.mode == "fixed":
            if self.work["cut_fixes"] == 0:
                self.inc = best
                self.work["cut_fixes"] += 1
            return self.inc, None
        if self.pending is not None or (self.fills and self.mode == "permanent"):
            return self.inc, None
        max_index = int(
            np.argmax(np.where(np.arange(len(ranked)) == self.inc, -np.inf, ranked))
        )
        if ranked[max_index] > ranked[self.inc]:
            self.pending = Open(mid, self.inc, max_index, f)
            self.nominated.append(dict(at=mid, old=self.inc, new=max_index))
            return self.inc, max_index
        self.skip.append(mid)
        return self.inc, None


class Bank:
    def __init__(self, k):
        self.prior = np.ones(k) if k == 1 else np.r_[0.5, np.full(k - 1, 0.5 / (k - 1))]
        self.weights = self.prior.copy()
        self.updates = 0

    def release(self, loss, n):
        if n:
            lw = np.log(self.weights) - loss / n
            w = np.exp(lw - lw.max())
            self.weights = 0.95 * w / w.sum() + 0.05 * self.prior
            self.updates += 1

    def predict(self, f):
        return f.p @ self.weights


def fixture():
    assert K == 1421 and len(PAIRS) == 355
    z = np.ones((1, 2), np.int8)
    f = issued(np.array([0.5]), z, [(0, 1)])
    permanent = Policy(5, "permanent")
    repair = Policy(5, "replaceable")
    delay = 2
    warm = 4
    last = 52
    tags = []
    outcomes = []
    for t in range(last):
        # Strong positive evidence, reversal, then balanced observations.
        truth = np.array([[0, 64] if t < 6 else [64, 0] if t < 15 else [64, 64]])
        outcomes.append(truth)
        if t >= delay:
            for policy in (permanent, repair):
                policy.release(t, t - delay, f, outcomes[t - delay])
        rec = []
        for p in (permanent, repair):
            incumbent, challenger = p.issue(t, f, t >= warm)
            if challenger is not None:
                assert p.pending.issued == t and p.pending.forecast is f
            rec.append((incumbent, challenger))
        tags.append(rec)
    assert tags[4][0] == tags[4][1] == (0, 4)
    assert tags[5][0] == tags[5][1] == (0, None)
    assert tags[6][0][0] == tags[6][1][0] == 4
    assert len(permanent.fills) == 1 and len(repair.fills) >= 2
    assert all(e["release"] - e["test_block"] == delay for e in repair.reviews)
    assert any(e["new"] == 1 for e in repair.fills) and any(
        e["new"] == 0 for e in repair.fills
    )
    # Empty releases decay historical scores but cannot support an installation.
    zero = Policy(5, "replaceable")
    zero.score[2] = 3.0
    zero.issue(8, f, True)
    zero.release(10, 8, f, np.zeros((1, 2), int))
    assert not zero.fills and zero.pending is None
    b = Bank(5)
    b.release(costs(f, np.array([[3, 5]])), 8)
    state = b.weights.copy()
    b.release(np.zeros(5), 0)
    assert np.array_equal(b.weights, state)
    b2 = Bank(5)
    b2.release(costs(f, np.array([[6, 10]])), 16)
    assert np.allclose(b.weights, b2.weights, atol=1e-15)
    return True


ARMS = ("base", "warm_fixed", "immediate", "bank", "permanent", "replaceable")
REFERENCES = ("cell72", "quarter")


@dataclass
class Issue:
    block: int
    mid: int
    due: int | None
    phase: str
    q: np.ndarray
    quarter: np.ndarray
    cell72: np.ndarray
    forecasts: dict
    served: dict
    tested: dict
    pending: dict
    rankings: dict
    scores: dict
    calendar_hashes: dict
    bank: np.ndarray
    released_n: int
    labels_seen: int


def timeline(blocks, delay, cut):
    ordered = [blocks[k] for k in sorted(blocks)]
    calendar = Calendar()
    pool = {
        a: Policy(K, mode)
        for a, mode in (
            ("warm_fixed", "fixed"),
            ("immediate", "follow"),
            ("permanent", "permanent"),
            ("replaceable", "replaceable"),
        )
    }
    bank = Bank(K)
    open_issues = {}
    cases = []
    seen = 0
    for k, block in enumerate(ordered):
        due = k - delay
        released_n = 0
        if due >= 0:
            past = ordered[due]
            f = open_issues.pop(due)
            labels = past.counts
            released_n = int(labels.sum())
            seen += released_n
            calendar.release(past.mid, labels)
            loss = costs(f, labels)
            for policy in pool.values():
                if policy.mode == "fixed" and policy.work["cut_fixes"]:
                    continue
                policy.release(k, due, f, labels, loss=loss)
            bank.release(loss, released_n)
        base, q, quarter = calendar.issue(block.mid)
        f = issued(q, signed_cells(block.mid % 12 + 1))
        open_issues[k] = f
        forecasts = {
            "base": q,
            "bank": bank.predict(f),
            "quarter": quarter,
            "cell72": base,
        }
        served = {"base": 0}
        tested = {}
        pending = {}
        ranks = {}
        for a, p in pool.items():
            id, challenger = p.issue(k, f, k >= cut)
            served[a] = id
            tested[a] = challenger
            forecasts[a] = f.p[:, id]
            ranks[a] = int(np.argmax(np.round(p.score, 12)))
            pending[a] = (
                None
                if p.pending is None
                else (p.pending.issued, p.pending.incumbent, p.pending.challenger)
            )
        cases.append(
            Issue(
                k,
                block.mid,
                None if due < 0 else due,
                "warm" if k < cut else "deployment",
                q,
                quarter,
                base,
                forecasts,
                served,
                tested,
                pending,
                ranks,
                {a: p.score.copy() for a, p in pool.items()},
                calendar.signatures(),
                bank.weights.copy(),
                released_n,
                seen,
            )
        )
    for d in sorted(open_issues):
        f = open_issues[d]
        labels = ordered[d].counts
        loss = costs(f, labels)
        for p in pool.values():
            p.release(d + delay, d, f, labels, True, loss)
        bank.release(loss, int(labels.sum()))
    return cases, pool, bank


def cell_fixture():
    # Cell aggregation uses only identical calendars, signed products, and issue probabilities.
    rng = np.random.default_rng(7712)
    base = np.array([0.17, 0.45, 0.8, 0.5])
    z = 2 * rng.integers(2, size=(4, 4), dtype=np.int8) - 1
    pairs = list(itertools.combinations(range(4), 2))
    f = issued(base, z, pairs)
    cells = rng.integers(4, size=113)
    y = rng.choice([-1, 0, 1], p=[0.2, 0.5, 0.3], size=len(cells))
    counts = np.array([[(y[cells == c] == j).sum() for j in (0, 1)] for c in range(4)])
    sum_reference = []
    for p in f.p.T:
        sum_reference.append(
            math.fsum(
                -math.log(p[c]) if label == 1 else -math.log1p(-p[c])
                for c, label in zip(cells, y, strict=True)
                if label >= 0
            )
        )
    assert np.allclose(costs(f, counts), sum_reference, rtol=0, atol=1e-13)
    assert Bank(1).predict(issued(base, z, [])).tolist() == base.tolist()
    return True


def panel_ledger(path, blocks, by_clock):
    names = (*ARMS, *REFERENCES)
    order = sorted(blocks)
    errors = Counter()
    n = Counter()
    seen = Counter()
    latest = {}
    # Save exactly the issued floats, so equality at an operational threshold is decided
    # in the same representation on which the published policy acted.
    panel_hashes = {}
    shadows = {}
    paths = {
        clock: {
            t: {a: np.empty(len(blocks[order[t]].dates)) for a in names}
            for t in range(len(order))
        }
        for clock in by_clock
    }
    with gzip.open(path, "rt", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            clock = row["clock"]
            k = int(row["block"])
            b = blocks[order[k]]
            issue = by_clock[clock][0][k]
            j = seen[clock, k]
            if j == 0:
                assert k == latest.get(clock, -1) + 1
                latest[clock] = k
            seen[clock, k] += 1
            if j == 0:
                shadows[clock] = [[], []]
            assert row["phase"] == ("warm" if k < 96 else "scored") and row[
                "month"
            ] == name(b.mid)
            target = b.dates[j]
            cell = int(b.cells[j])
            actual = int(b.outcome[j])
            phase = row["phase"]
            assert row["timestamp"] == target.isoformat() and int(row["cell"]) == cell
            assert (int(row["y"]) if row["y"] else -1) == actual
            issue_time = datetime(target.year, target.month, 1, tzinfo=SEATTLE)
            assert datetime.fromisoformat(row["issue_time"]) == issue_time
            for arm in names:
                v = float(row["p_" + arm])
                expected = issue.forecasts[arm][cell]
                err = abs(v - expected)
                errors[arm] = max(errors[arm], err)
                assert err < 2e-10, (clock, k, j, arm, expected, v)
                paths[clock][k][arm][j] = v
            for gate_idx, a in enumerate(("permanent", "replaceable")):
                nominee = issue.tested[a]
                obs = row["shadow_" + a]
                if nominee is None:
                    assert not obs
                else:
                    left, right = PAIRS[(nominee - 1) // 4] if nominee else (0, 0)
                    shift = OFFSETS[(nominee - 1) % 4] if nominee else 0.0
                    # Every row of a calendar cell has the same signs and q.
                    signs = signed_cells(target.month)[cell]
                    p = issue.q[cell]
                    corrected = p / (
                        p + (1 - p) * math.exp(-shift * int(signs[left] * signs[right]))
                    )
                    close(float(obs), corrected, 1e-11)
                    shadows[clock][gate_idx].append(float(obs))
            if j + 1 == len(b.dates):
                hh = hashlib.sha256()
                for a in (
                    "base",
                    "quarter",
                    "cell72",
                    "permanent",
                    "replaceable",
                    "warm_fixed",
                    "immediate",
                    "bank",
                ):
                    hh.update(np.array(paths[clock][k][a], dtype=">f8").tobytes())
                for col in shadows[clock]:
                    hh.update(np.array(col, dtype=">f8").tobytes())
                panel_hashes[clock, k] = hh.hexdigest()
            n[clock, phase] += 1
    for clock in by_clock:
        assert all(
            seen[clock, t] == len(b.dates)
            for t, b in enumerate(blocks[m] for m in order)
        )
    return (
        paths,
        dict(
            max_abs_probability_error=dict(errors),
            issued_rows_by_clock={
                c: {s: n[c, s] for s in ("warm", "scored")} for c in by_clock
            },
            probabilities_checked=sum(n.values()) * len(names),
        ),
        panel_hashes,
    )


def review_dict(ev, delay):
    done = ev["qualifies"] and not ev["settlement_only"]
    return dict(
        block_id=ev["test_block"],
        incumbent_id=ev["old"],
        nominee_id=ev["new"],
        valid_count=ev["valid"],
        threshold=THRESHOLD,
        qualified=ev["qualifies"],
        installed=done,
        terminal=ev["settlement_only"],
        effective_issue_id=ev["test_block"] + delay if done else None,
        action=("fill" if ev["old"] == 0 else "delete" if ev["new"] == 0 else "swap")
        if done
        else None,
    )


def compare_review(obs, expect, delay, issue, mode):
    subset(obs, review_dict(expect, delay))
    for k in ("incumbent_loss", "nominee_loss", "gain"):
        close(obs[k], expect[k], 1e-8)
    for k, index in (
        ("incumbent_score", expect["old"]),
        ("nominee_score", expect["new"]),
    ):
        if k in obs:
            close(obs[k], float(np.round(issue.scores[mode][index], 12)), 1e-8)


def check_issue_rows(path, blocks, by_clock):
    sequence = sorted(blocks)
    dists = {}
    seen = Counter()
    terminal = defaultdict(list)
    pending = Counter()
    histories = {None: (0, 0, 0, Calendar().signatures())}
    historical = Calendar()
    for mid in sequence:
        historical.release(mid, blocks[mid].counts)
        n = historical.count.sum(axis=0)
        histories[mid] = (
            int(n.sum()),
            int(n[:, 1].sum()),
            int(np.sum(n.sum(axis=1) > 0)),
            historical.signatures(),
        )
    with gzip.open(path, "rt", newline="") as f:
        for line in f:
            row = json.loads(line)
            clock = row["clock"]
            t = row["block"]
            delay = 2 if clock == "delayed" else 1
            cases, policies, bank = by_clock[clock]
            is_issue = row["kind"] == "issue"
            if is_issue:
                assert t == seen[clock]
                seen[clock] += 1
                iss = cases[t]
                due = iss.due
                assert row["month"] == name(iss.mid)
                target = blocks[iss.mid]
                h = row["history"]
                due_m = sequence[due] if due is not None else None
                subset(
                    row,
                    dict(
                        due=due,
                        pending_origins=list(
                            range(0 if due is None else due + 1, t + 1)
                        ),
                        issue_time=target.dates[0].isoformat(),
                    ),
                )
                subset(
                    h,
                    dict(
                        through_month=due_m,
                        issued_through=iss.mid,
                        valid=iss.labels_seen,
                    ),
                )
                assert h["count_sha256_be_int64_n_s"] == iss.calendar_hashes
                for arm in ARMS:
                    a = row["arms"][arm]
                    expected = None if arm == "bank" else iss.served[arm]
                    nominee = iss.tested.get(arm)
                    tested = iss.pending.get(arm)
                    subset(
                        a,
                        dict(
                            incumbent_id=expected,
                            nominee_id=nominee,
                            pending_review_block=None if tested is None else tested[0],
                        ),
                    )
                    if arm in ("permanent", "replaceable") and t >= 96:
                        frozen = (
                            arm == "permanent"
                            and policies[arm].fills
                            and t >= policies[arm].fills[0]["at"]
                        )
                        rank_attempt = not frozen and (tested is None or tested[0] == t)
                    else:
                        rank_attempt = False
                    if rank_attempt:
                        close(
                            a["incumbent_score"],
                            float(np.round(iss.scores[arm][expected], 12)),
                            2e-8,
                        )
                    else:
                        assert a["incumbent_score"] is None
                    if nominee is None:
                        assert a["nominee_score"] is None
                    else:
                        close(
                            a["nominee_score"],
                            float(np.round(iss.scores[arm][nominee], 12)),
                            2e-8,
                        )
                    pending[clock, arm] += tested is not None and nominee is None
            else:
                assert row["kind"] == "terminal"
                nonnull = next(v for v in row["release"].values() if v is not None)
                due = nonnull["block_id"]
                terminal[clock].append(due)
            history = row["history"]
            hmid = sequence[due] if due is not None else None
            valid, positive, occupied, sig = histories[hmid]
            subset(
                history,
                dict(
                    through_month=hmid,
                    issued_through=sequence[t] if is_issue else sequence[-1],
                    valid=valid,
                    positives=positive,
                    occupied_cells=occupied,
                    count_sha256_be_int64_n_s=sig,
                ),
            )
            assert row["due"] == due and row["month"] == name(sequence[t])
            if due is None:
                assert all(v is None for v in row["release"].values())
                continue
            block = blocks[sequence[due]]
            for arm, actual in row["release"].items():
                subset(
                    actual,
                    dict(
                        block_id=due,
                        row_count=len(block.dates),
                        valid_count=int(block.counts.sum()),
                        terminal=not is_issue,
                    ),
                )
                if arm in ("permanent", "replaceable"):
                    events = {e["test_block"]: e for e in policies[arm].reviews}
                    if due in events:
                        compare_review(
                            actual["review"], events[due], delay, cases[due], arm
                        )
                    else:
                        assert actual["review"] is None
                else:
                    assert actual["review"] is None
    for clock, (cases, policies, bank) in by_clock.items():
        gap = 2 if clock == "delayed" else 1
        assert terminal[clock] == list(range(len(cases) - gap, len(cases)))
        assert seen[clock] == len(cases)
        dists[clock] = {
            a: dict(
                nominations=len(policies[a].nominated),
                closed_reviews=len(policies[a].reviews),
                held_issues=pending[clock, a],
                installations=len(policies[a].fills),
                terminal_qualifications=sum(
                    e["qualifies"] and e["settlement_only"] for e in policies[a].reviews
                ),
                installs=policies[a].fills,
            )
            for a in ("permanent", "replaceable")
        }
    return dists


def expected_work(blocks, cases, policies, mode, delay, cut=96):
    counts = {"warm": Counter(), "scored": Counter()}
    ordered = sorted(blocks)
    N = len(ordered)
    P = len(PAIRS)
    width = 37
    train = mode in ("immediate", "warm_fixed", "permanent", "replaceable")
    first = (
        policies["permanent"].fills[0]["at"]
        if policies["permanent"].fills
        else math.inf
    )
    extra = (
        {e["test_block"]: e for e in policies[mode].reviews}
        if mode in ("permanent", "replaceable")
        else {}
    )
    max_payload = max_rows = max_blocks = 0
    queue = []
    for j, k in enumerate(ordered):
        b = blocks[k]
        c = cases[j]
        n = len(b.dates)
        nv = int(b.counts.sum())
        w = counts["warm" if j < cut else "scored"]
        # Release/accounting counters are attributed to the original issue's phase.
        terminal = j + delay >= N
        w.update(
            issue_blocks=1,
            issued_rows=n,
            release_blocks=1,
            released_rows=n,
            valid_rows=nv,
            missing_rows=n - nv,
            terminal_releases=int(terminal),
            validated_input_signs=width * n,
            base_probability_reads=n,
            pending_rows_enqueued=n,
            pending_rows_released=n,
        )
        live_issue = (
            train
            and (mode != "warm_fixed" or j < cut)
            and (mode != "permanent" or j < first)
        )
        # At issue 'cut' the pre-issue release is before the once-only choice.
        # A qualifying permanent release stops scores before that release's update.
        live_release = (
            train
            and (mode != "warm_fixed" or j + delay <= cut)
            and (mode != "permanent" or j + delay < first)
        )
        if live_release:
            w.update(
                score_release_blocks=1,
                score_decay_entries=K,
                score_valid_expert_rows=K * nv,
                score_pair_products=nv * P,
                score_offset_log_losses=4 * nv,
                score_base_log_losses=nv,
                score_projection_terms=2 * P * nv,
                score_entry_additions=K * int(nv > 0),
            )
        payload = 0
        if mode == "bank":
            w.update(
                bank_issued_expert_rows=n * K,
                bank_issue_pair_products=n * P,
                bank_issue_distinct_offset_probabilities=4 * n,
                bank_mixture_weight_terms=8 * P * n,
                served_nonempty_term_rows=(K - 1) * n,
                bank_valid_expert_rows=K * nv,
                bank_offset_log_losses=4 * nv,
                bank_base_log_losses=nv,
                bank_loss_projection_terms=2 * P * nv,
                bank_weight_updates=K * int(nv > 0),
                bank_fixed_share_entries=K * int(nv > 0),
                bank_empty_skips=int(nv == 0),
            )
            payload = n * (P + 40)
        else:
            selected = c.served.get(mode, 0)
            nominee = c.tested.get(mode)
            if selected:
                w.update(served_pair_products=n, served_nonempty_term_rows=n)
            else:
                w["served_empty_rows"] += n
            rank = mode == "immediate" or (mode == "warm_fixed" and j == cut)
            if (
                mode in ("permanent", "replaceable")
                and j >= cut
                and (mode != "permanent" or j < first)
            ):
                older = c.pending.get(mode)
                rank = older is None or older[0] == j
            if rank:
                w.update(rank_calls=1, rank_entries=K)
            if mode == "warm_fixed" and j == cut:
                w["warm_choice_freezes"] += 1
            if live_issue:
                payload = n * (8 + width)
            if nominee is not None:
                w.update(
                    nominations=1,
                    shadow_pair_products=n * int(nominee != 0),
                    shadow_rows=n,
                )
                payload += 16 * n
            if j in extra:
                e = extra[j]
                qual = int(e["qualifies"])
                installed = int(qual and not terminal)
                w.update(
                    reviews=1,
                    qualified_reviews=qual,
                    installations=installed,
                    review_loss_rows=2 * nv,
                    zero_valid_reviews=int(nv == 0),
                    terminal_qualified_uninstalled=int(qual and terminal),
                )
                if installed:
                    w[
                        "fills"
                        if e["old"] == 0
                        else "deletions"
                        if e["new"] == 0
                        else "swaps"
                    ] += 1
        w["pending_payload_bytes_written"] += payload
        queue.append((n, payload))
        queue = queue[-delay:]
        max_payload = max(max_payload, sum(v for _, v in queue))
        max_rows = max(max_rows, sum(v for v, _ in queue))
        max_blocks = max(max_blocks, len(queue))
    static = 16 * P * int(mode != "base") + 8 * K * (
        int(train) + 2 * int(mode == "bank")
    )
    header = dict(
        mode=mode,
        width=37,
        delay=delay,
        warm_blocks=cut,
        entries=K,
        pairs=P,
        score_table_entries=K * int(train),
        weight_table_entries=K * int(mode == "bank"),
        static_array_bytes=static,
        dictionary_array_bytes=16 * P * int(mode != "base"),
        state_array_bytes=static,
        peak_state_array_bytes=static + max_payload,
        pending_payload_bytes=0,
        peak_pending_payload_bytes=max_payload,
        pending_blocks=[],
        pending_rows=0,
        peak_pending_rows=max_rows,
        peak_pending_blocks=max_blocks,
        pending_review_block=None,
        incumbent_id=cases[-1].served.get(mode),
        next_issue_id=N,
        next_release_id=N,
        terminal=True,
    )
    return header, counts


def check_work(observation, blocks, by_clock):
    checks = {}
    for clock, (cases, policies, _) in by_clock.items():
        delay = 2 if clock == "delayed" else 1
        checks[clock] = {}
        for mode in ARMS:
            header, counters = expected_work(blocks, cases, policies, mode, delay)
            actual = observation["clocks"][clock]["after_terminal"]["arms"][mode]
            subset(actual, header)
            train = mode in ("immediate", "warm_fixed", "replaceable", "permanent")
            subset(
                actual["commission"],
                dict(
                    validated_pairs=len(PAIRS),
                    python_entry_records=K,
                    pair_index_writes=2 * len(PAIRS) * int(mode != "base"),
                    initialized_score_entries=K * int(train),
                    initialized_bank_prior_weight_entries=2 * K * int(mode == "bank"),
                ),
            )
            for s, meter in counters.items():
                assert not (set(meter) - set(actual[s])), (
                    clock,
                    mode,
                    s,
                    set(meter) - set(actual[s]),
                )
                for k, v in actual[s].items():
                    assert v == meter[k], (clock, mode, s, k, v, meter[k])
            checks[clock][mode] = dict(
                static_bytes=header["static_array_bytes"],
                peak_pending_bytes=header["peak_pending_payload_bytes"],
                warm_score_product_rows=counters["warm"]["score_pair_products"],
                scored_score_product_rows=counters["scored"]["score_pair_products"],
                scored_review_rows=counters["scored"]["review_loss_rows"],
            )
    return checks


def pending_snapshots(work, blocks, by_clock):
    """Reconstruct state between warm issuance, the cut release, the last issue and settlement."""
    mids = sorted(blocks)
    n = len(mids)
    for clock, (cases, policies, _) in by_clock.items():
        delay = 2 if clock == "delayed" else 1
        snapshots = {
            "last_warm_issue": (96, 96 - delay),
            "cut_after_due_release_before_first_scored_head_issue": (96, 97 - delay),
            "last_scored_issue": (n, n - delay),
            "after_terminal": (n, n),
        }
        for label, (issued, released) in snapshots.items():
            queue = list(range(released, issued))
            block_sizes = [len(blocks[mids[t]].dates) for t in queue]
            for mode in ARMS:
                actual = work["clocks"][clock][label]["arms"][mode]
                test = next(
                    (t for t in queue if cases[t].tested.get(mode) is not None), None
                )
                if mode == "bank":
                    inc = None
                elif mode in ("permanent", "replaceable"):
                    installed = [
                        fill["new"]
                        for fill in policies[mode].fills
                        if fill["tested"] < released
                    ]
                    inc = installed[-1] if installed else 0
                else:
                    inc = cases[issued - 1].served[mode]
                retained = 0
                for t, rows in zip(queue, block_sizes, strict=True):
                    if mode == "bank":
                        retained += rows * (len(PAIRS) + 8 * 5)
                    if (
                        mode == "immediate"
                        or (mode == "warm_fixed" and t < 96)
                        or mode == "replaceable"
                    ):
                        retained += rows * (37 + 8)
                    elif mode == "permanent":
                        fills = policies[mode].fills
                        if not fills or t < fills[0]["at"]:
                            retained += rows * (37 + 8)
                    if cases[t].tested.get(mode) is not None:
                        retained += 16 * rows
                subset(
                    actual,
                    dict(
                        next_issue_id=issued,
                        next_release_id=released,
                        pending_blocks=queue,
                        pending_rows=sum(block_sizes),
                        pending_review_block=test,
                        incumbent_id=inc,
                        pending_payload_bytes=retained,
                        state_array_bytes=actual["static_array_bytes"] + retained,
                        terminal=label == "after_terminal",
                    ),
                )
    return 4 * len(by_clock) * len(ARMS)


def outcomes(doc, blocks, by_clock, paths):
    order = (
        "replaceable",
        "permanent",
        "base",
        "warm_fixed",
        "immediate",
        "bank",
        "quarter",
        "cell72",
    )

    def group(data, y, p):
        valid = y >= 0
        v = y[valid]
        n = len(v)
        intended = len(y)
        subset(
            data,
            dict(
                intended=intended,
                settled=n,
                positives=int(v.sum()),
                negatives=int(n - v.sum()),
                missing=intended - n,
            ),
        )
        losses = {
            a: np.where(v == 1, -np.log(pa[valid]), -np.log1p(-pa[valid]))
            for a, pa in p.items()
        }
        for a, vv in losses.items():
            total = math.fsum(vv)
            z = data["arms"][a]
            close(total, z["loss_nats"], 1e-8)
            close(total * 1000 / n, z["nats_per_1000"], 1e-8)
            for t in (0.2, 0.5, 0.8):
                decision = p[a] >= t
                act = decision[valid]
                fp = int(np.sum(act & (v == 0)))
                fn = int(np.sum(~act & (v == 1)))
                subset(
                    z["actions"][f"{t:.2f}"],
                    dict(
                        issued_alerts=int(decision.sum()),
                        alerts=int(act.sum()),
                        false_alarms=fp,
                        misses=fn,
                        unit_cost_errors=fp + fn,
                        true_positives=int(np.sum(act & (v == 1))),
                        true_negatives=int(np.sum(~act & (v == 0))),
                        missing_alerts=int(np.sum(decision & ~valid)),
                        exact_threshold=int(np.sum((p[a] == t) & valid)),
                    ),
                )
                close(z["actions"][f"{t:.2f}"]["weighted_cost"], t * fp + (1 - t) * fn)
        for a, b in itertools.combinations(order, 2):
            ob = data["comparisons"][a + "_minus_" + b]
            changed = p[a] != p[b]
            subset(
                ob,
                dict(
                    changed_probabilities=int(np.sum(changed & valid)),
                    changed_issued_probabilities=int(changed.sum()),
                ),
            )
            d = math.fsum(losses[a] - losses[b])
            close(d, ob["paired_nats"], 1e-8)
            close(d * 1000 / n, ob["nats_per_1000"], 1e-8)
            for t in (0.2, 0.5, 0.8):
                aa = p[a][valid] >= t
                bb = p[b][valid] >= t
                on = aa & ~bb
                off = ~aa & bb
                vals = dict(
                    on_y0=int(np.sum(on & (v == 0))),
                    on_y1=int(np.sum(on & (v == 1))),
                    off_y0=int(np.sum(off & (v == 0))),
                    off_y1=int(np.sum(off & (v == 1))),
                    action_flips=int(np.sum(on | off)),
                )
                issued_on = (p[a] >= t) & (p[b] < t)
                issued_off = (p[a] < t) & (p[b] >= t)
                dfp = vals["on_y0"] - vals["off_y0"]
                dfn = vals["off_y1"] - vals["on_y1"]
                vals.update(
                    on_missing=int(np.sum(issued_on & ~valid)),
                    off_missing=int(np.sum(issued_off & ~valid)),
                    issued_action_flips=int(np.sum(issued_on | issued_off)),
                    delta_false_alarms=dfp,
                    delta_misses=dfn,
                    delta_alerts=int(on.sum() - off.sum()),
                    unit_cost_difference=dfp + dfn,
                )
                subset(ob["actions"][f"{t:.2f}"], vals)
                c = t * (vals["on_y0"] - vals["off_y0"]) + (1 - t) * (
                    vals["off_y1"] - vals["on_y1"]
                )
                close(c, ob["actions"][f"{t:.2f}"]["weighted_cost_difference"], 1e-8)
        return math.fsum(losses["replaceable"] - losses["permanent"])

    keys = sorted(blocks)
    primary = {}
    for clock, (cases, _, _) in by_clock.items():
        z = doc["clocks"][clock]
        scored = [i for i in range(len(cases)) if i >= 96]
        for i in scored:
            group(z["months"][name(keys[i])], blocks[keys[i]].outcome, paths[clock][i])
        all_y = np.concatenate([blocks[keys[i]].outcome for i in scored])
        all_p = {a: np.concatenate([paths[clock][i][a] for i in scored]) for a in order}
        primary[clock] = group(z["all"], all_y, all_p)
        group(z["years"]["2025"], all_y, all_p)
    return primary


def check_attribution(result, blocks, by_clock, paths, primary):
    keys = sorted(blocks)
    N = len(keys)

    def follow(issues, old, new, start, end):
        total = intended = valid = ties = issued_ties = 0
        monthly = []
        first = None
        for t in range(start, end):
            issue = issues[t]
            b = blocks[keys[t]]
            f = issued(issue.q, signed_cells(b.mid % 12 + 1))
            cost = costs(f, b.counts)
            gain = float(cost[new] - cost[old])
            a = f.p[b.cells, new]
            c = f.p[b.cells, old]
            mask = b.outcome >= 0
            eq = a == c
            ties += int(np.sum(eq & mask))
            issued_ties += int(eq.sum())
            intended += len(a)
            valid += int(mask.sum())
            total += gain
            label = name(b.mid)
            if first is None and total < 0:
                first = label
            monthly.append(
                dict(
                    block=t,
                    month=label,
                    valid=int(mask.sum()),
                    new_minus_old_nats=gain,
                    cumulative_nats=total,
                )
            )
        return dict(
            intended=intended,
            valid=valid,
            missing=intended - valid,
            issued_probability_ties=issued_ties,
            probability_ties=ties,
            distinct_valid_forecasts=valid - ties,
            new_minus_old_nats=total,
            first_negative_cumulative_month=first,
            monthly_path=monthly,
        )

    def compare_path(a, b):
        for k, v in b.items():
            if k == "monthly_path":
                assert len(a[k]) == len(v)
                for actual, expected in zip(a[k], v, strict=True):
                    compare_path(actual, expected)
            elif isinstance(v, float):
                close(a[k], v, 1e-8)
            else:
                assert a[k] == v, (k, a[k], v)

    receipt = {}
    for clock, (issues, policies, bank) in by_clock.items():
        lag = 2 if clock == "delayed" else 1
        attribution = result["clocks"][clock]["attribution"]
        suffix = []
        for arm in ("permanent", "replaceable"):
            policy = policies[arm]
            sample = attribution["by_arm"][arm]
            assert len(sample["reviews"]) == len(policy.reviews) and len(
                sample["installations"]
            ) == len(policy.fills)
            for a, b in zip(sample["reviews"], policy.reviews, strict=True):
                compare_review(a, b, lag, issues[b["test_block"]], arm)
                close(a["gain_recomputed_nats"], b["gain"], 1e-8)
            intervals = []
            unrestricted = []
            for i, (actual, fill) in enumerate(
                zip(sample["installations"], policy.fills, strict=True)
            ):
                subset(
                    actual,
                    dict(
                        effective_issue_id=fill["at"],
                        effective_month=name(keys[fill["at"]]),
                        block_id=fill["tested"],
                        incumbent_id=fill["old"],
                        nominee_id=fill["new"],
                    ),
                )
                stop = policy.fills[i + 1]["at"] if i + 1 < len(policy.fills) else N
                for field, end, collection in (
                    ("until_next_change", stop, intervals),
                    ("through_horizon", N, unrestricted),
                ):
                    expected = follow(issues, fill["old"], fill["new"], fill["at"], end)
                    compare_path(actual[field], expected)
                    collection.append(expected)
                    if arm == "replaceable" and i > 0 and field == "through_horizon":
                        suffix.append(expected["new_minus_old_nats"])
            instants = {v["at"] for v in policy.fills}
            expected_timeline = [
                dict(
                    block=t,
                    month=name(keys[t]),
                    incumbent_id=issues[t].served[arm],
                    nominee_id=issues[t].tested[arm],
                    pending_review_block=None
                    if issues[t].pending[arm] is None
                    else issues[t].pending[arm][0],
                    installed=t in instants,
                )
                for t in range(96, N)
            ]
            assert sample["timeline"] == expected_timeline
            subset(
                sample["summary"],
                dict(
                    scored_issues=N - 96,
                    no_change_months=[
                        r["month"] for r in expected_timeline if not r["installed"]
                    ],
                    reviews=len(policy.reviews),
                    installations=len(instants),
                    zero_valid_reviews=sum(not r["valid"] for r in policy.reviews),
                    qualified=sum(r["qualifies"] for r in policy.reviews),
                    terminal_reviews=sum(r["settlement_only"] for r in policy.reviews),
                    terminal_qualified_uninstalled=sum(
                        r["qualifies"] and r["settlement_only"] for r in policy.reviews
                    ),
                    zero_exposure_installations=sum(
                        not f["valid"] for f in unrestricted
                    ),
                    redundant_on_all_valid_suffix_hours=sum(
                        f["valid"] > 0 and not f["distinct_valid_forecasts"]
                        for f in unrestricted
                    ),
                    unfavorable_on_served_interval=sum(
                        f["new_minus_old_nats"] > 0 for f in intervals
                    ),
                    zero_loss_on_served_interval=sum(
                        f["new_minus_old_nats"] == 0 for f in intervals
                    ),
                    never_recouped_on_served_interval=sum(
                        f["first_negative_cumulative_month"] is None for f in intervals
                    ),
                    never_recouped_through_horizon=sum(
                        f["first_negative_cumulative_month"] is None
                        for f in unrestricted
                    ),
                ),
            )
        later = policies["replaceable"].fills[1:]
        end = later[0]["at"] if later else N
        prefix = 0
        valid = 0
        for t in range(96, end):
            assert np.array_equal(
                paths[clock][t]["permanent"], paths[clock][t]["replaceable"]
            )
            prefix += len(blocks[keys[t]].dates)
            valid += int(blocks[keys[t]].counts.sum())
        ident = attribution["primary_identity"]
        expected_first = policies["permanent"].fills
        subset(
            ident,
            dict(
                shared_first_install=bool(expected_first),
                shared_first_entry_id=expected_first[0]["new"]
                if expected_first
                else None,
                later_changes=len(later),
                equal_prefix_intended=prefix,
                equal_prefix_settled=valid,
            ),
        )
        tail = math.fsum(suffix)
        close(tail, primary[clock], 1e-8)
        close(ident["suffix_contribution_nats"], tail, 1e-8)
        close(ident["discrepancy_nats"], tail - primary[clock], 1e-8)
        receipt[clock] = dict(
            summed_suffix_nats=tail,
            independent_residual_nats=tail - primary[clock],
            equal_prefix_rows=prefix,
            subsequent_changes=len(later),
        )
    return receipt


def dictionary_and_bank(directory, by_clock, panel_hashes, execution):
    domain = json.loads((directory / "domain.json").read_bytes())
    expected = [None] + [[left, right, v] for left, right in PAIRS for v in OFFSETS]
    assert domain["entries"] == expected
    subset(
        domain,
        dict(
            axes=[23, 11, 3],
            predicates=(
                [f"hour>={i}" for i in range(1, 24)]
                + [f"month>={i}" for i in range(2, 13)]
                + ["working_day", "saturday", "sunday"]
            ),
        ),
    )
    assert set(domain["policies"]) == set(ARMS + REFERENCES)
    err = 0.0
    seen = Counter()
    weights = {}
    hh = {c: hashlib.sha256() for c in by_clock}
    with gzip.open(directory / "bank_weights.csv.gz", "rt", newline="") as file:
        rows = csv.reader(file)
        assert next(rows) == ["clock", "block", "month", *[str(i) for i in range(K)]]
        for clock, number, month, *items in rows:
            t = int(number)
            case = by_clock[clock][0][t]
            assert seen[clock] == t and name(case.mid) == month
            seen[clock] += 1
            actual = np.asarray(items, dtype=np.float64)
            assert actual.size == K and np.all(actual > 0)
            close(math.fsum(actual), 1.0, 1e-13)
            discrepancy = float(np.max(np.abs(actual - case.bank)))
            assert discrepancy < 1e-11, (clock, t, discrepancy)
            err = max(err, discrepancy)
            weights[clock, t] = actual.astype(">f8").tobytes()
    for clock, (cases, _, _) in by_clock.items():
        assert seen[clock] == len(cases)
    with gzip.open(directory / "issues.jsonl.gz", "rt", newline="") as file:
        for line in file:
            record = json.loads(line)
            clock = record["clock"]
            h = hh[clock]
            if record["kind"] == "issue":
                key = (clock, record["block"])
                assert record["panel_sha256"] == panel_hashes[key]
                h.update(weights[key])
            h.update(json.dumps(record, sort_keys=True, separators=(",", ":")).encode())
    fingerprints = {k: v.hexdigest() for k, v in hh.items()}
    assert fingerprints == execution["forecast_fingerprints"]
    return dict(
        total_weights_checked=sum(seen.values()) * K,
        max_absolute_weight_error=err,
        panel_and_issue_fingerprints=fingerprints,
    )


def lock_checks(directory):
    locks = [
        HERE / "source/source_lock.json",
        HERE / "protocol_lock.json",
        HERE / "source/implementation_lock.json",
        HERE.parent / "prototype/model_lock.json",
        HERE / "implementation_lock.json",
    ]
    manifests = []
    checked = {}
    for path in locks:
        dat = json.loads(path.read_bytes())
        manifests.append(dat)
        for rel, sha in dat["sha256"].items():
            if rel in checked:
                assert checked[rel] == sha
            else:
                assert digest(ROOT / rel) == sha, rel
                checked[rel] = sha
    archive = HERE / "execution_files.zip"
    assert digest(archive) == manifests[-1]["package_sha256"]
    with ZipFile(archive) as package:
        for file, expected in manifests[-1]["sha256"].items():
            if not file.endswith(".gz"):
                assert hashlib.sha256(package.read(file)).hexdigest() == expected
    execution = json.loads((directory / "execution_receipt.json").read_bytes())
    assert (
        execution["implementation_lock_sha256"] == digest(locks[-1])
        and execution["identical_passes"] == 3
    )
    for f, sha in execution["sha256"].items():
        assert digest(directory / f) == sha, f

    def stamp(date):
        return datetime.fromisoformat(date)

    src = json.loads((HERE / "source/source_receipt.json").read_bytes())
    dates = [
        manifests[0]["locked_utc"],
        manifests[1]["locked_utc"],
        src["request_setup_utc"],
        src["first_response_file_completed_utc"],
        src["preserved_utc"],
        manifests[2]["locked_utc"],
        manifests[4]["locked_utc"],
        execution["started_utc"],
        execution["finished_utc"],
    ]
    assert list(map(stamp, dates)) == sorted(map(stamp, dates)) and stamp(
        manifests[3]["locked_utc"]
    ) < stamp(manifests[4]["locked_utc"])
    for k, dirname in (
        ("source_lock_sha256", locks[0]),
        ("evaluation_protocol_lock_sha256", locks[1]),
    ):
        assert src[k] == digest(dirname)
    return execution, dict(
        locked_inputs=len(checked),
        locks={str(p.relative_to(HERE.parent)): digest(p) for p in locks},
        execution_receipt_sha256=digest(directory / "execution_receipt.json"),
        execution_package_sha256=digest(archive),
        execution_artifacts=execution["sha256"],
        results_sha256=digest(directory / "results.json"),
    )


def timing_checks(directory, blocks, by_clock):
    timing = json.loads((directory / "timing.json").read_bytes())
    assert len(timing["passes"]) == 3
    keys = sorted(blocks)
    for clock in by_clock:
        lag = 2 if clock == "delayed" else 1
        expected = Counter(commission=1)
        case_rows = Counter(commission=0)
        for t, k in enumerate(keys):
            phase = "warm" if t < 96 else "scored"
            n = len(blocks[k].dates)
            for op in (
                phase + "_issue",
                ("terminal" if t + lag >= len(keys) else phase) + "_release",
            ):
                expected[op] += 1
                case_rows[op] += n
        for trial in timing["passes"]:
            data = trial["clocks"][clock]
            for m in (*ARMS, "calendar_joint"):
                assert data["calls"][m] == expected and data["cases"][m] == case_rows
                assert (
                    set(data["elapsed_ns"][m]) == set(expected)
                    and min(data["elapsed_ns"][m].values()) > 0
                )
        for m, ops in timing["medians"][clock].items():
            for op, v in ops.items():
                assert v == statistics.median(
                    run["clocks"][clock]["elapsed_ns"][m][op]
                    for run in timing["passes"]
                )
    return dict(passes=3, all_calls_cases_and_medians_matched=True)


def calendar_work(work, blocks, by_clock):
    keys = sorted(blocks)
    for row, k in zip(work["calendar_grids"], keys, strict=True):
        b = blocks[k]
        Y, M = divmod(k, 12)
        Y1, M1 = divmod(k + 1, 12)
        wall = (datetime(Y1, M1 + 1, 1) - datetime(Y, M + 1, 1)) // HOUR
        n = len(b.dates)
        subset(
            row,
            dict(
                month=name(k),
                intended=n,
                wall_hours=wall,
                ambiguous_wall_hours=int(M + 1 == 11),
                nonexistent_wall_hours=int(M + 1 == 3),
                calendar_predicate_values=37 * n,
                cell_assignments=n,
                calendar_array_bytes=38 * n,
                fold_candidates_constructed=2 * wall,
            ),
        )
    for clock in by_clock:
        lag = 2 if clock == "delayed" else 1
        N = len(keys)
        # At cut, the new month has been issued from the calendar but not the heads.
        cutoffs = {
            "last_warm_issue": (96, 96 - lag),
            "cut_after_due_release_before_first_scored_head_issue": (97, 97 - lag),
            "last_scored_issue": (N, N - lag),
            "after_terminal": (N, N),
        }
        for checkpoint, (issued, released) in cutoffs.items():
            actual = work["clocks"][clock][checkpoint]["calendar"]
            n = sum(len(blocks[k].dates) for k in keys[:issued])
            rows = sum(len(blocks[k].dates) for k in keys[:released])
            settled = sum(int(blocks[k].counts.sum()) for k in keys[:released])
            pos = sum(int(blocks[k].counts[:, 1].sum()) for k in keys[:released])
            common = dict(
                release_blocks=released,
                release_case_rows=rows,
                valid_labels=settled,
                positive_labels=pos,
                issue_blocks=issued,
                cell_probability_evaluations=72 * issued,
            )
            for a, g in (("cell72", 1), ("quarter", 5), ("seasonal", 13)):
                smooth = int(g != 1)
                subset(
                    actual["by_policy"][a],
                    dict(
                        **common,
                        state_cells=g * 72,
                        state_array_bytes=g * 72 * 16,
                        count_additions=(2 + 2 * smooth) * settled,
                        issued_probabilities=n,
                        smoothed_probability_evaluations=smooth * 72 * issued,
                        probability_gathers=n,
                        issue_output_bytes=8 * n,
                    ),
                )
            subset(
                actual["shared"],
                dict(
                    **common,
                    state_cells=17 * 72,
                    state_array_bytes=17 * 72 * 16,
                    count_additions=6 * settled,
                    label_validity_checks=rows,
                    intended_rows=n,
                    prior_multiplications=72 * issued,
                    smoothed_probability_evaluations=144 * issued,
                    probability_gathers=3 * n,
                    issue_output_bytes=24 * n,
                ),
            )
    return dict(calendar_months=len(keys), count_and_work_snapshots=4 * len(by_clock))


def standalone_bases(directory, blocks, by_clock, paths):
    report = json.loads((directory / "base_costs.json").read_bytes())
    keys = sorted(blocks)
    N = len(keys)
    subset(
        report,
        dict(
            ledger_sha256=digest(directory / "panels.csv.gz"),
            base_costs_source_sha256=digest(HERE / "base_costs.py"),
            timing_passes=3,
            traced_passes=1,
        ),
    )
    for clock in by_clock:
        gap = 2 if clock == "delayed" else 1
        for a, groups in (("base", 13), ("quarter", 5), ("cell72", 1)):
            data = report["clocks"][clock][a]
            work = data["work"]
            size = groups * 72 * 16
            counts = {s: Counter() for s in ("warm", "scored", "terminal")}
            h = hashlib.sha256()
            queued = []
            peak_warm = peak_all = 0
            for t, k in enumerate(keys):
                b = blocks[k]
                n = len(b.dates)
                valid = int(b.counts.sum())
                pos = int(b.counts[:, 1].sum())
                phase = "warm" if t < 96 else "scored"
                w = counts[phase]
                h.update(paths[clock][t][a].astype(">f8").tobytes())
                w.update(
                    issues=1,
                    issued_rows=n,
                    issued_probability_bytes=8 * n,
                    cell_id_bytes_written=n,
                    cell_probability_evaluations=72,
                    smoothed_probability_evaluations=72 * int(groups != 1),
                )
                r = counts["terminal" if t + gap >= N else phase]
                r.update(
                    releases=1,
                    released_rows=n,
                    valid_labels=valid,
                    positives=pos,
                    count_additions=(4 if groups != 1 else 2) * valid,
                    cell_id_bytes_read=n,
                )
                queued = (queued + [n])[-gap:]
                peak_all = max(peak_all, sum(queued))
                if t < 96:
                    peak_warm = max(peak_warm, sum(queued))
            subset(
                work,
                dict(
                    state_count_array_bytes=size,
                    peak_warm_retained_numeric_bytes=size + peak_warm,
                    peak_total_retained_numeric_bytes=size + peak_all,
                    before_terminal_retained_numeric_bytes=size + sum(queued),
                    after_terminal_retained_numeric_bytes=size,
                    issued_sha256_be_f64=h.hexdigest(),
                ),
            )
            for s, w in counts.items():
                assert all(w[k] == v for k, v in work[s].items()) and not set(w) - set(
                    work[s]
                )
            passes = data["timing_pass_ns"]
            assert len(passes) == 3
            for key, val in data["median_ns"].items():
                assert val == statistics.median(p[key] for p in passes)
    return dict(
        independently_recomputed_arms=6,
        bank_or_gate_work_excluded=True,
        report_sha256=digest(directory / "base_costs.json"),
    )


def source_checks(blocks, source):
    receipt = json.loads((HERE / "source/source_verification.json").read_bytes())
    official = json.loads((HERE / "source/coverage.json").read_bytes())
    assert (
        source["sample_sha256"] == official["sample_sha256"] == receipt["sample_sha256"]
    )
    assert source["raw_sha256"] == list(official["source_raw_sha256"].values())
    for stage, details in source["coverage"].items():
        subset(
            official["phases"][stage],
            {
                ("ambiguous" if key == "ambiguous_wall_hours" else key): v
                for key, v in details.items()
            },
        )
    for k, b in blocks.items():
        month = official["months"][name(k)]
        for field, number in (
            ("intended", len(b.dates)),
            ("settled", int(b.counts.sum())),
            ("positive", int(b.counts[:, 1].sum())),
            ("unsettled", int(np.sum(b.outcome == -1))),
        ):
            assert month.get(field, 0) == number
    assert source["coverage"]["deployment"]["intended"] == 8758


def validate(directory):
    fixtures = fixture() and cell_fixture()
    execution, locks = lock_checks(directory)
    blocks, source = panels()
    source_checks(blocks, source)
    by_clock = {
        clock: timeline(blocks, gap, 96)
        for clock, gap in (("delayed", 2), ("prompt", 1))
    }
    paths, panel_stats, panel_hashes = panel_ledger(
        directory / "panels.csv.gz", blocks, by_clock
    )
    reviews = check_issue_rows(directory / "issues.jsonl.gz", blocks, by_clock)
    dictionary = dictionary_and_bank(directory, by_clock, panel_hashes, execution)
    result = json.loads((directory / "results.json").read_bytes())
    for f, v in result["input_sha256"].items():
        assert v == digest(directory / f)
    primary = outcomes(result, blocks, by_clock, paths)
    attribution = check_attribution(result, blocks, by_clock, paths, primary)
    model_loss = {}
    maxerr = 0.0
    for clock, (cases, _, _) in by_clock.items():
        values = {a: [] for a in (*ARMS, *REFERENCES)}
        for case in cases[96:]:
            neg, pos = blocks[case.mid].counts.T
            for a, p in case.forecasts.items():
                values[a].extend(-neg * np.log1p(-p) - pos * np.log(p))
        model_loss[clock] = {k: math.fsum(v) for k, v in values.items()}
        for a, raw in model_loss[clock].items():
            reported = result["clocks"][clock]["all"]["arms"][a]["loss_nats"]
            maxerr = max(maxerr, abs(raw - reported))
            close(raw, reported, 1e-8)
    work = json.loads((directory / "work.json").read_bytes())
    return dict(
        status="passed",
        method="Four raw Seattle CSV editions and independent Pacific UTC-hour enumeration. For each release clock, 72 homogeneous calendar cells retain the two integer label multiplicities. All 1,421 expert logits and losses are enumerated directly from the frozen issue base, with independent fresh-review, cut, ranking, bank and release state.",
        verifier_sha256=digest(Path(__file__)),
        locks=locks,
        source=source,
        fixtures_passed=fixtures,
        **panel_stats,
        dictionary=dictionary,
        search=reviews,
        independent_scored_loss_nats=model_loss,
        max_absolute_independent_loss_error_nats=maxerr,
        replaceable_minus_permanent_nats=primary,
        repair_attribution=attribution,
        outcome_checks=dict(
            clocks=2,
            periods_per_clock=14,
            arms_per_period=8,
            pairwise_contrasts_per_period=28,
            thresholds=[0.2, 0.5, 0.8],
        ),
        correction_work=check_work(work, blocks, by_clock),
        retained_head_snapshots_verified=pending_snapshots(work, blocks, by_clock),
        calendar_work=calendar_work(work, blocks, by_clock),
        standalone_base_work=standalone_bases(directory, blocks, by_clock, paths),
        timing=timing_checks(directory, blocks, by_clock),
        qualifications=[
            "Exact operational threshold ties and changes are counted on the original issued float after numerical forecast parity checks.",
            "Timing pass counts, cases, positive durations, receipt fingerprints and medians are checked against the recorded passes. Wall-clock measurements and traced interpreter allocations are machine-specific.",
        ],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--directory",
        type=Path,
        default=HERE,
        help="folder of sealed ledgers and results; defaults to this evaluation",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="write the JSON receipt to this path; default is stdout",
    )
    parser.add_argument(
        "--fixtures-only",
        action="store_true",
        help="run synthetic policy, empty-block and algebra fixtures",
    )
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("assertions must be enabled")
    result = (
        dict(synthetic_passed=fixture() and cell_fixture())
        if args.fixtures_only
        else validate(args.directory)
    )
    report = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(report)
    else:
        sys.stdout.write(report)


if __name__ == "__main__":
    main()
