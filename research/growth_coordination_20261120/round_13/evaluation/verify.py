"""Independently reconstruct the Spokane release-clock experiment from the registered City edition.

From the project root run .venv/bin/python -B
research/growth_coordination_20261120/round_13/evaluation/verify.py.
Supply --fixtures-only for the synthetic exercise or --output PATH to save a JSON audit.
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
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
ROOT = HERE.parents[3]
WARM, SCORE = 72, 24
prior_source = ROUND.parent / "round_12/evaluation/verify.py"
if (
    hashlib.sha256(prior_source.read_bytes()).hexdigest()
    != "b2092f381f5da2021e13fd589249cde588edb5d79fd20dcf5c2c2a6e46c6eea3"
):
    raise ValueError(
        "independent calendar and expert kernels differ from their verified prior edition"
    )
spec = importlib.util.spec_from_file_location("r13_prior_independent", prior_source)
prior = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = prior
spec.loader.exec_module(prior)
PAIRS, OFFSETS = prior.PAIRS, prior.OFFSETS
CLOCKS = {"delayed": 2, "prompt": 1}
K = 1 + 4 * len(PAIRS)
EMPTY = 0


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close(left, right, tol=1e-9):
    assert math.isfinite(left) and math.isfinite(right) and abs(left - right) <= tol, (
        left,
        right,
        tol,
    )


def subset(actual, expected):
    for key, val in expected.items():
        assert key in actual and actual[key] == val, (key, actual.get(key), val)


@dataclass
class Month:
    t: int
    mid: int
    base: np.ndarray
    quarter: np.ndarray
    cells72: np.ndarray
    signs: np.ndarray
    counts: np.ndarray


@dataclass(frozen=True)
class Correction:
    ids: np.ndarray
    logits: np.ndarray
    probabilities: np.ndarray

    def index(self, identity):
        position = int(self.ids.searchsorted(identity))
        assert position < len(self.ids) and self.ids[position] == identity
        return position


def domain(anchor, pairs):
    full = np.arange(1 + 4 * len(pairs))
    if anchor:
        first = 1 + 4 * ((anchor - 1) // 4)
        return full[(full < first) | (full >= first + 4)]
    return full


def expert_table(month, pairs, anchor=EMPTY):
    base = month.base
    eta = np.array([math.log(p) - math.log1p(-p) for p in base])
    if pairs:
        left, right = zip(*pairs, strict=True)
        products = month.signs[:, left] * month.signs[:, right]
        additions = (products[:, :, None] * np.asarray(OFFSETS)).reshape(
            (len(base), -1)
        )
    else:
        additions = np.empty((len(base), 0))
    shift = np.column_stack((np.zeros(len(base)), additions))
    ids = domain(anchor, pairs)
    eta = eta + shift[:, anchor]
    logits = eta[:, None] + shift[:, ids]
    p = np.exp(-np.logaddexp(0.0, -logits))
    if not anchor:
        p[:, 0] = base
    return Correction(ids, logits, p)


def monthly_losses(table, counts):
    neg, pos = counts.T
    return neg @ np.logaddexp(0.0, table.logits) + pos @ np.logaddexp(
        0.0, -table.logits
    )


def gain_update(scores, loss):
    scores *= 2.0 ** (-0.25)
    scores += loss[0] - loss
    assert scores[0] == 0.0


def winner(scores, allowed):
    # NumPy returns the first maximum in the original dictionary's retained ID order.
    return int(allowed[np.argmax(np.round(scores, 12))])


class Gate:
    def __init__(self, start):
        self.current = start
        self.open = None
        self.reviews = []
        self.nominations = []
        self.skips = []
        self.held = []
        self.installs = []

    def issue(self, t, table, scores):
        if self.open is not None:
            self.held.append(t)
            return None
        challenger = winner(scores, table.ids)
        a = table.index(self.current)
        b = table.index(challenger)
        old_score = float(np.round(scores[a], 12))
        new_score = float(np.round(scores[b], 12))
        if new_score <= old_score:
            self.skips.append(t)
            return None
        self.open = dict(
            t=t,
            inc=self.current,
            new=challenger,
            old_score=old_score,
            new_score=new_score,
            eta=table.logits[:, [a, b]].copy(),
        )
        self.nominations.append(t)
        return challenger

    def release(self, t, origin, counts, terminal):
        if self.open is None or self.open["t"] != origin:
            return
        saved = self.open
        self.open = None
        neg, pos = counts.T
        old, new = neg @ np.logaddexp(0.0, saved["eta"]) + pos @ np.logaddexp(
            0.0, -saved["eta"]
        )
        gain = float(old - new)
        valid = int(counts.sum())
        qual = valid > 0 and gain >= math.log(10.0)
        installed = qual and not terminal
        change = dict(
            origin=origin,
            effective=t if installed else None,
            old=saved["inc"],
            new=saved["new"],
            qualifies=qual,
            terminal=terminal,
            installed=installed,
            valid=valid,
            old_loss=float(old),
            new_loss=float(new),
            gain=gain,
            old_score=saved["old_score"],
            new_score=saved["new_score"],
        )
        self.reviews.append(change)
        if installed:
            self.current = saved["new"]
            self.installs.append(change)


@dataclass
class Panel:
    t: int
    mid: int
    q: np.ndarray
    actual: dict
    identities: dict
    tested: dict
    waiting: dict
    nominations: dict
    scores: dict
    weights: np.ndarray | None
    allowed: np.ndarray | None
    history: dict


@dataclass
class Check:
    issues: list
    anchor: int
    second: int
    gates: dict
    warm: dict
    bank: object
    work: Counter


def replay(months, delay, cut, pairs=PAIRS):
    if not 1 <= cut < len(months) or delay not in (1, 2):
        raise ValueError("invalid warm cut or release delay")
    full = np.arange(1 + 4 * len(pairs))
    raw_score = np.zeros(len(full))
    res_score = None
    anchor = fixed = bank = None
    gates = {}
    issues = []
    warm = {}
    work = Counter()
    arrived = []

    def update(origin, t, terminal=False):
        nonlocal raw_score, res_score
        m = months[origin]
        n = int(m.counts.sum())
        for gate in gates.values():
            gate.release(t, origin, m.counts, terminal)
        raw = expert_table(m, pairs)
        loss = monthly_losses(raw, m.counts)
        gain_update(raw_score, loss)
        work["original_releases"] += 1
        work["original_valid_expert_cases"] += n * len(full)
        if anchor is not None:
            res = expert_table(m, pairs, anchor)
            r_loss = monthly_losses(res, m.counts)
            gain_update(res_score, r_loss)
            bank.release(r_loss, n)
            work["residual_live_releases"] += 1
            work["residual_live_valid_expert_cases"] += n * len(res.ids)
            if origin < cut:
                work["late_warm_releases"] += 1
                work["late_warm_valid_rows"] += n
        arrived.append(origin)

    for t, m in enumerate(months):
        if t >= delay:
            update(t - delay, t)
        basic = {"base": m.base, "quarter": m.quarter, "cell72": m.cells72}
        if t == cut:
            assert arrived == list(range(t - delay + 1))
            anchor = winner(raw_score, full)
            ids = domain(anchor, pairs)
            res_score = np.zeros(len(ids))
            bank = prior.Bank(len(ids))
            for origin in arrived:
                saved = months[origin]
                n = int(saved.counts.sum())
                table = expert_table(saved, pairs, anchor)
                los = monthly_losses(table, saved.counts)
                gain_update(res_score, los)
                bank.release(los, n)
                work["recommissioned_blocks"] += 1
                work["recommissioned_valid_rows"] += n
                work["recommissioned_valid_expert_cases"] += n * len(ids)
            fixed = winner(res_score, ids)
            gates = {"protected": Gate(0), "repair": Gate(anchor)}
            warm = dict(
                released=arrived.copy(),
                pending=list(range(t - delay + 1, t)),
                anchor_score=float(raw_score[anchor]),
                second_score=float(res_score[np.searchsorted(ids, fixed)]),
                raw_score=raw_score.copy(),
                residual_score=res_score.copy(),
                weights=bank.weights.copy(),
                allowed=ids.copy(),
            )
        if t < cut:
            for a in ("protected", "repair", "anchor", "fixed", "immediate", "bank"):
                basic[a] = m.base
            issues.append(
                Panel(t, m.mid, m.base, basic, {}, {}, {}, {}, {}, None, None, {})
            )
            continue
        raw = expert_table(m, pairs)
        res = expert_table(m, pairs, anchor)
        ids = {
            "anchor": anchor,
            "fixed": fixed,
            "immediate": winner(res_score, res.ids),
        }
        tests = {}
        pending = {}
        ranks = {}
        scores = {"protected": res_score.copy(), "repair": raw_score.copy()}
        for a, gate in gates.items():
            table, score = (res, res_score) if a == "protected" else (raw, raw_score)
            choice = gate.issue(t, table, score)
            ids[a] = gate.current
            tests[a] = choice
            pending[a] = None if gate.open is None else gate.open["t"]
            ranks[a] = winner(score, table.ids)
        for a in ("protected", "fixed", "immediate"):
            basic[a] = res.probabilities[:, res.index(ids[a])]
        for a in ("repair", "anchor"):
            basic[a] = raw.probabilities[:, raw.index(ids[a])]
        basic["bank"] = res.probabilities @ bank.weights
        issues.append(
            Panel(
                t,
                m.mid,
                m.base,
                basic,
                ids,
                tests,
                pending,
                ranks,
                scores,
                bank.weights.copy(),
                res.ids,
                {},
            )
        )
    for origin in range(len(months) - delay, len(months)):
        update(origin, origin + delay, True)
    return Check(issues, anchor, fixed, gates, warm, bank, work)


def months_from_calendar(blocks, delay):
    cal = prior.Calendar()
    out = []
    histories = []
    for t, b in enumerate(blocks):
        if t >= delay:
            old = blocks[t - delay]
            cal.release(old.mid, old.counts)
        cell, q, quarter = cal.issue(b.mid)
        out.append(
            Month(
                t, b.mid, q, quarter, cell, prior.signed_cells(b.mid % 12 + 1), b.counts
            )
        )
        count = cal.count.sum(axis=0)
        histories.append(
            dict(
                issued_through=b.mid,
                through_month=blocks[t - delay].mid if t >= delay else None,
                valid=int(count.sum()),
                positives=int(count[:, 1].sum()),
                occupied_cells=int(np.sum(count.sum(axis=1) > 0)),
                count_sha256_be_int64_n_s=cal.signatures(),
            )
        )
    return out, histories


def fixtures():
    """A partial warm window moves the winner; pending labels and shares update only on release."""
    rng = np.random.default_rng(130002)
    signs = 2 * np.asarray(list(itertools.product([0, 1], repeat=4)), np.int8) - 1
    pairs = [(0, 1), (2, 3)]
    ab = signs[:, 0] * signs[:, 1]
    cd = signs[:, 2] * signs[:, 3]
    base = np.full(len(signs), 0.5)
    months = []
    for t in range(20):
        eta = 3.0 * ab if t < 4 else 3.0 * ab - 2.0 * cd if t < 12 else -3.0 * ab
        p = 1 / (1 + np.exp(-eta))
        positive = rng.binomial(75, p)
        n = np.column_stack((75 - positive, positive))
        if t == 5:
            n *= 0
        months.append(Month(t, t, base, base, base, signs, n))
    for lag in (1, 2):
        cut = 5
        reference = replay(months, lag, cut, pairs)
        assert reference.anchor == 4
        assert reference.warm["released"] == list(range(cut - lag + 1))
        assert reference.work["late_warm_releases"] == lag - 1
        assert list(reference.warm["allowed"]) == [0, 5, 6, 7, 8]
        assert all(ele not in (1, 2, 3, 4) for ele in reference.issues[cut].allowed)
        assert reference.issues[cut].identities["protected"] == 0
        assert reference.issues[cut].identities["repair"] == 4
        assert all(
            r["old"] in (0, 5, 6, 7, 8) and r["new"] in (0, 5, 6, 7, 8)
            for r in reference.gates["protected"].reviews
        )
        assert reference.gates["protected"].installs
        assert reference.gates["repair"].installs
        # If no original pair is admissible, the empty residual's prior is unit mass.
        blank = replay(months, lag, cut, [])
        assert blank.anchor == blank.second == 0 and np.array_equal(
            blank.issues[cut].weights, np.array([1.0])
        )
    altered = list(months)
    b = months[4]
    altered[4] = Month(
        4, 4, b.base, b.quarter, b.cells72, b.signs, b.counts[:, ::-1].copy()
    )
    one = replay(months, 2, 5, pairs)
    other = replay(altered, 2, 5, pairs)
    assert one.warm["released"][-1] == 3 and one.warm["pending"] == [4]
    for key in ("raw_score", "residual_score", "weights"):
        assert np.array_equal(one.warm[key], other.warm[key])
    assert np.array_equal(one.issues[5].actual["bank"], other.issues[5].actual["bank"])
    assert not np.allclose(one.issues[6].actual["bank"], other.issues[6].actual["bank"])
    # A large last warm block cannot change the protected earlier commissioning choice.
    strong = np.column_stack(((cd < 0) * 30000, (cd > 0) * 30000))
    altered[4] = Month(4, 4, b.base, b.quarter, b.cells72, b.signs, strong)
    assert (
        replay(altered, 1, 5, pairs).anchor == 8
        and replay(altered, 2, 5, pairs).anchor == 4
    )
    return True


def raw_panels():
    """One physical-UTC pass and one raw four-field parser, independent of the source loader."""
    source = HERE / "source"
    capture = json.loads((source / "source_receipt.json").read_bytes())
    raw_path = source / capture["preserved_file"]
    assert sha(raw_path) == capture["gzip_sha256"]
    raw = gzip.decompress(raw_path.read_bytes())
    assert (
        hashlib.sha256(raw).hexdigest() == capture["raw_response_sha256"]
        and len(raw) == capture["raw_response_bytes"]
    )
    rows = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    fields = next(rows)
    assert len(fields) == 4 and len(set(fields)) == 4
    records = defaultdict(set)
    total_records = 0
    minutes = Counter()
    mixed = set()
    rows_per_wall = defaultdict(Counter)
    for row in rows:
        assert len(row) == 4
        t = datetime.fromisoformat(row[0])
        assert t.tzinfo is None and 2017 <= t.year < 2025
        wall = t.replace(minute=0, second=0, microsecond=0)
        tag = (t.minute, t.second, t.microsecond)
        minutes[tag] += 1
        rows_per_wall[wall][tag] += 1
        total_records += 1
        if wall != t:
            mixed.add(wall)
        else:
            records[wall].add(tuple(row[1:]))
    assert 0 < total_records < 100000
    zone = prior.SEATTLE
    hour = prior.HOUR
    start = datetime(2017, 1, 1, tzinfo=zone).astimezone(timezone.utc)
    end = datetime(2025, 1, 1, tzinfo=zone).astimezone(timezone.utc)
    grid = defaultdict(list)
    for n in range((end - start) // hour):
        local = (start + n * hour).astimezone(zone)
        grid[local.replace(tzinfo=None)].append(local)
    monthly = defaultdict(list)
    per = defaultdict(Counter)
    h = hashlib.sha256()
    phase_hash = {k: hashlib.sha256() for k in ("warm", "scored")}
    for wall, instants in sorted(grid.items()):
        if len(instants) != 1:
            continue
        s = instants[0]
        m = prior.month_id(s.year, s.month)
        phase = "warm" if s.year <= 2022 else "scored"
        count = per[phase]
        count["intended"] += 1
        result = records.get(wall, ())
        y = -1
        if wall in mixed:
            count["mixed_cadence_excluded"] += 1
        elif len(result) == 1:
            total, left, right = map(prior.integer, next(iter(result)))
            if total is not None and (
                left is None or right is None or left + right == total
            ):
                y = int(total >= 50)
                count["explicit_zero"] += total == 0
                count["settled_with_unavailable_side"] += left is None or right is None
                count["side1_zero"] += left == 0
                count["side2_zero"] += right == 0
        count["settled"] += y >= 0
        count["positive"] += y == 1
        count["missing"] += y < 0
        day = max(0, s.weekday() - 4)
        cell = 3 * s.hour + day
        bits = ((prior.signed_cells(s.month)[cell] + 1) // 2).tolist()
        text = (
            json.dumps(
                [s.isoformat(), bits, None if y < 0 else y], separators=(",", ":")
            )
            + "\n"
        ).encode()
        h.update(text)
        phase_hash[phase].update(text)
        monthly[m].append((s, cell, y))
    blocks = []
    for mid, group in sorted(monthly.items()):
        stamps, cells, labels = zip(*group, strict=True)
        cells = np.asarray(cells)
        labels = np.asarray(labels)
        frequencies = np.column_stack(
            [np.bincount(cells[labels == v], minlength=72) for v in (0, 1)]
        )
        blocks.append(prior.Block(mid, list(stamps), cells, labels, frequencies))
    assert len(blocks) == WARM + SCORE
    assert per["warm"]["intended"] == 52572 and per["scored"]["intended"] == 17540
    assert len(mixed) == 744 and all((d.year, d.month) == (2022, 5) for d in mixed)
    assert all(
        rows_per_wall[d] == Counter({(minute, 0, 0): 1 for minute in (0, 15, 30, 45)})
        for d in mixed
    )
    assert sum(v for (m, ss, mic), v in minutes.items() if m or ss or mic) == 3 * len(
        mixed
    )
    return blocks, dict(
        original_exact_hour_contract="unavailable",
        supplemental_affected_wall_hours=len(mixed),
        subhour_records=3 * len(mixed),
        masked_zero_minute_rows=len(mixed),
        raw_sha256=capture["raw_response_sha256"],
        raw_csv_headers=fields,
        records=total_records,
        coverage=dict(per),
        sample_sha256=h.hexdigest(),
        phase_sample_sha256={k: v.hexdigest() for k, v in phase_hash.items()},
    )


def period_metrics(y, probabilities):
    keep = y >= 0
    v = y[keep]
    n = len(v)
    output = dict(
        intended=len(y),
        settled=n,
        missing=len(y) - n,
        positives=int(v.sum()),
        negatives=int(n - v.sum()),
        arms={},
        comparisons={},
    )
    losses = {
        a: np.where(v == 1, -np.log(p[keep]), -np.log1p(-p[keep]))
        for a, p in probabilities.items()
    }
    for a, p in probabilities.items():
        total = math.fsum(losses[a])
        actions = {}
        for threshold in (0.2, 0.5, 0.8):
            alert = p >= threshold
            fp = int(np.sum(alert & (y == 0)))
            fn = int(np.sum(~alert & (y == 1)))
            actions[f"{threshold:.2f}"] = dict(
                issued_alerts=int(alert.sum()),
                alerts=int(np.sum(alert & keep)),
                missing_alerts=int(np.sum(alert & ~keep)),
                false_alarms=fp,
                misses=fn,
                true_positives=int(np.sum(alert & (y == 1))),
                true_negatives=int(np.sum(~alert & (y == 0))),
                unit_cost_errors=fp + fn,
                exact_threshold=int(np.sum((p == threshold) & keep)),
                weighted_cost=threshold * fp + (1 - threshold) * fn,
            )
        output["arms"][a] = dict(
            loss_nats=total,
            nats_per_1000=1000 * total / n if n else None,
            actions=actions,
        )
    for a, b in itertools.permutations(probabilities, 2):
        pa, pb = probabilities[a], probabilities[b]
        d = math.fsum(losses[a] - losses[b])
        changed = pa != pb
        actions = {}
        for t in (0.2, 0.5, 0.8):
            on = (pa >= t) & (pb < t)
            off = (pa < t) & (pb >= t)
            on0 = int(np.sum(on & (y == 0)))
            on1 = int(np.sum(on & (y == 1)))
            off0 = int(np.sum(off & (y == 0)))
            off1 = int(np.sum(off & (y == 1)))
            fp = on0 - off0
            fn = off1 - on1
            actions[f"{t:.2f}"] = dict(
                on_y0=on0,
                on_y1=on1,
                off_y0=off0,
                off_y1=off1,
                on_missing=int(np.sum(on & ~keep)),
                off_missing=int(np.sum(off & ~keep)),
                unit_cost_difference=fp + fn,
                weighted_cost_difference=t * fp + (1 - t) * fn,
                delta_false_alarms=fp,
                delta_misses=fn,
                delta_alerts=on0 + on1 - off0 - off1,
                action_flips=on0 + on1 + off0 + off1,
                issued_action_flips=int(np.sum(on | off)),
            )
        output["comparisons"][a + "_minus_" + b] = dict(
            paired_nats=d,
            nats_per_1000=1000 * d / n if n else None,
            changed_probabilities=int(np.sum(changed & keep)),
            changed_issued_probabilities=int(changed.sum()),
            actions=actions,
        )
    return output


def compare_numbers(actual, expected, path=(), tol=1e-8):
    if isinstance(expected, dict):
        for k, v in expected.items():
            if k not in actual:
                raise AssertionError(("missing", *path, k))
            compare_numbers(actual[k], v, (*path, k), tol)
    elif isinstance(expected, (float, np.floating)):
        try:
            close(actual, expected, tol)
        except AssertionError as e:
            raise AssertionError((path, actual, expected)) from e
    else:
        assert expected == actual, (path, expected, actual)


ARMS = (
    "protected",
    "repair",
    "anchor",
    "fixed",
    "immediate",
    "bank",
    "base",
    "quarter",
    "cell72",
)
GATES = ("protected", "repair")


def ledger_panels(directory, blocks, runs, months):
    paths = {clock: [] for clock in CLOCKS}
    err = Counter()
    shadow_err = Counter()
    cells_checked = Counter()
    shadow_count = Counter()
    with gzip.open(directory / "panels.csv.gz", "rt", newline="") as inp:
        grouped = itertools.groupby(
            csv.DictReader(inp), lambda r: (r["clock"], int(r["block"]))
        )
        for (clock, t), group in grouped:
            rows = list(group)
            run = runs[clock]
            block = blocks[t]
            issue = run.issues[t]
            assert t == len(paths[clock])
            assert (
                len(rows) == len(block.dates)
                and prior.name(block.mid) == rows[0]["month"]
            )
            expected_phase = "warm" if t < WARM else "scored"
            assert all(
                r["phase"] == expected_phase
                and r["issue_time"] == block.dates[0].isoformat()
                and r["timestamp"] == d.isoformat()
                and int(r["cell"]) == c
                and (-1 if r["y"] == "" else int(r["y"])) == y
                for r, d, c, y in zip(
                    rows, block.dates, block.cells, block.outcome, strict=True
                )
            )
            actual = {a: np.array([float(r["p_" + a]) for r in rows]) for a in ARMS}
            panel_hash = hashlib.sha256()
            for a in (
                "base",
                "quarter",
                "cell72",
                "anchor",
                "fixed",
                "immediate",
                "bank",
                "repair",
                "protected",
            ):
                panel_hash.update(actual[a].astype(">f8").tobytes())
            for a, p in actual.items():
                expected = issue.actual[a][block.cells]
                diff = float(np.max(abs(p - expected)))
                assert diff < 2e-10, (clock, t, a, diff)
                err[a] = max(err[a], diff)
                cells_checked[clock, expected_phase] += len(p)
            paths[clock].append(actual)
            for a in GATES:
                ident = issue.tested.get(a)
                values = [r["shadow_" + a] for r in rows]
                if ident is None:
                    assert all(v == "" for v in values)
                else:
                    f = expert_table(
                        months[clock][t], PAIRS, run.anchor if a == "protected" else 0
                    )
                    target = f.probabilities[block.cells, f.index(ident)]
                    panel_hash.update(np.array(values, dtype=">f8").tobytes())
                    diff = float(np.max(abs(np.asarray(values, float) - target)))
                    assert diff < 2e-12
                    shadow_count[clock, a] += len(rows)
                    shadow_err[a] = max(shadow_err[a], diff)
                issue.history["panel_hash"] = panel_hash.hexdigest()
    for clock in CLOCKS:
        assert len(paths[clock]) == len(blocks)
    return paths, dict(
        max_abs_probability_error=err,
        max_shadow_probability_error=shadow_err,
        total_served_probabilities=sum(cells_checked.values()),
        total_shadow_probabilities=sum(shadow_count.values()),
        served_by_phase={
            k: {phase: cells_checked[k, phase] for phase in ("warm", "scored")}
            for k in CLOCKS
        },
        issued_shadows_by_arm={
            k: {a: shadow_count[k, a] for a in GATES} for k in CLOCKS
        },
    )


def bank_ledger(directory, runs):
    checked = masked = 0
    maxerr = 0.0
    seen = Counter()
    with gzip.open(directory / "bank_weights.csv.gz", "rt", newline="") as inp:
        rows = csv.reader(inp)
        assert next(rows) == ["clock", "block", "month", *[str(i) for i in range(K)]]
        for clock, num, month, *row in rows:
            t = int(num)
            run = runs[clock]
            issue = run.issues[t]
            assert prior.name(issue.mid) == month
            if t < WARM:
                assert not any(v for v in row)
                continue
            assert t == WARM + seen[clock]
            seen[clock] += 1
            actual = np.array(row, np.float64)
            assert len(actual) == K
            expected = np.zeros(K)
            expected[issue.allowed] = issue.weights
            ineligible = np.ones(K, bool)
            ineligible[issue.allowed] = False
            assert np.all(actual[ineligible] == 0) and np.all(actual[issue.allowed] > 0)
            close(math.fsum(actual), 1.0, 1e-13)
            issue.history["weight_bytes"] = actual.astype(">f8").tobytes()
            difference = float(np.max(abs(actual - expected)))
            assert difference < 2e-11
            maxerr = max(maxerr, difference)
            checked += len(issue.allowed)
            masked += int(ineligible.sum())
    assert all(seen[c] == SCORE for c in CLOCKS)
    return dict(
        positive_weights_checked=checked,
        required_zero_weights_checked=masked,
        max_abs_weight_error=maxerr,
    )


def check_outcomes(report, runs, paths, blocks):
    paired = {}
    loss = {}
    periods = Counter()
    for clock in CLOCKS:
        all_data = report["clocks"][clock]

        def check(actual, idx):
            y = np.concatenate([blocks[t].outcome for t in idx])
            p = {a: np.concatenate([paths[clock][t][a] for t in idx]) for a in ARMS}
            ref = period_metrics(y, p)
            assert len(actual["comparisons"]) == 36 and set(actual["arms"]) == set(ARMS)
            expected_pairs = {k: ref["comparisons"][k] for k in actual["comparisons"]}
            assert len({frozenset(k.split("_minus_")) for k in expected_pairs}) == 36
            ref["comparisons"] = expected_pairs
            compare_numbers(actual, ref)
            periods[clock] += 1

        for t in range(WARM, WARM + SCORE):
            check(all_data["months"][prior.name(blocks[t].mid)], [t])
        for year in (2023, 2024):
            check(
                all_data["years"][str(year)],
                [t for t, b in enumerate(blocks) if b.mid // 12 == year],
            )
        check(all_data["all"], list(range(WARM, WARM + SCORE)))
        primary = all_data["all"]["comparisons"]["protected_minus_repair"][
            "paired_nats"
        ]
        # Independent state-based forecast, including corrected bases, bypasses the issued float ledger.
        contributions = {a: [] for a in ARMS}
        for b, issue in zip(blocks[WARM:], runs[clock].issues[WARM:], strict=True):
            neg, pos = b.counts.T
            for a, p in issue.actual.items():
                contributions[a].extend(-neg * np.log1p(-p) - pos * np.log(p))
        loss[clock] = {a: math.fsum(values) for a, values in contributions.items()}
        for a, total in loss[clock].items():
            close(total, all_data["all"]["arms"][a]["loss_nats"], 2e-8)
        close(primary, loss[clock]["protected"] - loss[clock]["repair"], 2e-8)
        paired[clock] = primary
    return dict(
        protected_minus_repair_nats=paired,
        independent_model_loss_nats=loss,
        period_summaries_checked=dict(periods),
        thresholds_checked=[0.2, 0.5, 0.8],
        pairs_per_period=36,
    )


def receipt_review(observed, event):
    # The gate records before the fresh block and settles it only from that trajectory.
    exp = dict(
        block_id=event["origin"],
        incumbent_id=event["old"],
        nominee_id=event["new"],
        valid_count=event["valid"],
        terminal=event["terminal"],
        installed=event["installed"],
        qualified=event["qualifies"],
        effective_issue_id=event["effective"],
    )
    subset(observed, exp)
    for key, val in (
        ("incumbent_loss", event["old_loss"]),
        ("nominee_loss", event["new_loss"]),
        ("incumbent_score", event["old_score"]),
        ("nominee_score", event["new_score"]),
        ("gain", event["gain"]),
        ("threshold", math.log(10.0)),
    ):
        close(observed[key], val, 2e-8)


def source_provenance(source, blocks):
    folder = HERE / "source"
    cover = json.loads((folder / "coverage.json").read_bytes())
    assert (
        source["sample_sha256"] == cover["sample_sha256"]
        and source["raw_sha256"] == cover["raw_sha256"]
    )
    assert source["raw_csv_headers"] == [
        cover["fields"][a] for a in ("date", "total", "side1", "side2")
    ]
    schema = {"warm": "warm", "scored": "deployment"}
    for phase, key in schema.items():
        assert source["phase_sample_sha256"][phase] == cover["phase_sample_sha256"][key]
        details = source["coverage"][phase]
        for old, new in (
            ("intended", "intended"),
            ("settled", "settled"),
            ("positive", "positive"),
            ("missing", "unsettled"),
            ("explicit_zero", "total_zero"),
            ("side1_zero", "side1_zero"),
            ("side2_zero", "side2_zero"),
        ):
            assert details[old] == cover["phases"][key].get(new, 0), (
                phase,
                new,
                details[old],
                cover["phases"][key].get(new, 0),
            )
    for b in blocks:
        monthly = cover["months"][prior.name(b.mid)]
        subset(monthly, dict(intended=len(b.dates), settled=int(b.counts.sum())))
        assert int(b.counts[:, 1].sum()) == monthly.get("positive", 0)


def installations(runs, months, blocks):
    result = {}
    for clock, run in runs.items():
        stats = {}
        components = {}
        for arm in GATES:
            events = run.gates[arm].installs
            listing = []
            for i, event in enumerate(events):
                start = event["effective"]
                next_change = (
                    events[i + 1]["effective"] if i + 1 < len(events) else len(blocks)
                )
                comparison = []
                for t in range(start, len(blocks)):
                    b = blocks[t]
                    table = expert_table(
                        months[clock][t], PAIRS, run.anchor if arm == "protected" else 0
                    )
                    old, new = map(table.index, (event["old"], event["new"]))
                    diff = table.probabilities[:, new] - table.probabilities[:, old]
                    # Original IDs can represent the same function on a month/stratum.
                    y = b.outcome
                    physical = diff[b.cells]
                    valid = y >= 0
                    z = monthly_losses(table, b.counts)
                    comparison.append(
                        dict(
                            t=t,
                            month=prior.name(b.mid),
                            new_minus_old_nats=float(z[new] - z[old]),
                            eligible=int(valid.sum()),
                            changed=int(np.sum((physical != 0) & valid)),
                            changed_beyond_tolerance=int(
                                np.sum((np.abs(physical) > 1e-12) & valid)
                            ),
                            first_changed_valid=next(
                                (
                                    s.isoformat()
                                    for bdiff, ok, s in zip(
                                        physical, valid, b.dates, strict=True
                                    )
                                    if ok and bdiff != 0
                                ),
                                None,
                            ),
                        )
                    )
                stats_tail = math.fsum(c["new_minus_old_nats"] for c in comparison)
                listing.append(
                    dict(
                        **event,
                        until_next_change_nats=math.fsum(
                            c["new_minus_old_nats"]
                            for c in comparison
                            if c["t"] < next_change
                        ),
                        through_horizon_nats=stats_tail,
                        months=comparison,
                    )
                )
            stats[arm] = listing
            components[arm] = math.fsum(e["through_horizon_nats"] for e in listing)
        stats["telescoped_protected_minus_repair"] = (
            components["protected"] - components["repair"]
        )
        result[clock] = stats
    return result


def published_cut_fixture():
    data = json.loads((ROUND / "prototype/cut_fixture.json").read_bytes())
    months = []
    for t, item in enumerate(data["rows"]):
        q = np.asarray(item["base"])
        z = np.asarray(item["signs"])
        y = np.asarray(item["labels"])
        n = np.column_stack((y == 0, y == 1)).astype(int)
        months.append(Month(t, t, q, q, q, z, n))
    for lag in CLOCKS.values():
        ref = data["clocks"][str(lag)]
        run = replay(months, lag, data["warm_blocks"], data["pairs"])
        w = run.warm
        i = run.issues[3]
        j = run.issues[4]
        assert run.anchor == ref["anchor_id"] and run.second == ref["cut"]["winner_id"]
        assert (
            w["released"] == ref["arrived_warm_ids"]
            and w["pending"] == ref["pending_warm_ids"]
        )
        for a, b in (
            (w["raw_score"], ref["original_scores_at_cut"]),
            (w["residual_score"], ref["cut"]["scores"]),
            (w["weights"], ref["cut"]["bank_weights"]),
            (j.weights, ref["after_next_release"]["bank_weights"]),
            (j.scores["protected"], ref["after_next_release"]["scores"]),
        ):
            np.testing.assert_allclose(a, b, atol=1e-10, rtol=0)
        assert (
            w["allowed"].tolist()
            == ref["cut"]["legal_ids"]
            == ref["after_next_release"]["legal_ids"]
        )
        for a, b in (
            ("base", "base"),
            ("anchor", "A_only"),
            ("fixed", "fixed_warm_two"),
            ("bank", "bank"),
        ):
            np.testing.assert_allclose(
                i.actual[a], ref["first_scored_forecasts"][b], atol=1e-14, rtol=0
            )
    return True


def check_receipts(directory):
    paths = [
        HERE / "source/source_lock.json",
        HERE / "protocol_lock.json",
        HERE / "source/implementation_lock.json",
        ROUND / "prototype/model_lock.json",
        HERE / "implementation_lock.json",
    ]
    all_inputs = {}
    for path in [
        *paths,
        HERE / "source/amendment_lock.json",
        HERE / "supplemental_lock.json",
    ]:
        m = json.loads(path.read_bytes())
        for name, wanted in m["sha256"].items():
            if name in all_inputs:
                assert wanted == all_inputs[name]
            else:
                assert sha(ROOT / name) == wanted, (path, name)
                all_inputs[name] = wanted
    m = json.loads(paths[-1].read_bytes())
    zip_path = HERE / "execution_files.zip"
    assert sha(zip_path) == m["package_sha256"]
    with ZipFile(zip_path) as files:
        for name, d in m["sha256"].items():
            if not name.endswith(".gz"):
                assert hashlib.sha256(files.read(name)).hexdigest() == d
    execution = json.loads((directory / "execution_receipt.json").read_bytes())
    assert (
        sha(paths[-1]) == execution["implementation_lock_sha256"]
        and execution["identical_passes"] == 3
    )
    for name, d in execution["sha256"].items():
        assert sha(directory / name) == d
    src = json.loads((HERE / "source/source_receipt.json").read_bytes())
    dates = [json.loads(path.read_bytes())["locked_utc"] for path in paths]
    reporting = json.loads((HERE / "registered_outcome.json").read_bytes())
    assert reporting["primary_protected_minus_repair_nats"] is None
    for losses in reporting["cumulative_loss_by_clock"].values():
        assert all(v is None for v in losses.values())
    assert set(reporting["cumulative_loss_by_clock"]) == set(CLOCKS)
    mapdoc = json.loads((HERE / "source/field_mapping.json").read_bytes())
    assert (
        sha(HERE / "source/catalog.json") == mapdoc["catalog_sha256"]
        and sha(HERE / "source/field_mapping.json") == src["field_mapping_sha256"]
    )
    attempts = src["responses"]
    assert len(attempts) == 2 and {r["host"] for r in attempts} == {
        "data.seattle.gov",
        "cos-data.seattle.gov",
    }
    assert all(
        not r["eligible_under_original_protocol"]
        and r["raw_response_sha256"] == src["raw_response_sha256"]
        and r["response_http"] == 200
        for r in attempts
    )
    amendment = json.loads((HERE / "source/amendment_lock.json").read_bytes())[
        "locked_utc"
    ]
    supplemental = json.loads((HERE / "supplemental_lock.json").read_bytes())[
        "locked_utc"
    ]
    ordered = [
        dates[0],
        dates[1],
        mapdoc["catalog_request_setup_utc"],
        mapdoc["catalog_file_completed_utc"],
        mapdoc["registered_utc"],
        attempts[0]["request_setup_utc"],
        attempts[0]["first_response_file_completed_utc"],
        attempts[1]["request_setup_utc"],
        attempts[1]["first_response_file_completed_utc"],
        src["preserved_utc"],
        amendment,
        supplemental,
        dates[2],
        dates[4],
        execution["started_utc"],
        execution["finished_utc"],
    ]
    order = [datetime.fromisoformat(v) for v in ordered]
    assert order == sorted(order)
    assert datetime.fromisoformat(dates[3]) <= datetime.fromisoformat(dates[4])
    return execution, dict(
        locked_inputs=len(all_inputs),
        locks={
            str(p.relative_to(ROUND)): sha(p)
            for p in [
                *paths,
                HERE / "source/amendment_lock.json",
                HERE / "supplemental_lock.json",
            ]
        },
        archived_implementation_sha256=sha(zip_path),
        execution_receipt_sha256=sha(directory / "execution_receipt.json"),
        execution_artifacts=execution["sha256"],
        results_sha256=sha(directory / "results.json"),
    )


def domain_check(directory):
    d = json.loads((directory / "domain.json").read_bytes())
    assert d["axes"] == [23, 11, 3] and set(d["policies"]) == set(ARMS)
    assert d["entries"] == [
        None,
        *([i, j, offset] for i, j in PAIRS for offset in OFFSETS),
    ]
    assert d["predicates"] == [
        *(f"hour>={h}" for h in range(1, 24)),
        *(f"month>={m}" for m in range(2, 13)),
        "working_day",
        "saturday",
        "sunday",
    ]


def reconcile_issues(directory, blocks, runs, history, execution):
    issue_seen = Counter()
    terminal = defaultdict(list)
    h = {c: hashlib.sha256() for c in CLOCKS}
    cuts = json.loads((directory / "commission.json").read_bytes())
    for clock, run in runs.items():
        assert len(run.issues) == len(blocks)
    with gzip.open(directory / "issues.jsonl.gz", "rt", newline="") as inp:
        for line in inp:
            r = json.loads(line)
            clock = r["clock"]
            t = r["block"]
            gap = CLOCKS[clock]
            run = runs[clock]
            ordinary = r["kind"] == "issue"
            assert ordinary or r["kind"] == "terminal"
            if ordinary:
                assert issue_seen[clock] == t
                issue_seen[clock] += 1
                i = run.issues[t]
                b = blocks[t]
                due = i.t - gap if i.t >= gap else None
                if t == WARM:
                    h[clock].update(
                        json.dumps(
                            cuts[clock], sort_keys=True, separators=(",", ":")
                        ).encode()
                    )
                if i.weights is not None:
                    h[clock].update(i.history["weight_bytes"])
                subset(
                    r,
                    dict(
                        due=due,
                        issue_time=b.dates[0].isoformat(),
                        phase="warm" if t < WARM else "scored",
                        month=prior.name(b.mid),
                        panel_sha256=i.history["panel_hash"],
                        pending_origins=list(
                            range(0 if due is None else due + 1, t + 1)
                        ),
                    ),
                )
                subset(r["history"], history[clock][t])
                for a, detail in r["arms"].items():
                    if a in GATES:
                        exp = i.identities.get(a, 0)
                        new = i.tested.get(a)
                        test = i.waiting.get(a)
                        subset(
                            detail,
                            dict(
                                incumbent_id=exp,
                                nominee_id=new,
                                pending_review_block=test,
                            ),
                        )
                        if t >= WARM:
                            table = domain(run.anchor if a == "protected" else 0, PAIRS)
                            score = i.scores[a]
                            if test is None or test == t:
                                close(
                                    detail["incumbent_score"],
                                    float(
                                        np.round(score[np.searchsorted(table, exp)], 12)
                                    ),
                                    2e-8,
                                )
                            else:
                                assert detail["incumbent_score"] is None
                            if new is not None:
                                close(
                                    detail["nominee_score"],
                                    float(
                                        np.round(score[np.searchsorted(table, new)], 12)
                                    ),
                                    2e-8,
                                )
                            else:
                                assert detail["nominee_score"] is None
                    else:
                        subset(detail, dict(nominee_id=None, pending_review_block=None))
                    anchor = None if t < WARM or a == "base" else run.anchor
                    full_id = (
                        0
                        if t < WARM or a == "base"
                        else None
                        if a == "bank"
                        else i.identities[a]
                    )
                    subset(detail, dict(anchor_id=anchor, incumbent_id=full_id))
                    if "served_ids" in detail:
                        if t < WARM or a == "base":
                            tags = []
                        elif a == "bank":
                            tags = None
                        elif a in ("repair", "anchor"):
                            tags = [full_id] if full_id else []
                        else:
                            tags = [j for j in (anchor, full_id) if j]
                        assert detail["served_ids"] == tags, (
                            clock,
                            t,
                            a,
                            detail["served_ids"],
                            tags,
                        )
                    if "residual_id" in detail:
                        assert detail["residual_id"] == (
                            full_id
                            if t >= WARM and a in ("protected", "fixed", "immediate")
                            else None
                        )
            else:
                due = t
                terminal[clock].append(due)
                assert r["due"] == t
            h[clock].update(
                json.dumps(r, sort_keys=True, separators=(",", ":")).encode()
            )
            if due is None:
                assert not any(v is not None for v in r["release"].values())
                continue
            b = blocks[due]
            for a, release in r["release"].items():
                subset(
                    release,
                    dict(
                        block_id=due,
                        terminal=not ordinary,
                        row_count=len(b.dates),
                        valid_count=int(b.counts.sum()),
                    ),
                )
                events = (
                    {e["origin"]: e for e in run.gates[a].reviews} if a in GATES else {}
                )
                if due in events:
                    event = events[due]
                    pairs = [run.anchor] if a == "protected" and run.anchor else []
                    receipt_review(release["review"], event)
                    subset(
                        release["review"],
                        dict(
                            anchor_id=run.anchor,
                            incumbent_served_ids=pairs
                            + ([event["old"]] if event["old"] else []),
                            nominee_served_ids=pairs
                            + ([event["new"]] if event["new"] else []),
                        ),
                    )
                else:
                    assert release["review"] is None
    fingerprints = {}
    for c in CLOCKS:
        assert issue_seen[c] == len(blocks) and terminal[c] == list(
            range(len(blocks) - CLOCKS[c], len(blocks))
        )
        fingerprints[c] = h[c].hexdigest()
    assert fingerprints == execution["forecast_fingerprints"]
    return fingerprints


def native_timing(directory, blocks):
    data = json.loads((directory / "timing.json").read_bytes())
    assert len(data["passes"]) == 3
    for clock, gap in CLOCKS.items():
        for native in (
            "calendar_joint",
            "protected",
            "repair",
            "bank",
            "anchor",
            "fixed",
            "immediate",
            "base",
        ):
            expected = Counter(commission=1)
            rows = Counter(commission=0)
            for t, b in enumerate(blocks):
                s = "warm" if t < WARM else "scored"
                n = len(b.dates)
                issue = (
                    "cut_issue"
                    if t == WARM and native != "calendar_joint"
                    else s + "_issue"
                )
                for tag in (
                    issue,
                    ("terminal" if t + gap >= len(blocks) else s) + "_release",
                ):
                    expected[tag] += 1
                    rows[tag] += n
            for p in data["passes"]:
                target = p["clocks"][clock]
                if native != "calendar_joint":
                    assert (
                        0
                        <= target["cut_commission_subset_ns"][native]
                        <= target["elapsed_ns"][native]["cut_issue"]
                    )
                assert (
                    expected == target["calls"][native]
                    and rows == target["cases"][native]
                )
            for op in expected:
                times = [
                    p["clocks"][clock]["elapsed_ns"][native][op] for p in data["passes"]
                ]
                assert (
                    min(times) > 0
                    and statistics.median(times) == data["medians"][clock][native][op]
                )
    return dict(
        repeated_passes=3,
        clocks=2,
        owners_per_clock=8,
        case_call_and_median_checks=True,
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
        wall = n + int(mo in (3, 11))
        subset(
            rec,
            dict(
                month=prior.name(b.mid),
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


def cut_receipt(run, blocks):
    t = WARM
    cut = run.issues[t]
    return dict(
        anchor_id=run.anchor,
        second_id=run.second,
        residual_eligible=len(cut.allowed),
        excluded_ids=sorted(set(range(K)) - set(map(int, cut.allowed))),
        originally_released_at_cut=len(run.warm["released"]),
        select_through=prior.name(blocks[run.warm["released"][-1]].mid),
        initially_pending=[prior.name(blocks[i].mid) for i in run.warm["pending"]],
        anchor_score=run.warm["anchor_score"],
        fixed_residual_score=run.warm["second_score"],
        independent_work=dict(run.work),
        gates={
            a: dict(
                nominations=g.nominations,
                held=g.held,
                skipped=g.skips,
                closures=len(g.reviews),
                installations=g.installs,
                terminal_qualifications=[
                    ev["origin"]
                    for ev in g.reviews
                    if ev["terminal"] and ev["qualifies"]
                ],
            )
            for a, g in run.gates.items()
        },
    )


def checked_effect(reference, batches):
    first = {}
    counts = Counter()
    deltas = []
    monthly = []
    recoup = None
    for t, b, new, old in batches:
        exact = new != old
        material = np.abs(new - old) > 1e-12
        v = b.outcome >= 0
        counts.update(
            intended=len(v),
            valid=int(v.sum()),
            missing=int((~v).sum()),
            probability_ties=int(np.sum(~exact & v)),
            issued_probability_ties=int(np.sum(~exact)),
            distinct_valid_forecasts=int(np.sum(exact & v)),
            materially_changed_valid=int(np.sum(material & v)),
            materially_changed_issued=int(material.sum()),
        )
        for field, mask in (
            ("first_intended", np.ones(len(v), bool)),
            ("first_valid", v),
            ("first_exactly_changed_valid", exact & v),
            ("first_materially_changed_issued", material),
            ("first_materially_changed_valid", material & v),
        ):
            if field not in first and np.any(mask):
                first[field] = b.dates[np.flatnonzero(mask)[0]].isoformat()
        y = b.outcome[v]
        p = new[v]
        q = old[v]
        delta = math.fsum(
            np.where(y == 1, np.log(q) - np.log(p), np.log1p(-q) - np.log1p(-p))
        )
        deltas.append(delta)
        total = math.fsum(deltas)
        mo = prior.name(b.mid)
        if recoup is None and total < 0:
            recoup = mo
        monthly.append(
            dict(
                block=t,
                month=mo,
                valid=int(v.sum()),
                new_minus_old_nats=delta,
                cumulative_nats=total,
            )
        )
    for k in (
        "intended",
        "valid",
        "missing",
        "probability_ties",
        "issued_probability_ties",
        "distinct_valid_forecasts",
        "materially_changed_valid",
        "materially_changed_issued",
    ):
        assert counts[k] == reference[k], (k, counts[k], reference[k])
    for k in (
        "first_intended",
        "first_valid",
        "first_exactly_changed_valid",
        "first_materially_changed_issued",
        "first_materially_changed_valid",
    ):
        assert reference[k] == first.get(k), (k, reference[k], first.get(k))
    assert reference["first_negative_cumulative_month"] == recoup
    assert len(reference["monthly_path"]) == len(monthly)
    for actual, want in zip(reference["monthly_path"], monthly, strict=True):
        compare_numbers(actual, want)
    close(reference["new_minus_old_nats"], math.fsum(deltas), 2e-8)
    return math.fsum(deltas)


def attribution_checks(result, raw, runs, blocks, paths, months):
    for c, run in runs.items():
        report = result["clocks"][c]["attribution"]
        cut = run.anchor

        def compatible(t, anchor, slot):
            # Float equality is implementation-dependent. Recreate the specified exp-sign convention;
            # independent cell integrals above check the same signed effects and losses without it.
            m = months[c][t]
            b = blocks[t]
            if anchor == slot == 0:
                return paths[c][t]["base"]
            eta = np.log(m.base) - np.log1p(-m.base)
            for entry in (anchor, slot):
                if entry:
                    left, right = PAIRS[(entry - 1) // 4]
                    eta += (
                        OFFSETS[(entry - 1) % 4] * m.signs[:, left] * m.signs[:, right]
                    )
            e = np.exp(-np.abs(eta))
            return np.where(eta >= 0, 1 / (1 + e), e / (1 + e))[b.cells]

        components = {}
        for a, g in run.gates.items():
            rec = report["by_arm"][a]
            prefix = cut if a == "protected" else 0
            assert len(rec["reviews"]) == len(g.reviews) and len(
                rec["installations"]
            ) == len(g.installs)
            for actual, expected in zip(rec["reviews"], g.reviews, strict=True):
                receipt_review(actual, expected)
                close(actual["gain_recomputed_nats"], expected["gain"], 1e-8)
            batch = []
            active = {x["effective"] for x in g.installs}
            for idx, (o, event, brief) in enumerate(
                zip(rec["installations"], g.installs, raw[c][a], strict=True)
            ):
                for key, end in (
                    (
                        "until_next_change",
                        g.installs[idx + 1]["effective"]
                        if idx + 1 < len(g.installs)
                        else len(blocks),
                    ),
                    ("through_horizon", len(blocks)),
                ):
                    want = brief[key + "_nats"]
                    pairs = []
                    equal = opposite = 0
                    old = event["old"]
                    new = event["new"]
                    for t in range(event["effective"], end):
                        newp = compatible(t, prefix, new)
                        oldp = compatible(t, prefix, old)
                        b = blocks[t]
                        pairs.append((t, b, newp, oldp))
                        if old and new:
                            z = months[c][t].signs[b.cells]
                            i, j = PAIRS[(old - 1) // 4]
                            left, right = PAIRS[(new - 1) // 4]
                            agree = z[:, i] * z[:, j] == z[:, left] * z[:, right]
                            equal += int(agree.sum())
                            opposite += int((~agree).sum())
                    close(checked_effect(o[key], pairs), want, 2e-8)
                    if not (old and new):
                        assert all(
                            o[key][name] is None
                            for name in (
                                "equal_pair_product_issued",
                                "opposite_pair_product_issued",
                                "same_unsigned_pair_id",
                            )
                        )
                    else:
                        subset(
                            o[key],
                            dict(
                                equal_pair_product_issued=equal,
                                opposite_pair_product_issued=opposite,
                                same_unsigned_pair_id=(old - 1) // 4 == (new - 1) // 4,
                            ),
                        )
                batch.append(brief["through_horizon_nats"])
            components[a] = math.fsum(batch)
            close(components[a], rec["suffix_nats_vs_anchor"], 2e-8)
            close(components[a], rec["observed_nats_vs_anchor"], 2e-8)
            for trace, i in zip(rec["timeline"], run.issues[WARM:], strict=True):
                subset(
                    trace,
                    dict(
                        block=i.t,
                        month=prior.name(i.mid),
                        anchor_id=cut,
                        incumbent_id=i.identities[a],
                        nominee_id=i.tested[a],
                        pending_review_block=i.waiting[a],
                        installed=i.t in active,
                        active_terms=int(prefix != 0) + int(i.identities[a] != 0),
                    ),
                )
        identity = report["primary_identity"]
        close(identity["protected_suffix_nats"], components["protected"], 2e-8)
        close(identity["repair_suffix_nats"], components["repair"], 2e-8)
        close(
            identity["suffix_contribution_nats"],
            components["protected"] - components["repair"],
            2e-8,
        )
        wait = report["fixed_warm_contender"]
        installs = run.gates["protected"].installs
        eff = installs[0]["effective"] if installs else len(blocks)
        subset(
            wait,
            dict(
                anchor_id=cut,
                commissioned_residual_id=run.second,
                first_installed_residual_id=installs[0]["new"] if installs else None,
                first_effective_month=prior.name(blocks[eff].mid) if installs else None,
                matched_first_install=installs[0]["new"] == run.second
                if installs
                else None,
            ),
        )
        for name, period in (
            ("fixed_minus_protected_before_first_fill", range(WARM, eff)),
            ("fixed_minus_protected_since_first_fill", range(eff, len(blocks))),
        ):
            checked_effect(
                wait[name],
                [
                    (t, blocks[t], paths[c][t]["fixed"], paths[c][t]["protected"])
                    for t in period
                ],
            )
        if installs:
            for tag, arm, end in (
                (
                    "first_installed_residual_if_commissioned_minus_anchor_pre_install",
                    "anchor",
                    eff,
                ),
                (
                    "first_installed_residual_if_commissioned_minus_protected_full_window",
                    "protected",
                    len(blocks),
                ),
            ):
                checked_effect(
                    wait[tag],
                    [
                        (
                            t,
                            blocks[t],
                            compatible(t, cut, installs[0]["new"]),
                            paths[c][t][arm],
                        )
                        for t in range(WARM, end)
                    ],
                )


def commission_receipts(directory, blocks, runs):
    document = json.loads((directory / "commission.json").read_bytes())
    err = Counter()
    checked = 0
    for clock, run in runs.items():
        w = run.warm
        for a, rec in document[clock].items():
            if a == "base":
                assert rec is None
                continue
            subset(
                rec,
                dict(
                    anchor_id=run.anchor,
                    eligible_residual_ids=w["allowed"].tolist(),
                    arrived_warm_block_ids=w["released"],
                    pending_warm_block_ids=w["pending"],
                    arrived_warm_valid_rows=sum(
                        int(blocks[t].counts.sum()) for t in w["released"]
                    ),
                    selected_residual_id=run.second if a == "fixed" else None,
                ),
            )
            for key, ref in (
                ("original_scores_at_cut", w["raw_score"]),
                (
                    "residual_scores_at_cut",
                    w["residual_score"]
                    if a in ("protected", "immediate", "fixed")
                    else None,
                ),
                ("bank_weights_at_cut", w["weights"] if a == "bank" else None),
            ):
                if ref is None:
                    assert rec[key] is None
                    continue
                actual = np.asarray(rec[key])
                assert actual.shape == ref.shape
                delta = float(np.max(abs(actual - ref)))
                assert delta < 2e-8, (clock, a, key, delta)
                err[key] = max(err[key], delta)
                checked += len(ref)
    return dict(cut_values_checked=checked, max_error_by_kind=dict(err))


def score_meter(counter, label, num, experts, anchor):
    pairs = (experts - 1) // 4
    counter.update(
        score_release_blocks=1,
        score_decay_entries=experts,
        score_valid_expert_rows=num * experts,
    )
    counter[label + "_score_blocks"] += 1
    counter[label + "_score_valid_rows"] += num
    if num and pairs:
        counter.update(
            anchor_train_pair_products=num * bool(anchor),
            score_pair_products=num * pairs,
            score_offset_log_losses=4 * num,
            score_base_log_losses=num,
            score_projection_terms=2 * num * pairs,
            score_entry_additions=experts,
        )


def bank_meter(counter, num, experts, anchor, rebuild):
    pairs = (experts - 1) // 4
    counter.update(residual_bank_blocks=1, residual_bank_valid_rows=num)
    if rebuild:
        counter.update(
            candidate_views_rebuilt_for_late_warm_bank=num * experts,
            bank_issue_pair_products=num * pairs,
            anchor_train_pair_products=num * bool(anchor),
        )
    if not num:
        counter["bank_empty_skips"] += 1
        return
    counter.update(
        bank_base_log_losses=num,
        bank_valid_expert_rows=num * experts,
        bank_offset_log_losses=4 * num * bool(pairs),
        bank_loss_projection_terms=2 * num * pairs,
        bank_weight_updates=experts,
        bank_fixed_share_entries=experts,
    )


def native_work(work, blocks, runs):
    summary = {}
    P = len(PAIRS)
    N = len(blocks)
    for clock, run in runs.items():
        lag = CLOCKS[clock]
        L = len(run.warm["allowed"])
        p = (L - 1) // 4
        A = run.anchor
        summary[clock] = {}
        for mode in (
            "base",
            "anchor",
            "repair",
            "protected",
            "fixed",
            "immediate",
            "bank",
        ):
            resident = mode in ("protected", "fixed", "immediate", "bank")
            gate = run.gates.get(mode)
            reviews = {e["origin"]: e for e in gate.reviews} if gate else {}
            archives = 0
            peak_archive = 0
            peak_cut = 0
            queue = {}
            phase = {"warm": Counter(), "scored": Counter()}
            cutwork = Counter()
            fixed_bytes = (16 * P + 8 * K) if mode != "base" else 0
            peak_total = fixed_bytes
            peak_pending = peak_rows = peak_blocks = 0
            at_cut = False
            released = 0
            issued = 0
            inc = 0

            def payload():
                return sum(v[1] for v in queue.values())

            def check(label, terminal=False):
                snapshot = work["clocks"][clock][label]["arms"][mode]
                subset(
                    snapshot,
                    dict(
                        next_issue_id=issued,
                        next_release_id=released,
                        pending_rows=sum(v[0] for v in queue.values()),
                        pending_blocks=list(queue),
                        pending_review_block=next(
                            (
                                k
                                for k in queue
                                if gate and run.issues[k].tested.get(mode) is not None
                            ),
                            None,
                        ),
                        pending_payload_bytes=payload(),
                        peak_pending_payload_bytes=peak_pending,
                        peak_pending_rows=peak_rows,
                        peak_pending_blocks=peak_blocks,
                        terminal=terminal,
                        anchor_id=A if at_cut and mode != "base" else None,
                        incumbent_id=inc,
                        static_array_bytes=fixed_bytes,
                        state_array_bytes=fixed_bytes + archives + payload(),
                        peak_state_array_bytes=peak_total,
                        archive_bytes=archives,
                        peak_archive_bytes=peak_archive,
                        peak_cut_numeric_bytes=peak_cut,
                        snapshot_float_payload_bytes=8
                        * cutwork["cut_recorded_snapshot_values"],
                        original_score_entries=K * int(mode != "base"),
                        residual_score_entries=L
                        * int(at_cut and resident and mode != "bank"),
                        weight_table_entries=L * int(at_cut and mode == "bank"),
                        eligible_residual_ids=run.warm["allowed"].tolist()
                        if at_cut and mode != "base"
                        else [],
                    ),
                )
                for key, expected in (*phase.items(), ("cut_work", cutwork)):
                    actual = snapshot[key]
                    assert not set(expected) - set(actual), (
                        clock,
                        mode,
                        label,
                        key,
                        set(expected) - set(actual),
                    )
                    for stat, number in actual.items():
                        assert number == expected[stat], (
                            clock,
                            mode,
                            label,
                            key,
                            stat,
                            number,
                            expected[stat],
                        )

            def release(t, terminal):
                nonlocal archives, peak_archive, peak_total, released, inc
                b = blocks[t]
                n = len(b.dates)
                v = int(b.counts.sum())
                w = phase["warm" if t < WARM else "scored"]
                w.update(
                    release_blocks=1,
                    released_rows=n,
                    valid_rows=v,
                    missing_rows=n - v,
                    terminal_releases=int(terminal),
                    pending_rows_released=n,
                )
                if t in reviews:
                    ev = reviews[t]
                    ok = ev["qualifies"]
                    install = ev["installed"]
                    w.update(
                        reviews=1,
                        qualified_reviews=int(ok),
                        installations=int(install),
                        zero_valid_reviews=int(v == 0),
                        terminal_qualified_uninstalled=int(terminal and ok),
                        review_loss_rows=2 * v,
                    )
                    if install:
                        inc = ev["new"]
                        w[
                            "fills"
                            if not ev["old"]
                            else "deletions"
                            if not ev["new"]
                            else "swaps"
                        ] += 1
                if mode != "base" and (not at_cut or mode == "repair"):
                    score_meter(w, "raw", v, K, 0)
                if not at_cut and resident:
                    archives += 46 * n
                    peak_archive = max(peak_archive, archives)
                    w.update(
                        warm_archive_blocks_added=1,
                        warm_archive_rows_added=n,
                        warm_archive_label_bytes_written=n,
                        warm_archive_payload_bytes_added=46 * n,
                    )
                if at_cut and mode in ("immediate", "protected", "bank"):
                    if mode == "bank":
                        bank_meter(w, v, L, A, t < WARM)
                    else:
                        score_meter(w, "residual", v, L, A)
                if (
                    at_cut
                    and t < WARM
                    and mode in ("immediate", "protected", "bank", "repair")
                ):
                    w.update(late_warm_assimilations=1, late_warm_assimilation_rows=v)
                del queue[t]
                released += 1
                peak_total = max(peak_total, fixed_bytes + archives + payload())

            for t, b in enumerate(blocks):
                if t >= lag:
                    release(t - lag, False)
                if t == WARM:
                    check("cut_after_due_release_before_first_scored_head_issue")
                    at_cut = True
                    if mode != "base":
                        if resident:
                            fixed_bytes += 16 * p + 8 * L * (1 + int(mode == "bank"))
                        peak_cut = fixed_bytes + archives + payload()
                        peak_total = max(peak_total, peak_cut)
                        cutwork.update(
                            original_ranking_entries=K,
                            alias_mask_tests=P,
                            excluded_original_ids=K - L,
                            cut_recorded_snapshot_values=K + L * int(resident),
                        )
                        if mode in ("anchor", "repair"):
                            inc = A
                        if mode == "fixed":
                            cutwork.update(rank_calls=1, rank_entries=L)
                            inc = run.second
                        if resident:
                            for u in run.warm["released"]:
                                buf = blocks[u]
                                r = len(buf.dates)
                                v = int(buf.counts.sum())
                                cutwork.update(
                                    archive_reread_blocks=1,
                                    archive_reread_rows=r,
                                    archive_reread_valid=v,
                                    archive_reread_payload_bytes=46 * r,
                                    archive_released_bytes=46 * r,
                                )
                                if mode == "bank":
                                    bank_meter(cutwork, v, L, A, True)
                                else:
                                    score_meter(cutwork, "residual", v, L, A)
                            archives = 0
                w = phase["warm" if t < WARM else "scored"]
                n = len(b.dates)
                i = run.issues[t]
                incoming = 0
                w.update(
                    issue_blocks=1,
                    issued_rows=n,
                    base_probability_reads=n,
                    validated_input_signs=37 * n,
                    pending_rows_enqueued=n,
                )
                if t < WARM or mode == "base":
                    w["served_empty_rows"] += n
                    if mode != "base":
                        incoming = 45 * n
                else:
                    idx = i.identities.get(mode)
                    if mode == "immediate":
                        inc = idx
                    test = i.tested.get(mode)
                    prefix = A if resident else 0
                    w["anchor_issue_pair_products"] += n * bool(prefix)
                    if mode == "immediate" or (
                        gate and (i.waiting[mode] is None or i.waiting[mode] == t)
                    ):
                        w["rank_calls"] += 1
                        w["rank_entries"] += K if mode == "repair" else L
                    if mode == "bank":
                        incoming = (8 + 32 + p) * n
                        w.update(
                            bank_issue_pair_products=n * p,
                            bank_issue_distinct_offset_probabilities=4 * n,
                            bank_mixture_weight_terms=8 * n * p,
                            bank_issued_expert_rows=n * L,
                            bank_expert_anchor_term_rows=n * L * bool(A),
                            issued_residual_term_rows=4 * p * n,
                            mixture_issued_rows=n,
                            served_nonempty_term_rows=n * (L - 1 + int(bool(A)) * L),
                        )
                    else:
                        assert idx == inc
                        if mode in ("protected", "immediate", "repair"):
                            incoming = 45 * n
                        if test is not None:
                            w.update(
                                nominations=1,
                                shadow_rows=n,
                                shadow_pair_products=n * bool(test),
                            )
                            incoming += 16 * n
                        terms = int(bool(prefix)) + int(bool(idx))
                        w["served_nonempty_term_rows"] += n * terms
                        w["served_empty_rows"] += n * (terms == 0)
                        w["served_pair_products"] += n * bool(idx)
                        if resident:
                            w["issued_residual_term_rows"] += n * bool(idx)
                    w["issued_anchor_term_rows"] += n * bool(
                        prefix or mode == "anchor" and idx
                    )
                w["pending_payload_bytes_written"] += incoming
                queue[t] = (n, incoming)
                issued += 1
                peak_pending = max(peak_pending, payload())
                peak_rows = max(peak_rows, sum(v[0] for v in queue.values()))
                peak_blocks = max(peak_blocks, len(queue))
                peak_total = max(peak_total, fixed_bytes + archives + payload())
                if t == WARM - 1:
                    check("last_warm_issue")
                if t == WARM:
                    check("first_scored_issue_after_commission")
            check("last_scored_issue")
            for u in range(N - lag, N):
                release(u, True)
            check("after_terminal", True)
            summary[clock][mode] = dict(
                work_checkpoints=5,
                valid_commission_rereads=cutwork["archive_reread_valid"],
                warm_rescore_expert_rows=cutwork["score_valid_expert_rows"]
                + cutwork["bank_valid_expert_rows"],
                peak_numeric_bytes=peak_total,
                peak_warm_archive_bytes=peak_archive,
                peak_pending_bytes=peak_pending,
                late_warm_rows=phase["warm"]["late_warm_assimilation_rows"],
                deployment_nonempty_term_rows=phase["scored"][
                    "served_nonempty_term_rows"
                ],
            )
    return summary


def audit_storage_and_profile(directory, execution):
    stored = json.loads((directory / "audit_storage.json").read_bytes())
    total = unpacked = 0
    assert set(stored["files"]) == set(execution["sha256"]) - {"audit_storage.json"}
    for name, figures in stored["files"].items():
        file = directory / name
        size = file.stat().st_size
        if name.endswith(".gz"):
            with gzip.open(file, "rb") as stream:
                decoded = sum(
                    len(chunk) for chunk in iter(lambda: stream.read(1048576), b"")
                )
            assert figures == {"gzip_bytes": size, "uncompressed_bytes": decoded}
        else:
            assert figures == {"plain_bytes": size}
            decoded = size
        total += size
        unpacked += decoded
    profile = json.loads((directory / "allocations.json").read_bytes())
    subset(
        profile,
        dict(
            panel_sha256=sha(directory / "panels.csv.gz"),
            work_sha256=sha(directory / "work.json"),
            script_sha256=sha(HERE / "profile_native.py"),
        ),
    )
    for clock, lag in CLOCKS.items():
        by_op = {
            "constructor": 1,
            "warm_issue": WARM,
            "warm_release": WARM,
            "cut_issue": 1,
            "scored_issue": SCORE - 1,
            "scored_release": SCORE - lag,
            "terminal_release": lag,
        }
        for a, ops in profile["clock_mode_operations"][clock].items():
            assert set(ops) == set(by_op)
            for op, t in ops.items():
                assert (
                    t["calls"] == by_op[op]
                    and 0
                    <= t["peak_above_both_endpoints"]
                    <= t["peak_above_entry"]
                    <= t["peak_total_traced"]
                )
    return dict(
        archive_bytes=total,
        uncompressed_bytes=unpacked,
        allocation_replays=14,
        allocation_receipt_sha256=sha(directory / "allocations.json"),
    )


def validate(directory):
    assert fixtures() and published_cut_fixture()
    execution, locks = check_receipts(directory)
    blocks, source = raw_panels()
    source_provenance(source, blocks)
    runs = {}
    months = {}
    histories = {}
    for clock, gap in CLOCKS.items():
        monthly, histories[clock] = months_from_calendar(blocks, gap)
        months[clock] = monthly
        runs[clock] = replay(monthly, gap, WARM)
    paths, panel_receipt = ledger_panels(directory, blocks, runs, months)
    domain_check(directory)
    bank = bank_ledger(directory, runs)
    fingerprints = reconcile_issues(directory, blocks, runs, histories, execution)
    results = json.loads((directory / "results.json").read_bytes())
    for filename, expected in results["input_sha256"].items():
        assert expected == sha(directory / filename)
    endpoints = check_outcomes(results, runs, paths, blocks)
    per_event = installations(runs, months, blocks)
    attribution_checks(results, per_event, runs, blocks, paths, months)
    for c, d in per_event.items():
        close(
            d["telescoped_protected_minus_repair"],
            endpoints["protected_minus_repair_nats"][c],
            3e-8,
        )
    work = json.loads((directory / "work.json").read_bytes())
    calendar = calendar_resources(directory, work, blocks, paths)
    correction = native_work(work, blocks, runs)
    commission = commission_receipts(directory, blocks, runs)
    return dict(
        status="passed",
        original_registered_comparison_nats=None,
        scored_analysis="supplemental, mixed-resolution wall hours withheld",
        verifier_sha256=sha(Path(__file__)),
        previous_independent_kernel_sha256=sha(prior_source),
        method="Physical-UTC calendar, raw four-field parser, explicit A+B logits and integer 72-cell outcome histograms; ranked dictionaries, delayed commissioning, search, bank, decisions and signed changes reconstructed separately.",
        provenance=locks,
        source=source,
        fixtures_passed=True,
        issued=panel_receipt,
        bank=bank,
        cut_and_policy={c: cut_receipt(runs[c], blocks) for c in CLOCKS},
        issue_fingerprints=fingerprints,
        endpoints=endpoints,
        attribution=per_event,
        commission=commission,
        correction_work=correction,
        calendar_work=calendar,
        storage_and_allocations=audit_storage_and_profile(directory, execution),
        native_timing=native_timing(directory, blocks),
        numerical_treatment="Operational thresholds are counted on the actually issued float, after independent probability parity. Timings are reconstructed from recorded timed passes.",
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--directory", type=Path, default=HERE, help="sealed evaluation output folder"
    )
    p.add_argument("--output", type=Path, help="save JSON here; defaults to stdout")
    p.add_argument(
        "--fixtures-only",
        action="store_true",
        help="exercise two synthetic suites; no Spokane counts read",
    )
    opts = p.parse_args()
    if not __debug__:
        raise RuntimeError("audit requires Python assertions")
    receipt = (
        dict(
            own_synthetic=fixtures(),
            independent_commission_fixture=published_cut_fixture(),
        )
        if opts.fixtures_only
        else validate(opts.directory)
    )
    text = json.dumps(receipt, indent=2, allow_nan=False) + "\n"
    if opts.output:
        opts.output.write_text(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
