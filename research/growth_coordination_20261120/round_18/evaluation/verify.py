"""Verify Thomas Street loss reservations and the issued public forecasts.
Run verify.py --fixtures-only without observations, or verify.py --output verification.json for the registered replay.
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
PREVIOUS = ROUND.parent / "round_17/evaluation/verify.py"


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


assert (
    digest(PREVIOUS)
    == "8651543bc9b00fa3d7cb068c1f523f3a02429b5e1b965d13740be90fa9e940c6"
)
spec = importlib.util.spec_from_file_location("r18_prior_independent", PREVIOUS)
r17 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r17
spec.loader.exec_module(r17)
r16, r15, r13, r12 = r17.r16, r17.r15, r17.r13, r17.r12
read, close, subset = r16.read, r13.close, r13.subset
CLOCKS = r17.CLOCKS
WARM = 48
SCORE = 8
M = 1488
FIELD_NAMES = r17.FIELDS
DIRECTIONS = r17.DIRECTIONS
TRIPLES, PAIRS = r17.TRIPLES, r17.PAIRS
EMPTY = r17.EMPTY
fsum = math.fsum


def mix(r, p, w):
    if w == 0:
        return r.copy()
    if w == 1:
        return p.copy()
    return r + w * (p - r)


def loggain(reference, served, y):
    observed = y >= 0
    v = y[observed]
    a = reference[observed]
    b = served[observed]
    return fsum(np.where(v, np.log(b) - np.log(a), np.log1p(-b) - np.log1p(-a)))


@dataclass
class Contract:
    block: int
    reference: np.ndarray
    proposal: np.ndarray
    blend: np.ndarray
    worst: np.ndarray
    weight: float
    charge: float
    free_before: float

    def result(self, y):
        gain = loggain(self.reference, self.blend, y)
        missing = fsum(self.worst[y < 0])
        return gain, missing, gain - missing


class Account:
    """Use dense original rows, including repeated and unmeasured cases, and scalar compensated sums."""

    def __init__(self, budget, reinvest=True):
        self.initial = budget
        self.reinvest = reinvest
        self.open = {}
        self.credits = []
        self.releases = []
        self.states = []
        self.actual = []
        self.missing = []

    @property
    def capital(self):
        return fsum([self.initial, *self.credits])

    @property
    def held(self):
        return fsum(x.charge for x in self.open.values())

    def checkpoint(self, op, t):
        free = self.capital - self.held
        physical = fsum([self.initial, *self.actual]) - fsum(self.missing) - self.held
        assert -2e-10 <= free <= physical + 2e-10, (op, t, free, physical)
        v = dict(
            block=t,
            op=op,
            capital=self.capital,
            outstanding=self.held,
            free=free,
            any_completion_margin=physical,
        )
        self.states.append(v)
        return v

    def issue(self, t, r, p):
        assert t not in self.open and np.all((0 < r) & (r < 1) & (0 < p) & (p < 1))
        free = self.capital - self.held
        assert free >= -2e-10
        cap = max(0.0, free * 0.5)
        # Direct relative-probability formulas on the worse of the two outcomes.
        d = np.where(p >= r, (p - r) / (1 - r), (r - p) / r)
        assert np.all((0 <= d) & (d <= 1))
        ratio = np.where(p >= r, (1 - p) / (1 - r), p / r)

        def price(weight):
            u = weight * d
            small = u < 0.75
            out = np.empty(len(d))
            out[small] = -np.log1p(-u[small])
            out[~small] = -np.log((1 - weight) + weight * ratio[~small])
            return out

        if fsum(price(1.0)) <= cap:
            w = 1.0
        else:
            lo, hi = 0.0, 1.0
            for _ in range(1100):
                mid = (lo + hi) * 0.5
                if mid in (lo, hi):
                    break
                if fsum(price(mid)) <= cap:
                    lo = mid
                else:
                    hi = mid
            w = lo
            assert fsum(price(hi)) >= cap
        worst = price(w)
        charge = fsum(worst)
        assert charge <= cap + 1e-12
        z = Contract(t, r.copy(), p.copy(), mix(r, p, w), worst, w, charge, free)
        self.open[t] = z
        self.checkpoint("issue", t)
        return z

    def settle(self, t, y):
        z = self.open.pop(t)
        gain, missing, pess = z.result(y)
        credit = pess if self.reinvest else min(0.0, pess)
        self.credits.append(credit)
        self.actual.append(gain)
        self.missing.append(missing)
        state = self.checkpoint("release", t)
        row = dict(
            block=t,
            charge=z.charge,
            valid_gain=gain,
            missing_charge=missing,
            pessimistic_gain=pess,
            credit=credit,
            **{k: v for k, v in state.items() if k not in ("op", "block")},
        )
        self.releases.append(row)
        return row


class Lanes:
    def __init__(self, delay, scale):
        self.logodds = np.zeros(delay)
        self.delay = delay
        self.scale = scale
        self.pending = {}

    def issue(self, t, r, p):
        lane = t % self.delay
        q = float(np.exp(-np.logaddexp(0.0, -self.logodds[lane])))
        self.pending[t] = (r.copy(), p.copy())
        return q, mix(r, p, q)

    def settle(self, t, y):
        r, p = self.pending.pop(t)
        self.logodds[t % self.delay] += loggain(r, p, y) / self.scale


def fixtures():
    r = np.array([0.1, 0.6, 0.85])
    p = np.array([0.8, 0.12, 0.45])
    for budget in (0.005, 0.15, 20.0):
        ac = Account(budget)
        z = ac.issue(0, r, p)
        yy = [np.asarray(y) for y in itertools.product((0, 1), repeat=len(r))]
        loss = np.array([-loggain(r, z.blend, y) for y in yy])
        close(loss.max(), z.charge, 1e-12)
        if z.weight < 1:
            close(z.charge, budget / 2, 1e-12)
        for pat in itertools.product((-1, 0, 1), repeat=len(r)):
            known = np.asarray(pat)
            compatible = [y for y in yy if np.all((known == -1) | (known == y))]
            close(
                min(loggain(r, z.blend, y) for y in compatible),
                z.result(known)[2],
                1e-12,
            )
    # Enumerate assignments for two overlapping panels after a partial first release.
    ref = np.array([0.4, 0.7])
    proposal = np.array([0.83, 0.2])
    b = 0.13
    for first in itertools.product((-1, 0, 1), repeat=2):
        ac = Account(b)
        z0 = ac.issue(0, ref, proposal)
        z1 = ac.issue(1, 1 - ref, proposal)
        ac.settle(0, np.array(first))
        z2 = ac.issue(2, ref[::-1], proposal)
        known = np.array(first)
        harms = []
        for raw in itertools.product((0, 1), repeat=6):
            y = np.asarray(raw).reshape(3, 2)
            if not np.all((known < 0) | (known == y[0])):
                continue
            harms.append(
                -fsum(
                    loggain(z.reference, z.blend, a)
                    for z, a in zip((z0, z1, z2), y, strict=True)
                )
            )
        close(max(harms), b - ac.states[-1]["any_completion_margin"], 2e-12)
        assert max(harms) <= b + 1e-12
    equal = Account(0).issue(0, ref, ref)
    assert equal.weight == 1 and equal.charge == 0
    for reinvest in (True, False):
        ac = Account(0.5, reinvest)
        z = ac.issue(0, r, p)
        profitable = (p > r).astype(int)
        gain = ac.settle(0, profitable)["valid_gain"]
        assert gain > 0 and ac.capital == (0.5 + gain if reinvest else 0.5)
        initial = ac.capital
        for t in range(1, 32):
            z = ac.issue(t, r, p)
            a = ac.settle(t, np.full(len(r), -1))
            assert a["valid_gain"] == 0 and z.charge > 0
        assert ac.capital < initial * 1e-8 and ac.capital >= 0
    lanes = Lanes(2, 5)
    w0, _ = lanes.issue(0, r, p)
    w1, _ = lanes.issue(1, r, p)
    assert w0 == w1 == 0.5
    y = (p > r).astype(int)
    lanes.settle(0, y)
    w2, _ = lanes.issue(2, r, p)
    assert w2 > 0.5
    lanes.settle(1, np.full(3, -1))
    w3, _ = lanes.issue(3, r, p)
    assert w3 == 0.5
    tiny = Account(1e-300).issue(0, np.array([0.5]), np.array([0.75]))
    assert tiny.weight > 0 and abs(tiny.weight / 1e-300 - 1) < 1e-14
    return True


def replay_heads(months, delay):
    arrived = months[: WARM - delay + 1]
    signs = months[0].signs
    pair_codes = r16.signed_rows(signs, PAIRS)
    scores = r16.warm_table(arrived, pair_codes, np.zeros(len(signs), np.int8))
    anchor_id = r16.warm_select(scores)
    anchor = 0.5 * pair_codes[:, anchor_id]
    commission = r17.Objective(arrived, TRIPLES, anchor, True).rank("fit", EMPTY)
    fixed = commission["winner"] if commission["strict"] else EMPTY
    empty = r17.Pathway("fit8", anchor, TRIPLES, WARM)
    proposal = r17.Pathway("fit8", anchor, TRIPLES, WARM)
    proposal.current = fixed
    shifts = np.column_stack(
        (
            np.zeros(len(signs)),
            np.repeat(r17.phi(signs, TRIPLES), 8, axis=1)
            * np.tile(r17.FINE, len(TRIPLES)),
        )
    )
    forecasts = []
    banks = {}
    for t, m in enumerate(months):
        if t - delay >= WARM:
            for h in (empty, proposal):
                h.release(t, months[t - delay], False)
        cols = dict(base=m.base, quarter=m.quarter, cell144=m.pooled)
        if t < WARM:
            cols.update(
                {
                    k: m.base
                    for k in ("reference", "proposal", "empty8", "anchor", "bank")
                }
            )
        else:
            window = months[t - delay - 3 : t - delay + 1]
            obj = r17.Objective(window, TRIPLES, anchor)
            cache = {}
            cols.update(
                reference=r17.issued(m, anchor, fixed),
                anchor=r17.issued(m, anchor, EMPTY),
                proposal=proposal.issue(t, m, obj, cache),
                empty8=empty.issue(t, m, obj, cache),
            )
            weights, _ = obj.bank()
            banks[t] = weights
            expert = m.base[:, None] / (
                m.base[:, None]
                + (1 - m.base[:, None]) * np.exp(-(anchor[:, None] + shifts))
            )
            cols["bank"] = expert @ weights
        forecasts.append(cols)
    for m in months[-delay:]:
        for h in (empty, proposal):
            h.release(m.t + delay, m, True)
    return SimpleNamespace(
        months=months,
        anchor=anchor,
        a=anchor_id,
        raw=scores,
        commission=commission,
        fixed_search=commission,
        paths={"proposal": proposal, "empty8": empty},
        arrived=[m.t for m in arrived],
        pending=list(range(len(arrived), WARM)),
        fixed=fixed,
        proposal=proposal,
        empty8=empty,
        bank=banks,
        forecasts=forecasts,
    )


def source():
    folder = HERE / "source"
    receipt = read(folder / "source_receipt.json")
    cov = read(folder / "coverage.json")
    first_folder = r17.HERE / "source"
    mapping = read(first_folder / "field_mapping.json")
    assert (
        digest(folder / "source_lock.json") == receipt["source_lock_sha256"]
        and digest(HERE / "protocol_lock.json")
        == receipt["evaluation_protocol_lock_sha256"]
    )
    assert digest(first_folder / "catalog.json") == mapping["catalog_sha256"] and set(
        mapping["fields"]
    ) == set(FIELD_NAMES)
    groups_all = {}
    mixed_all = set()
    available_by_phase = {}
    raw_editions = {}
    for phase, local, earliest, latest in (
        ("warm", first_folder, datetime(2022, 1, 1), datetime(2026, 1, 1)),
        ("deployment", folder, datetime(2026, 1, 1), datetime(2026, 9, 1)),
    ):
        receipt = read(local / "source_receipt.json")
        available = receipt["status"] != "unavailable"
        available_by_phase[phase] = available
        groups = defaultdict(set)
        mixed = set()
        copies = Counter()
        tokens = set()
        rows = 0
        if available:
            path = local / receipt["preserved_file"]
            raw = gzip.decompress(path.read_bytes())
            assert (
                digest(path) == receipt["gzip_sha256"]
                and hashlib.sha256(raw).hexdigest() == receipt["raw_response_sha256"]
                and len(raw) == receipt["raw_response_bytes"]
            )
            uri = urlparse(receipt["query_url"])
            assert (
                uri.hostname in ("data.seattle.gov", "cos-data.seattle.gov")
                and uri.path == "/resource/t8i6-tipf.csv"
            )
            assert parse_qs(uri.query) == {
                "$select": [",".join(FIELD_NAMES)],
                "$where": [
                    f"time >= '{earliest.isoformat()}' AND time < '{latest.isoformat()}'"
                ],
                "$order": ["time"],
                "$limit": ["100000"],
            }
            rr = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
            assert tuple(next(rr)) == FIELD_NAMES
            for row in rr:
                rows += 1
                assert len(row) == 6
                dt = datetime.fromisoformat(row[0])
                assert dt.tzinfo is None and earliest <= dt < latest
                tokens.add(row[0])
                wall = dt.replace(minute=0, second=0, microsecond=0)
                if dt != wall or any(c != "0" for c in row[0].partition(".")[2]):
                    mixed.add(wall)
                else:
                    groups[wall].add(tuple(row[1:]))
                    copies[wall] += 1
            assert rows == receipt["source_records"] and rows < 100000
            base = [(n, len(groups[t])) for t, n in copies.items() if t not in mixed]
            subset(
                cov["transport"][phase],
                dict(
                    raw_records=rows,
                    distinct_timestamp_tokens=len(tokens),
                    distinct_wall_hours=len(set(groups) | mixed),
                    unsupported_wall_hours=len(mixed),
                    native_repeated_wall_hours=sum(n > 1 for n, _ in base),
                    exact_duplicate_native_rows=sum(n - k for n, k in base),
                    conflicting_native_wall_hours=sum(k > 1 for _, k in base),
                ),
            )
        groups_all.update(groups)
        mixed_all.update(mixed)
        raw_editions[phase] = dict(
            raw_sha256=receipt.get("raw_response_sha256"), records=rows
        )
    assert (
        raw_editions["warm"]["raw_sha256"]
        == "b6fa9961e3675053d34b85767cedb2367934ba6350ed6438dd4c5cd49faef739"
    )
    groups = groups_all
    mixed = mixed_all
    start = datetime(2022, 1, 1, tzinfo=r12.SEATTLE).astimezone(timezone.utc)
    end = datetime(2026, 9, 1, tzinfo=r12.SEATTLE).astimezone(timezone.utc)
    physical = defaultdict(list)
    for i in range((end - start) // r12.HOUR):
        dt = (start + i * r12.HOUR).astimezone(r12.SEATTLE)
        physical[dt.replace(tzinfo=None)].append(dt)
    data = defaultdict(list)
    stats = defaultdict(lambda: defaultdict(Counter))
    runs = defaultdict(list)
    bits = ((r15.sign_cells() + 1) // 2).tolist()
    digests = {
        k: {m: hashlib.sha256() for m in ("warm", "deployment", "all")}
        for k in ("sample", "reasons")
    }
    for wall, valid in sorted(physical.items()):
        if len(valid) > 1:
            continue
        dt = valid[0]
        mid = r12.month_id(dt.year, dt.month)
        name = r12.name(mid)
        phase = "warm" if dt.year < 2026 else "deployment"
        g = groups.get(wall, set())
        h = stats[name]["hours"]
        h["intended_hours"] += 1
        why = (
            "source_unavailable"
            if not available_by_phase[phase]
            else "unsupported_resolution"
            if wall in mixed
            else "absent"
            if not g
            else "conflict"
            if len(g) != 1
            else None
        )
        vals = None if why else tuple(map(r12.integer, next(iter(g))))
        if vals is not None:
            if all(x is not None for x in vals):
                mix = vals[0] != sum(vals[1:])
                why = "combined_mismatch" if mix else None
                h["complete_five_numeric"] += 1
                h["complete_five_mismatch" if mix else "complete_five_agree"] += 1
            else:
                h["incomplete_five_numeric"] += 1
                for n, v in zip(("combined", *FIELD_NAMES[2:]), vals, strict=True):
                    h["unavailable_" + n] += int(v is None)
        usable = []
        for j, d in enumerate(DIRECTIONS):
            value = vals[j + 1] if why is None else None
            reason = why or (
                "accepted" if value is not None else "invalid_pedestrian_direction"
            )
            usable.append(value is not None)
            y = None if value is None else int(value >= 25)
            cell = (3 * dt.hour + max(0, dt.weekday() - 4)) * 2 + j
            data[mid].append((dt, d, cell, -1 if y is None else y, reason))
            tab = stats[name][d]
            tab.update(
                intended=1,
                settled=int(y is not None),
                missing=int(y is None),
                positive=int(y == 1),
                explicit_zero=int(value == 0),
            )
            if y is None:
                tab[reason] += 1
            for mode, record in (
                ("sample", [dt.isoformat(), d, bits[cell], y]),
                ("reasons", [dt.isoformat(), d, y, reason]),
            ):
                b = (json.dumps(record, separators=(",", ":")) + "\n").encode()
                digests[mode][phase].update(b)
                digests[mode]["all"].update(b)
            status = "missing" if y is None else "observed_zero" if value == 0 else None
            if status:
                group = runs[phase, d, status]
                if group and dt.timestamp() - group[-1][1].timestamp() == 3600:
                    group[-1][1] = dt
                    group[-1][2] += 1
                else:
                    group.append([dt, dt, 1])
        h[
            {
                (True, True): "both_valid",
                (True, False): "north_only",
                (False, True): "south_only",
                (False, False): "both_missing",
            }[tuple(usable)]
        ] += 1
    blocks = []
    all_periods = defaultdict(lambda: defaultdict(Counter))
    for mid, rows_ in sorted(data.items()):
        ts, ds, cell, y, reasons = zip(*rows_, strict=True)
        cell = np.asarray(cell)
        y = np.asarray(y)
        counts = np.column_stack(
            [np.bincount(cell[y == v], minlength=144) for v in (0, 1)]
        )
        blocks.append(r15.Block(mid, ts, ds, cell, y, reasons, counts))
        name = r12.name(mid)
        h = stats[name]["hours"]
        gap = int(name[-2:] == "03")
        fold = int(name[-2:] == "11")
        h.update(
            wall_hours=h["intended_hours"] + gap + fold, nonexistent=gap, ambiguous=fold
        )
        for period in (name, name[:4], "warm" if name[:4] < "2026" else "deployment"):
            for group, cnt in stats[name].items():
                all_periods[period][group].update(cnt)
    for group in ("months", "phases", "years"):
        for period, values in cov[group].items():
            for k, vals in values.items():
                assert all(
                    all_periods[period][k][c] == v for c, v in vals.items()
                ) and set(all_periods[period][k]) <= set(vals)
    checks = {k: {m: h.hexdigest() for m, h in v.items()} for k, v in digests.items()}
    for k in checks:
        assert checks[k]["all"] == cov[k + "_sha256"] and all(
            checks[k][m] == v for m, v in cov["phase_" + k + "_sha256"].items()
        )
    with gzip.open(folder / "direction_runs.csv.gz", "rt", newline="") as f:
        got = {
            tuple(
                r[k] for k in ("phase", "direction", "status", "start", "end", "hours")
            )
            for r in csv.DictReader(f)
        }
    ref = {
        (*k, t.isoformat(), u.isoformat(), str(n))
        for k, series in runs.items()
        for t, u, n in series
    }
    assert ref == got
    assert (
        len(blocks) == 56
        and sum(len(m.dates) for m in blocks[:WARM]) == 70112
        and sum(len(m.dates) for m in blocks[WARM:]) == 11662
    )
    return blocks, dict(
        editions=raw_editions,
        source_hashes=checks,
        checked_runs=len(ref),
        phase=cov["phases"],
    )


LABELS = (
    "protect05",
    "reference",
    "proposal",
    "half",
    "empty8",
    "base",
    "anchor",
    "bank",
    "quarter",
    "cell144",
    "protect01",
    "protect20",
    "no_reinvest",
    "bayes",
)
WRAPPERS = {
    "protect05": (0.05, True),
    "protect01": (0.01, True),
    "protect20": (0.20, True),
    "no_reinvest": (0.05, False),
}
budget_bounds = r16.budget_bounds


def check_spectrum(ob, values):
    subset(
        ob,
        dict(
            n=len(values),
            negative=int((values < 0).sum()),
            positive=int((values > 0).sum()),
            zero=int((values == 0).sum()),
        ),
    )
    for prefix, mask in (("negative", values < 0), ("positive", values > 0)):
        close(ob[prefix + "_sum"], fsum(values[mask]), 2e-8)
    for q in (0, 1, 5, 25, 50, 75, 95, 99, 100):
        value = ob[f"q{q:02d}"]
        if len(values):
            close(value, float(np.quantile(values, q / 100, method="linear")), 1e-10)
        else:
            assert value is None


def source_masks(directory, blocks):
    with gzip.open(directory / "bounds_inputs.csv.gz", "rt", newline="") as f:
        rr = csv.DictReader(f)
        n = 0
        for b in blocks[WARM:]:
            for i, y in enumerate(b.outcome):
                subset(
                    next(rr),
                    dict(
                        timestamp=b.dates[i].isoformat(),
                        direction=b.direction[i],
                        y=str(y) if y >= 0 else "",
                        reason=b.reasons[i],
                    ),
                )
                n += 1
        assert next(rr, None) is None
    return n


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
        check_spectrum(given["issued_probability_spectrum"], p[a])
        check_spectrum(
            given["settled_loss_spectrum"],
            np.where(y[valid], -np.log(p[a][valid]), -np.log1p(-p[a][valid])),
        )
    comps = out["comparisons"]
    assert len({frozenset(k.split("_minus_")) for k in comps}) == len(comps) == 91
    for name, obs in comps.items():
        a, b = name.split("_minus_")
        z = rates["comparisons"][name]
        first, second = slots[a], slots[b]
        x, y2 = p[a], p[b]
        check_spectrum(obs["issued_probability_delta_spectrum"], x - y2)
        left_loss = np.where(y[valid], -np.log(x[valid]), -np.log1p(-x[valid]))
        right_loss = np.where(y[valid], -np.log(y2[valid]), -np.log1p(-y2[valid]))
        check_spectrum(obs["settled_loss_delta_spectrum"], left_loss - right_loss)
        material = abs(x - y2) > 1e-12
        subset(
            obs,
            dict(
                material_probability_disagreements=int(material.sum()),
                nonmaterial_probability_cases=int((~material).sum()),
            ),
        )
        close(
            obs["material_valid_loss_delta"],
            fsum((left_loss - right_loss)[material[valid]]),
            2e-8,
        )
        close(
            obs["nonmaterial_valid_loss_delta"],
            fsum((left_loss - right_loss)[~material[valid]]),
            2e-8,
        )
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
    primary = comps["protect05_minus_reference"]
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
                order = r16.schedule(
                    p, b.dates, [x.removesuffix("bound") for x in b.direction], k
                )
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
        for yr in ("2026",):
            mask = np.char.startswith(month_ix, yr)
            group(got["years"][yr], mask)
            for j, d in enumerate(("northbound", "southbound")):
                group(got["years_by_direction"][yr][d], mask & (drs == j))
        for j, d in enumerate(("northbound", "southbound")):
            group(got["directions"][d], drs == j)
        mont = []
        for m in np.unique(month_ix):
            mask = month_ix == m
            mont.append(group(got["months"][m], mask))
            for j, d in enumerate(("northbound", "southbound")):
                group(got["months_by_direction"][m][d], mask & (drs == j))
        for k in ("lower_nats", "upper_nats", "sum_available_delta_nats"):
            close(ref["primary"][k], math.fsum(m["primary"][k] for m in mont), 2e-8)
        verified[c] = dict(
            overall=ref,
            periods=count,
            zero_settled_months=[
                m for m in got["months"] if not got["months"][m]["settled"]
            ],
            pairs=91,
        )
    return report, all_schedules, verified


def decisions(directory, doc, paths, blocks, orders):
    count = 0
    witness = 0
    with gzip.open(directory / "schedule.csv.gz", "rt", newline="") as f:
        reader = csv.DictReader(f)
        for (c, m, a), records in itertools.groupby(
            reader, lambda r: (r["clock"], r["month"], r["arm"])
        ):
            t = WARM + (int(m[:4]) - 2026) * 12 + int(m[-2:]) - 1
            b = blocks[t]
            for rank, (r, j) in enumerate(
                zip(records, orders[c][t][a], strict=True), 1
            ):
                stamp = b.dates[j].isoformat()
                dr = b.direction[j]
                y = b.outcome[j]
                count += 1
                tie = hashlib.sha256(
                    f"BGT-R15-allocation-v1|{stamp}|{dr.removesuffix('bound')}".encode()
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
                    x, z = paths[c][t]["protect05"][j], paths[c][t]["reference"][j]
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
                        ("p_protect05", x),
                        ("p_reference", z),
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
        eight_month_slots_per_policy=total_slots,
        missing_witness_rows=witness,
        attaining_labels=2 * witness,
        allocation_timing_passes=3,
        allocation_traced_passes=1,
    )


def replay_wrappers(blocks, run, delay, original=None):
    accounts = {a: Account(M * frac, keep) for a, (frac, keep) in WRAPPERS.items()}
    lane = Lanes(delay, M)
    lane_score = np.zeros((delay, 3))
    lane_max = 0.0
    contracts = {}
    lambdas = {}
    panels = []
    bayes_release = {}
    gains = {}

    def release(t):
        nonlocal lane_max
        y = blocks[t].outcome
        for a, ac in accounts.items():
            ac.settle(t, y)
        lane_idx = t % delay
        before = lane.logodds[lane_idx]
        lane.settle(t, y)
        ref = panels[t]["reference"]
        p = panels[t]["proposal"]
        m = panels[t]["bayes"]
        for j, z in enumerate((ref, p, m)):
            lane_score[lane_idx, j] -= loggain(np.full(len(y), 0.5), z, y)
        # Per-lane regret versus its hindsight best expert. Missing rows have likelihood one.
        regret = lane_score[lane_idx, 2] - min(lane_score[lane_idx, :2])
        lane_max = max(lane_max, regret)
        assert regret <= M * math.log(2) + 1e-8
        bayes_release[t] = dict(
            lane=lane_idx,
            logodds_before=before,
            logodds_after=lane.logodds[lane_idx],
            lane_regret=regret,
        )

    for t, b in enumerate(blocks):
        if t - delay >= WARM:
            release(t - delay)
        step = {k: vals[b.cells] for k, vals in run.forecasts[t].items()}
        if original is not None:
            step["reference"] = original[t]["reference"]
            step["proposal"] = original[t]["proposal"]
        if t < WARM:
            step.update({a: step["base"] for a in (*WRAPPERS, "half", "bayes")})
        else:
            ref = step["reference"]
            p = step["proposal"]
            contracts[t] = {}
            lambdas[t] = {}
            for a, ac in accounts.items():
                contract = ac.issue(t, ref, p)
                contracts[t][a] = contract
                step[a] = contract.blend
                lambdas[t][a] = contract.weight
                y0 = np.log1p(-ref) - np.log1p(-contract.blend)
                y1 = np.log(ref) - np.log(contract.blend)
                worst = np.maximum(y0, y1)
                np.testing.assert_allclose(
                    worst, contract.worst, rtol=1e-12, atol=3e-15
                )
                assert fsum(worst) <= contract.free_before / 2 + 2e-9
            step["half"] = mix(ref, p, 0.5)
            weight, step["bayes"] = lane.issue(t, ref, p)
            lambdas[t]["bayes"] = weight
            lambdas[t]["half"] = 0.5
        panels.append(step)
    for t in range(len(blocks) - delay, len(blocks)):
        release(t)
    for a, ac in accounts.items():
        assert not ac.open and len(ac.releases) == SCORE
        valid = fsum(ac.actual)
        missing = fsum(ac.missing)
        sharp_loss = -valid + missing
        assert sharp_loss <= ac.initial + 2e-8

        def first(predicate):
            return next(
                (t for t in range(WARM, len(blocks)) if predicate(contracts[t][a])),
                None,
            )

        gains[a] = dict(
            initial=ac.initial,
            final_capital=ac.capital,
            observed_gain=valid,
            missing_charge=missing,
            sharp_full_loss=sharp_loss,
            min_free=min(v["free"] for v in ac.states),
            min_prefix_completion_margin=min(
                v["any_completion_margin"] for v in ac.states
            ),
            max_outstanding=max(v["outstanding"] for v in ac.states),
            first_positive_weight=first(lambda z: z.weight > 1e-12),
            first_departure_from_one=first(lambda z: z.weight < 1 - 1e-12),
            first_material_proposal=first(
                lambda z: np.any(np.abs(z.reference - z.proposal) > 1e-12)
            ),
            first_material_sent=first(
                lambda z: np.any(np.abs(z.reference - z.blend) > 1e-12)
            ),
            weights=[lambdas[t][a] for t in range(WARM, len(blocks))],
        )
    return SimpleNamespace(
        panels=panels,
        accounts=accounts,
        contracts=contracts,
        lambdas=lambdas,
        bayes_release=bayes_release,
        bayes_final_lane_logodds=lane.logodds.tolist(),
        max_observed_lane_regret=lane_max,
        summary=gains,
    )


def compare_panels(directory, blocks, runs, wrap):
    paths = {c: [] for c in CLOCKS}
    stats = Counter()
    errors = Counter()
    hashes = {}
    weights = defaultdict(list)
    with gzip.open(directory / "bank_weights.csv.gz", "rt", newline="") as f:
        for row in csv.DictReader(f):
            weights[row["clock"], int(row["block"])].append(float(row["weight"]))
    with gzip.open(directory / "panels.csv.gz", "rt", newline="") as f:
        reader = csv.DictReader(f)
        for (c, t), group in itertools.groupby(
            reader, lambda row: (row["clock"], int(row["block"]))
        ):
            b = blocks[t]
            rows = list(group)
            assert len(rows) == len(b.dates) and len(paths[c]) == t
            p = {}
            shadow = {}
            run = runs[c]
            w = wrap[c]
            frame = hashlib.sha256()
            for i, row in enumerate(rows):
                subset(
                    row,
                    dict(
                        timestamp=b.dates[i].isoformat(),
                        issue_time=b.dates[0].isoformat(),
                        direction=b.direction[i],
                        cell=str(b.cells[i]),
                        month=r12.name(b.mid),
                        phase="warm" if t < WARM else "scored",
                        y="" if b.outcome[i] < 0 else str(b.outcome[i]),
                    ),
                )
            for field in rows[0]:
                if field.startswith("p_"):
                    a = field[2:]
                    expect = w.panels[t][a]
                    kind = "served"
                    assert a in LABELS
                elif field.startswith("shadow_"):
                    inc = field.startswith("shadow_inc_")
                    a = field[11:] if inc else field[7:]
                    kind = "shadow_incumbent" if inc else "shadow_nominee"
                    step = getattr(run, a).steps[t - WARM] if t >= WARM else None
                    expect = (
                        None
                        if step is None or step["shadow"] is None
                        else p[a]
                        if inc
                        else step["shadow_p"][b.cells]
                    )
                else:
                    continue
                if expect is None:
                    assert all(row[field] == "" for row in rows)
                    continue
                x = np.array([float(row[field]) for row in rows])
                diff = float(np.max(abs(x - expect)))
                assert diff < 3e-11, (c, t, field, diff)
                if kind == "served":
                    p[a] = x
                elif kind == "shadow_incumbent":
                    assert np.array_equal(x, p[a])
                else:
                    shadow[a] = x
                stats[kind] += len(rows)
                errors[field] = max(errors[field], diff)
            assert set(p) == set(LABELS)
            for z in p.values():
                frame.update(z.astype(">f8").tobytes())
            if t >= WARM:
                frame.update(np.asarray(weights[c, t], dtype=">f8").tobytes())
            for a, z in shadow.items():
                for arr in (z, p[a]):
                    frame.update(arr.astype(">f8").tobytes())
            paths[c].append(p)
            hashes[c, t] = frame.hexdigest()
    assert all(len(v) == len(blocks) for v in paths.values())
    return paths, dict(values=stats, max_abs_probability_error=errors), hashes


INDEX = r17.INDEX
FINE = r17.FINE
GATES = ("proposal", "empty8")
act = r17.act
pair_state = r17.pair_state
THRESHOLD = math.log(10)


def commission(directory, runs, blocks):
    records = read(directory / "commission.json")
    result = {}
    for c, run in runs.items():
        maxerr = 0.0
        n = 0
        for a, rec in records[c].items():
            if a == "base":
                assert rec is None
                continue
            p = r16.warm_select(run.raw, False)
            terms = (
                run.paths[a].terms
                if a in run.paths
                else TRIPLES
                if a in ("bank", "reference")
                else ()
            )
            subset(
                rec,
                dict(
                    anchor_id=run.a,
                    ranked_parent_id=p,
                    arrived_warm_block_ids=run.arrived,
                    pending_warm_block_ids=run.pending,
                    arrived_warm_valid_rows=sum(
                        int(blocks[t].counts.sum()) for t in run.arrived
                    ),
                ),
            )
            expected = [INDEX[g] for g in terms]
            assert rec["eligible_physical_ids"] in (expected, [0, *expected]), (
                a,
                rec["eligible_physical_ids"],
                expected,
            )
            err = max(abs(run.raw - np.array(rec["original_scores_at_cut"])))
            assert err < 2e-8
            maxerr = max(maxerr, err)
            n += len(run.raw)
            if a in ("reference", "proposal"):
                pair_state(rec, "selected_residual", run.fixed)
            else:
                assert rec["selected_residual_id"] is None
        result[c] = dict(
            anchor_id=run.a,
            ranked_pair=p,
            fixed_id=INDEX[run.fixed[0]],
            fixed_coefficient=run.fixed[1],
            original_warm_scores=n,
            max_warm_score_error=maxerr,
            warm_arrivals=len(run.arrived),
            warm_pending=run.pending,
        )
    return result


def tables(directory, runs):
    total = 0
    seen = set()
    largest = coeff = 0.0
    locations = Counter()
    with gzip.open(directory / "candidate_losses.csv.gz", "rt", newline="") as f:
        for (c, t, a), group in itertools.groupby(
            csv.DictReader(f), lambda r: (r["clock"], int(r["block"]), r["policy"])
        ):
            run = runs[c]
            assert (c, t, a) not in seen
            seen.add((c, t, a))
            ref = (
                run.fixed_search
                if a == "reference"
                else run.paths[a].steps[t - WARM]["rank"]
            )
            assert ref is not None
            by_tuple = defaultdict(list)
            for (g, beta), loss in ref["table"].items():
                by_tuple[INDEX[g]].append((beta, loss))
            actual = defaultdict(list)
            for row in group:
                current = int(row["tuple_id"])
                actual[current].append(
                    (float(row["coefficient"]), float(row["loss_nats"]))
                )
            assert actual.keys() == by_tuple.keys(), (c, t, a)
            for j in sorted(actual):
                for (v, x), (beta, target) in zip(
                    sorted(actual[j]), sorted(by_tuple[j]), strict=True
                ):
                    diff = abs(v - beta)
                    err = abs(x - target)
                    assert diff < 3e-12 and err < 2e-8, (c, t, a, j, diff, err)
                    largest = max(largest, err)
                    coeff = max(coeff, diff)
                    total += 1
            if ref["optima"] is not None:
                for beta, dl, dr in zip(
                    ref["optima"],
                    ref["endpoints"]["left"],
                    ref["endpoints"]["right"],
                    strict=True,
                ):
                    locations[
                        "no_valid"
                        if not ref["valid"]
                        else "left"
                        if dl >= 0
                        else "right"
                        if dr <= 0
                        else "interior"
                    ] += 1
                    assert not ref["valid"] or (
                        (dl >= 0 and beta == -1)
                        or (dr <= 0 and beta == 1)
                        or (dl < 0 < dr and -1 <= beta <= 1)
                    )
    want = {
        (c, s["t"], a)
        for c, r in runs.items()
        for a, h in r.paths.items()
        for s in h.steps
        if s["rank"] is not None
    }
    assert {k for k in seen if k[2] != "reference"} == want
    bank_rows = 0
    bank_err = 0.0
    with gzip.open(directory / "bank_weights.csv.gz", "rt", newline="") as f:
        rr = csv.DictReader(f)
        for c, run in runs.items():
            for t, weights in run.bank.items():
                catalog = [EMPTY, *[(g, beta) for g in TRIPLES for beta in FINE]]
                for i, ((term, beta), weight) in enumerate(
                    zip(catalog, weights, strict=True)
                ):
                    row = next(rr)
                    subset(
                        row,
                        dict(
                            clock=c,
                            block=str(t),
                            month=r12.name(run.months[t].mid),
                            expert_index=str(i),
                            tuple_id=str(INDEX[term]),
                        ),
                    )
                    assert float(row["coefficient"]) == beta
                    diff = abs(float(row["weight"]) - weight)
                    assert diff < 2e-10, (c, t, i, diff)
                    bank_rows += 1
                    bank_err = max(bank_err, diff)
        assert next(rr, None) is None
    return dict(
        searches=len(want),
        candidate_entries=total,
        max_candidate_loss_error=largest,
        max_coefficient_error=coeff,
        fitted_by_boundary=locations,
        checked_bank_weights=bank_rows,
        max_weight_error=bank_err,
    )


def issues(directory, blocks, runs, cal, hashes):
    counts = Counter()
    reviews = Counter()
    used = Counter()
    discard = Counter()
    trace = []
    fps = {c: hashlib.sha256() for c in CLOCKS}
    cuts = read(directory / "commission.json")

    def compact(obj):
        return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()

    with gzip.open(directory / "issues.jsonl.gz", "rt") as f:
        for line in f:
            row = json.loads(line)
            c = row["clock"]
            t = row["block"]
            gap = CLOCKS[c]
            r = runs[c]
            ord_ = row["kind"] == "issue"
            trace.append((c, row["kind"], t))
            due = (t - gap if t >= gap else None) if ord_ else t
            assert row["due"] == due and row["month"] == r12.name(blocks[t].mid)
            if ord_ and t == WARM:
                fps[c].update(compact(cuts[c]))
            fps[c].update(compact(row))
            if ord_:
                assert hashes[c, t] == row["panel_sha256"]
                subset(
                    row,
                    dict(
                        phase="warm" if t < WARM else "scored",
                        issue_time=blocks[t].dates[0].isoformat(),
                        pending_origins=list(
                            range(0 if due is None else due + 1, t + 1)
                        ),
                    ),
                )
                subset(row["history"], cal[c][t])
                for a, d in row["arms"].items():
                    h = r.paths.get(a)
                    s = h.steps[t - WARM] if h and t >= WARM else None
                    inc = (
                        s["served"]
                        if s
                        else r.fixed
                        if a == "reference" and t >= WARM
                        else None
                        if a == "bank" and t >= WARM
                        else EMPTY
                    )
                    pair_state(d, "incumbent", inc)
                    anchor = r.a if a != "base" and t >= WARM else None
                    assert d["anchor_id"] == anchor
                    new = None if not s or s["active"] != t else s["shadow"]
                    pair_state(d, "nominee", new)
                    pair_state(d, "shadow", s["shadow"] if s else None)
                    assert d["pending_review_block"] == (s["active"] if s else None)
                    if s and s["shadow"] is not None:
                        subset(
                            d,
                            dict(
                                review_origin=s["active"],
                                shadow_index=s["shadow_index"],
                            ),
                        )
                    else:
                        assert d["review_origin"] is None and d["shadow_index"] is None
                    rank = s["rank"] if s else None
                    logged = d["ranking"]
                    if rank is None:
                        assert logged is None
                    else:
                        before = s["before"]
                        winner = rank["winner"]
                        pair_state(logged, "incumbent", before)
                        pair_state(logged, "winner", winner)
                        subset(
                            logged,
                            dict(
                                block_id=t,
                                history_block_ids=rank["history"],
                                history_valid_rows=rank["valid"],
                                neighborhood_size=len(rank["table"]),
                                strict=rank["strict"],
                            ),
                        )
                        for k, state in (("incumbent", before), ("winner", winner)):
                            close(logged[k + "_loss"], rank["table"][state], 2e-8)
                            close(
                                logged[k + "_rounded_loss"],
                                round(rank["table"][state], 10),
                                2e-8,
                            )
                    if a == "immediate" and s and s["served"] != s["before"]:
                        note = d["immediate_edit"]
                        pair_state(note, "old", s["before"])
                        pair_state(note, "new", s["served"])
                        subset(
                            note,
                            dict(
                                action=act(s["before"], s["served"]),
                                effective_issue_id=t,
                            ),
                        )
                    else:
                        assert d["immediate_edit"] is None
            for a, v in row["release"].items():
                if due is None:
                    assert v is None
                    continue
                b = blocks[due]
                subset(
                    v,
                    dict(
                        block_id=due,
                        row_count=len(b.dates),
                        valid_count=int(b.counts.sum()),
                        terminal=not ord_,
                    ),
                )
                step = (
                    next((e for e in r.paths[a].settlements if e["panel"] == due), None)
                    if a in r.paths
                    else None
                )
                if step is None:
                    assert v["review"] is None and v["progress"] is None
                    continue
                h = r.paths[a]
                rev = next(q for q in h.reviews if q.origin == step["origin"])
                progress = v["progress"]
                note = v["review"]
                ap = step["applied"]
                subset(
                    progress,
                    dict(
                        origin=rev.origin,
                        block_id=due,
                        used=ap,
                        discarded=not ap,
                        shadow_index=list(rev.shadow).index(due) + 1,
                    ),
                )
                pair_state(progress, "incumbent", rev.old)
                pair_state(progress, "nominee", rev.new)
                if ap:
                    used[c, a] += 1
                    for k, v_ in (
                        ("incumbent_loss", step["old_nats"]),
                        ("challenger_loss", step["new_nats"]),
                        ("gain", step["gain"]),
                        ("cumulative_gain", step["cumulative"]),
                    ):
                        close(progress[k], v_, 2e-8)
                    subset(
                        progress,
                        dict(
                            panels_used=step["evidence"],
                            cumulative_valid=sum(
                                int(blocks[x].counts.sum())
                                for x in rev.applied[: step["evidence"]]
                            ),
                        ),
                    )
                else:
                    discard[c, a] += 1
                    assert all(
                        progress[k] is None
                        for k in (
                            "incumbent_loss",
                            "challenger_loss",
                            "gain",
                            "cumulative_gain",
                        )
                    )
                if step["end"] is None:
                    assert note is None
                    continue
                reason = {
                    "positive": "upper",
                    "negative": "lower",
                    "timeout": "horizon",
                    "terminal_censored": "terminal_censored",
                }[rev.decision]
                counts[c, a, reason] += 1
                reviews[reason] += 1
                confirm = rev.decision == "positive"
                install = confirm and ord_
                subset(
                    note,
                    dict(
                        origin=rev.origin,
                        block_id=due,
                        cumulative_valid=rev.labels,
                        panels_used=len(rev.applied),
                        shadow_issues=len(rev.shadow),
                        issued_issue_ids=list(rev.shadow),
                        threshold=THRESHOLD,
                        discarded_issue_ids=sorted(set(rev.shadow) - set(rev.applied)),
                        reason=reason,
                        qualified=confirm,
                        installed=install,
                        effective_issue_id=rev.effect,
                        terminal=rev.terminal,
                        action=act(rev.old, rev.new) if install else None,
                    ),
                )
                close(note["cumulative_gain"], rev.total, 2e-8)
    N = len(blocks)
    assert trace == [
        (c, typ, t)
        for c, gap in CLOCKS.items()
        for typ, t in [
            *[("issue", t) for t in range(N)],
            *[("terminal", t) for t in range(N - gap, N)],
        ]
    ]
    fps = {c: h.hexdigest() for c, h in fps.items()}
    assert fps == read(directory / "execution_receipt.json")["forecast_fingerprints"]
    return dict(
        forecast_fingerprints=fps,
        reviews_by_reason=reviews,
        applied_shadows=sum(used.values()),
        discarded_shadows=sum(discard.values()),
        by_clock={
            c: {
                a: dict(
                    used=used[c, a],
                    discarded=discard[c, a],
                    reasons={reason: counts[c, a, reason] for reason in reviews},
                    installations=len(r.paths[a].changed),
                )
                for a in GATES
            }
            for c, r in runs.items()
        },
    )


def audit_fits(directory, runs):
    peak = loss_err = 0.0
    seen = set()
    num = 0
    cost_num = 0
    for artifact in ("candidate_fits.csv.gz", "warm_fit_losses.csv.gz"):
        with gzip.open(directory / artifact, "rt", newline="") as f:
            for (c, t, a), group in itertools.groupby(
                csv.DictReader(f), lambda x: (x["clock"], int(x["block"]), x["policy"])
            ):
                run = runs[c]
                fix = a == "reference"
                r = run.fixed_search if fix else run.paths[a].steps[t - WARM]["rank"]
                terms = TRIPLES if fix else run.paths[a].terms
                assert r and r["optima"] is not None and (artifact, c, t, a) not in seen
                seen.add((artifact, c, t, a))
                if artifact == "candidate_fits.csv.gz":
                    for i, (g, row) in enumerate(zip(terms, group, strict=True)):
                        beta = float(row["coefficient"])
                        delta = abs(beta - r["optima"][i])
                        assert int(row["tuple_id"]) == INDEX[g] and delta < 3e-12
                        s = (g, r["optima"][i]) if r["optima"][i] != 0 else EMPTY
                        err = abs(float(row["loss_nats"]) - r["table"][s])
                        assert err < 2e-8
                        peak = max(peak, delta)
                        loss_err = max(loss_err, err)
                        num += 1
                else:
                    assert fix
                    for (state, expected_loss), row in zip(
                        sorted(r["table"].items()), group, strict=True
                    ):
                        assert int(row["tuple_id"]) == INDEX[state[0]]
                        close(float(row["coefficient"]), state[1], 3e-12)
                        close(float(row["loss_nats"]), expected_loss, 2e-8)
                        cost_num += 1
    want = {
        ("candidate_fits.csv.gz", c, s["t"], a)
        for c, r in runs.items()
        for a, h in r.paths.items()
        for s in h.steps
        if s["rank"] and s["rank"]["optima"] is not None
    }
    for c in CLOCKS:
        for artifact in ("candidate_fits.csv.gz", "warm_fit_losses.csv.gz"):
            want.add((artifact, c, WARM, "reference"))
    assert want == seen
    return dict(
        physical_optima=num,
        warm_candidate_losses=cost_num,
        max_abs_error_coefficient=peak,
        max_loss_error=loss_err,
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
            base_costs_source_sha256=digest(r17.HERE / "base_costs.py"),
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


def row_prices(directory, blocks, wrap, original):
    n = 0
    dmax = 0.0
    lossmax = 0.0
    groups = Counter()
    with gzip.open(directory / "row_liabilities.csv.gz", "rt", newline="") as f:
        rows = csv.DictReader(f)
        for c in CLOCKS:
            for t, b in enumerate(blocks[WARM:], WARM):
                p0 = original[c][t]
                r = p0["reference"]
                p = p0["proposal"]
                up = p >= r
                d = np.where(up, (p - r) / (1 - r), (r - p) / r)
                labels = np.where(r == p, "both", np.where(up, "0", "1"))
                lr = np.log(r) - np.log1p(-r)
                lp = np.log(p) - np.log1p(-p)
                for i in range(len(r)):
                    row = next(rows)
                    subset(
                        row,
                        dict(
                            block=str(t),
                            month=r12.name(b.mid),
                            clock=c,
                            timestamp=b.dates[i].isoformat(),
                            direction=b.direction[i],
                            adverse_label=labels[i],
                        ),
                    )
                    assert (
                        float(row["reference"]) == r[i]
                        and float(row["proposal"]) == p[i]
                    )
                    close(float(row["reference_logit"]), lr[i], 1e-14)
                    close(float(row["proposal_logit"]), lp[i], 1e-14)
                    close(float(row["d"]), d[i], 1e-15)
                    groups[labels[i]] += 1
                    for a in WRAPPERS:
                        contract = wrap[c].contracts[t][a]
                        m = p0[a][i]
                        value = float(row["w_" + a])
                        dd = abs(value - contract.worst[i])
                        dmax = max(dmax, dd)
                        assert dd < 3e-11
                        actual = max(
                            math.log1p(-r[i]) - math.log1p(-m),
                            math.log(r[i]) - math.log(m),
                        )
                        assert actual <= value + 3e-15
                        lossmax = max(lossmax, abs(value - actual))
                    n += 1
        assert next(rows, None) is None
    return dict(
        scored_case_prices=n,
        individual_reserves=4 * n,
        adverse_binary_labels=groups,
        max_independent_price_error=dmax,
        max_emitted_adverse_loss_error=lossmax,
    )


def wrapper_events(directory, blocks, wrappers, original):
    paid = Counter()
    maximum = Counter()
    exposure = {}

    def values(rec, want, key):
        for k, x in want.items():
            if x is None:
                assert rec[k] is None, (key, k, rec[k])
            else:
                error = abs(rec[k] - x)
                maximum[k] = max(maximum[k], error)
                assert error < 2e-8, (key, k, rec[k], x, error)

    with gzip.open(directory / "issues.jsonl.gz", "rt") as f:
        event_rows = [json.loads(line) for line in f]
    for c, gap in CLOCKS.items():
        w = wrappers[c]
        exposure[c] = w.summary
        expected = {a: iter(ac.states) for a, ac in w.accounts.items()}
        before = {
            a: dict(capital=ac.initial, outstanding=0.0, free=ac.initial)
            for a, ac in w.accounts.items()
        }
        min_free = {a: ac.initial for a, ac in w.accounts.items()}
        cum = {a: [0.0, 0.0] for a in WRAPPERS}
        lane_odds = np.zeros(gap)
        for rec in (x for x in event_rows if x["clock"] == c):
            t = rec["block"]
            due = rec["due"]
            ordinary = rec["kind"] == "issue"
            for op, o, tt in [
                ("release", rec["mix_release"], due),
                ("issue", rec["wrappers"], t),
            ]:
                if tt is None or (not ordinary and op == "issue"):
                    assert not o
                    continue
                assert o, (c, tt, op)
                assert set(o) == set(WRAPPERS) | {"half", "bayes"}
                b = blocks[tt]
                N = len(b.dates)
                r = original[c][tt]["reference"]
                p = original[c][tt]["proposal"]
                v = int((b.outcome >= 0).sum())
                full_gain = loggain(r, p, b.outcome)
                for a, note in o.items():
                    paid[op] += 1
                    subset(note, dict(block_id=tt, row_count=N))
                    if op == "release":
                        subset(
                            note,
                            dict(
                                valid_count=v,
                                missing_count=N - v,
                                terminal=not ordinary,
                            ),
                        )
                    if a == "half":
                        close(note["exposure"], 0.5, 1e-14)
                        if op == "release":
                            close(
                                note["realized_gain"],
                                loggain(r, original[c][tt][a], b.outcome),
                                3e-9,
                            )
                        continue
                    if a == "bayes":
                        lane = tt % gap
                        assert note["lane"] == lane
                        correct = 0.5 if tt < WARM else w.lambdas[tt]["bayes"]
                        values(
                            note,
                            dict(exposure=correct, log_odds_before=lane_odds[lane]),
                            (c, a, tt, op),
                        )
                        if op == "release":
                            close(
                                note["realized_gain"],
                                loggain(r, original[c][tt][a], b.outcome),
                                3e-9,
                            )
                            lane_odds[lane] += full_gain / M
                        values(
                            note, dict(log_odds_after=lane_odds[lane]), (c, a, tt, op)
                        )
                        continue
                    ac = w.accounts[a]
                    budget = ac.initial
                    if tt < WARM:
                        values(
                            note,
                            dict(
                                exposure=1.0,
                                reservation=0.0,
                                worst_full_charge=0.0,
                                capital_before=budget,
                                capital_after=budget,
                                cumulative_realized_gain=0.0,
                                cumulative_pessimistic_gain=0.0,
                            ),
                            (c, a, tt, op),
                        )
                        continue
                    con = w.contracts[tt][a]
                    state = next(expected[a])
                    prev = before[a]
                    assert state["op"] == op and state["block"] == tt
                    price_one = -fsum(
                        np.log(
                            np.minimum(np.where(p >= r, (1 - p) / (1 - r), p / r), 1.0)
                        )
                    )
                    common = dict(
                        budget=budget,
                        exposure=con.weight,
                        reservation=con.charge,
                        worst_full_charge=price_one,
                        capacity=con.free_before / 2,
                        capital_before=prev["capital"],
                        capital_after=state["capital"],
                        outstanding_before=prev["outstanding"],
                        outstanding_after=state["outstanding"],
                        free_before=prev["free"],
                        free_after=state["free"],
                    )
                    min_free[a] = min(min_free[a], state["free"])
                    common["min_free_capital"] = min_free[a]
                    before[a] = state
                    if op == "release":
                        gain, miss, pess = con.result(b.outcome)
                        cum[a][0] += gain
                        cum[a][1] += pess
                        common.update(
                            realized_gain=gain,
                            pessimistic_gain=pess,
                            missing_charge=miss,
                            capital_delta=pess if ac.reinvest else min(0, pess),
                        )
                    common.update(
                        cumulative_realized_gain=cum[a][0],
                        cumulative_pessimistic_gain=cum[a][1],
                    )
                    values(note, common, (c, a, tt, op))
                    assert (
                        note["free_after"] >= -1e-11
                        and state["any_completion_margin"] >= -1e-9
                    )
                    if op == "issue":
                        cap = note["capacity"]
                        weight = note["exposure"]
                        d = np.where(p >= r, (p - r) / (1 - r), (r - p) / r)
                        # Check the original binary64 objective on dense rows, independently of compressed search.
                        ratio = np.where(p >= r, (1 - p) / (1 - r), p / r)

                        def binary_charge(alpha):
                            u = alpha * d
                            tail = u > 0.5
                            return fsum(
                                itertools.chain(
                                    -np.log1p(-u[~tail]),
                                    -np.log((1 - alpha) + alpha * ratio[tail]),
                                )
                            )

                        charge = binary_charge(weight)
                        assert charge == note["reservation"] and charge <= cap
                        if weight < 1:
                            assert (
                                np.any(d > 0)
                                and binary_charge(np.nextafter(weight, 1.0)) > cap
                            )
                            paid["distinct_interior_successor_infeasible"] += 1
        assert all(next(it, None) is None for it in expected.values())
    return dict(
        checked_native_events=paid,
        max_differences=maximum,
        exposure=exposure,
        bayes={
            c: dict(
                lane_final_odds_log=w.bayes_final_lane_logodds,
                max_valid_lane_regret_nats=w.max_observed_lane_regret,
                single_lane_bound=M * math.log(2),
            )
            for c, w in wrappers.items()
        },
    )


def native_costs(directory, blocks, runs, traces=None):
    snapshots = (
        "last_warm_issue",
        "cut_after_due_release_before_first_scored_head_issue",
        "first_scored_issue_after_commission",
        "last_scored_issue",
        "after_terminal",
    )
    rec = read(directory / "work.json")
    summary = {}
    rows = [len(b.dates) for b in blocks]
    valid = [int(b.counts.sum()) for b in blocks]
    N = len(rows)
    for c, run in runs.items():
        gap = CLOCKS[c]
        summary[c] = {}
        for a in (*GATES, "base", "anchor", "reference", "bank"):
            h = run.paths.get(a)
            fixed = a in ("reference", "proposal")
            bank = a == "bank"
            base = a == "base"
            cut = False
            queue = {}
            window = []
            archive = []
            vectors = []
            current = EMPTY
            foo = {"warm": Counter(), "scored": Counter(), "cut_work": Counter()}
            nterms = h.terms if h else TRIPLES if fixed or bank else ()
            count = len(nterms)
            static = 16 * len(PAIRS) + 8 * 381 * int(not base)
            sizebank = 1 + 8 * count
            trail = []
            pk = static
            pp = pr = ph = pa = pc = pb = workspace = 0

            def memory():
                return (
                    sum(queue.values()),
                    36 * sum(rows[k] for k in window),
                    36 * sum(rows[k] for k in archive),
                    8 * sizebank * len(vectors),
                )

            def peak():
                nonlocal pk, pp, pr, ph, pa, pb
                p, hb, ab, bb = memory()
                pk = max(pk, static + p + hb + ab + bb)
                pp = max(pp, p)
                ph = max(ph, hb)
                pa = max(pa, ab)
                pb = max(pb, bb)
                pr = max(pr, sum(rows[i] for i in queue))

            def coarse(k, scope, n, m, degree, anch):
                nonlocal workspace
                k[scope + "_candidate_rows"] += n * (4 * m + 1)
                if not n:
                    return
                for field, total in (
                    ("base_losses", n),
                    ("anchor_products", n * bool(anch)),
                    ("pair_products", n * m),
                    ("sign_multiplications", n * m * (degree - 1)),
                    ("offset_losses", 4 * n),
                    ("contraction_terms", 2 * n * m),
                ):
                    k[scope + "_" + field] += total
                workspace = max(
                    workspace,
                    n * (60 + bool(anch))
                    + n * m
                    + 48 * n
                    + 16
                    + 16 * m
                    + 8 * (1 + 4 * m),
                )

            def fine(k, n):
                nonlocal workspace
                m = count
                k["fine_grid_valid_entries"] += n * (1 + 8 * m)
                if not n:
                    return
                k.update(
                    fine_base_losses=n,
                    fine_anchor_products=n * bool(run.a),
                    fine_case_products=n * m,
                    fine_sign_multiplications=2 * n * m,
                    fine_offset_losses=8 * n,
                    fine_projection_terms=4 * m * n,
                )
                workspace = max(workspace, 148 * n + n * m + 40 + 96 * m)

            def fitted(k, r, discount):
                nonlocal workspace
                n = r["valid"]
                m = count
                k.update(fit_calls=1, fit_valid_rows=n, fit_physical_tuples=m)
                if not n:
                    return
                k.update(
                    fit_anchor_products=n * bool(run.a),
                    fit_base_losses=n,
                    fit_incumbent_loss_rows=n * bool(r["inc"][0]),
                )
                if not m:
                    return
                v = np.concatenate(
                    [
                        (
                            np.log(run.months[t].base)
                            - np.log1p(-run.months[t].base)
                            + run.anchor
                        )[blocks[t].counts.sum(axis=1) > 0]
                        for t in r["history"]
                    ]
                )
                G = len(np.unique(v))
                low = r["endpoints"]["left"] >= 0
                high = (~low) & (r["endpoints"]["right"] <= 0)
                inside = ~(low | high)
                ev = 2 * m + 41 * int(inside.sum())
                chunk = max(1, min(m, 262144 // max(n, G)))
                k.update(
                    fit_grouped_logits=G,
                    fit_sign_multiplications=n * m * (len(nterms[0]) - 1),
                    fit_y_sign_products=n * m,
                    fit_weighted_signed_reductions=n * m,
                    fit_group_tuple_cells=G * m,
                    fit_column_groups=math.ceil(m / chunk),
                    fit_lower_terms=int(low.sum()),
                    fit_upper_terms=int(high.sum()),
                    fit_interior_terms=int(inside.sum()),
                    fit_derivative_evaluations=ev,
                    fit_derivative_group_cells=G * ev,
                    fit_bisect_steps=41 * int(inside.sum()),
                    fit_objective_cells=G * m,
                )
                workspace = max(
                    workspace,
                    68 * n
                    + 40 * G
                    + n * chunk
                    + 8 * chunk
                    + 24 * G * chunk
                    + 16 * m
                    + 8 * n * int(discount),
                )

            def bank_add(k, u):
                v = valid[u]
                fine(k, v)
                k.update(
                    bank_score_blocks=1,
                    bank_score_valid_rows=v,
                    bank_vectors_appended=1,
                )
                if len(vectors) == 4:
                    vectors.pop(0)
                    k["bank_vectors_evicted"] += 1
                vectors.append(u)

            def check(label):
                ob = rec["clocks"][c][label]["arms"][a]
                pe, hi, ar, bv = memory()
                for key, meter in foo.items():
                    assert set(meter) <= set(ob[key]), (
                        a,
                        key,
                        set(meter) - set(ob[key]),
                    )
                    for field, num in ob[key].items():
                        assert meter[field] == num, (
                            c,
                            a,
                            label,
                            key,
                            field,
                            num,
                            meter[field],
                        )
                subset(
                    ob,
                    dict(
                        anchor_id=run.a if cut and not base else None,
                        incumbent_id=INDEX[current[0]],
                        eligible_physical_ids=[INDEX[t] for t in nterms] if cut else [],
                        history_block_ids=window,
                        bank_history_ids=vectors,
                        pending_blocks=list(queue),
                        pending_rows=sum(rows[i] for i in queue),
                        pending_payload_bytes=pe,
                        peak_pending_payload_bytes=pp,
                        peak_pending_rows=pr,
                        peak_cut_numeric_bytes=pc,
                        history_numeric_bytes=hi,
                        peak_history_numeric_bytes=ph,
                        archive_bytes=ar,
                        peak_archive_bytes=pa,
                        bank_vector_bytes=bv,
                        peak_bank_vector_bytes=pb,
                        bank_entries=sizebank if cut and bank else 0,
                        static_array_bytes=static,
                        state_array_bytes=static + pe + hi + ar + bv,
                        peak_state_array_bytes=pk,
                        peak_group_workspace_bytes=workspace,
                        terminal=label == snapshots[-1],
                    ),
                )
                close(ob["incumbent_coef"], current[1], 3e-12)

            def release(t, terminal):
                nonlocal current
                n = rows[t]
                v = valid[t]
                k = foo["warm" if t < WARM else "scored"]
                if not cut and not base:
                    coarse(k, "raw", v, len(PAIRS), 2, 0)
                    k.update(raw_score_blocks=1, score_decay_entries=381)
                    if fixed:
                        archive.append(t)
                        k.update(
                            warm_archive_blocks=1,
                            warm_archive_rows=n,
                            warm_archive_bytes=36 * n,
                        )
                if bank and cut:
                    bank_add(k, t)
                elif (h and (a != "proposal" or cut)) or bank:
                    if len(window) == 4:
                        u = window.pop(0)
                        k.update(
                            window_evicted_blocks=1, window_evicted_bytes=36 * rows[u]
                        )
                    window.append(t)
                    k.update(
                        window_appended_blocks=1,
                        window_appended_rows=n,
                        window_appended_bytes=36 * n,
                    )
                step = (
                    next((e for e in h.settlements if e["panel"] == t), None)
                    if h
                    else None
                )
                if step:
                    pref = "used" if step["applied"] else "discarded"
                    for col, val in (("panels", 1), ("rows", n), ("valid_rows", v)):
                        k[pref + "_shadow_" + col] += val
                    if step["applied"]:
                        k.update(review_loss_rows=2 * v, zero_valid_reviews=int(v == 0))
                    if step["end"]:
                        pos = step["end"] == "positive"
                        installed = pos and not terminal
                        k.update(
                            reviews=1,
                            qualified_reviews=int(pos),
                            installations=int(installed),
                            terminal_qualified_uninstalled=int(pos and terminal),
                        )
                        k[
                            {
                                "positive": "upper_crossings",
                                "negative": "lower_crossings",
                                "timeout": "horizon_stops",
                                "terminal_censored": "terminal_censored",
                            }[step["end"]]
                        ] += 1
                        if installed:
                            review = next(
                                x for x in h.reviews if x.origin == step["origin"]
                            )
                            k[
                                {
                                    "fill": "fills",
                                    "refit": "refits",
                                    "delete": "deletions",
                                    "swap": "swaps",
                                }[act(current, review.new)]
                            ] += 1
                            current = review.new
                k.update(
                    release_blocks=1,
                    released_rows=n,
                    valid_rows=v,
                    missing_rows=n - v,
                    terminal_releases=int(terminal),
                )
                del queue[t]
                peak()
                trail.append(("release", t, static + sum(memory()), 0))

            for t in range(N):
                if t >= gap:
                    release(t - gap, False)
                if t == WARM:
                    check(snapshots[1])
                    cut = True
                    if not base:
                        static += 8 * count * (len(nterms[0]) if count else 0)
                        k = foo["cut_work"]
                        k["original_ranking_entries"] = 381
                        if fixed:
                            r = run.fixed_search
                            assert archive == run.arrived
                            k.update(
                                archive_reread_blocks=len(archive),
                                archive_reread_rows=sum(rows[u] for u in archive),
                                archive_reread_valid=r["valid"],
                                archive_reread_bytes=36 * sum(rows[u] for u in archive),
                                archive_released_bytes=36
                                * sum(rows[u] for u in archive),
                                ranked_representations=len(r["table"]),
                                ranked_entries=len(r["table"]),
                            )
                            fitted(k, r, True)
                            peak()
                            pc = static + sum(memory())
                            if a == "proposal":
                                window.extend(archive[-4:])
                                history_rows = sum(rows[u] for u in window)
                                k.update(
                                    history_seed_blocks=len(window),
                                    history_seed_rows=history_rows,
                                    history_seed_bytes=36 * history_rows,
                                )
                            archive.clear()
                            current = run.fixed
                        elif bank:
                            static += 8 * sizebank
                            for u in window:
                                bank_add(k, u)
                            peak()
                            pc = static + sum(memory())
                            window.clear()
                        else:
                            pc = static + sum(memory())
                k = foo["warm" if t < WARM else "scored"]
                n = rows[t]
                incoming = 35 * n * int(h is not None or bank or t < WARM and not base)
                if t >= WARM:
                    k.update(
                        served_anchor_products=n * int(not base and bool(run.a)),
                        forecast_sign_multiplications=n * int(not base and bool(run.a)),
                    )
                    if h:
                        s = h.steps[t - WARM]
                        r = s["rank"]
                        assert current == s["before"]
                        if r is not None:
                            assert r["history"] == window
                            nrow = sum(rows[u] for u in window)
                            k.update(
                                history_searches=1,
                                history_reread_blocks=len(window),
                                history_reread_rows=nrow,
                                history_reread_valid_rows=r["valid"],
                                history_reread_bytes=36 * nrow,
                                ranked_representations=len(r["table"]),
                                ranked_entries=len(r["table"]),
                            )
                            if h.resolution == "fit":
                                fitted(k, r, False)
                            elif h.resolution == "fine":
                                fine(k, r["valid"])
                            else:
                                coarse(k, "history", r["valid"], count, 3, run.a)
                        current = s["served"]
                        if a == "immediate" and s["before"] != current:
                            k["immediate_edits"] += 1
                        if s["active"] == t:
                            k["nominations"] += 1
                        if s["shadow"] is not None:
                            z = s["shadow"][0]
                            k.update(
                                shadow_panels=1,
                                shadow_rows=n,
                                shadow_rows_issued=n,
                                shadow_residual_products=n * bool(z),
                                forecast_sign_multiplications=n * max(0, len(z) - 1),
                            )
                            incoming += 16 * n
                        elif s["active"] is not None:
                            k["shadow_issues_rejected_at_cap"] += 1
                    elif bank:
                        k.update(
                            bank_weight_rebuilds=1,
                            bank_history_weight_reads=sizebank * len(vectors),
                            bank_weights_normalized=sizebank,
                            bank_expert_case_rows=n * sizebank,
                            bank_offset_probability_rows=8 * n,
                            bank_weight_contractions=16 * n * count,
                            bank_issue_sign_multiplications=2 * n * count,
                        )
                    if not bank:
                        g = current[0]
                        k.update(
                            served_nonempty_term_rows=n
                            * (int(bool(run.a) and not base) + bool(g)),
                            served_residual_products=n * bool(g),
                            forecast_sign_multiplications=n * max(0, len(g) - 1),
                        )
                queue[t] = incoming
                k.update(
                    issue_blocks=1,
                    issued_rows=n,
                    base_probability_reads=n,
                    validated_input_signs=27 * n,
                    pending_payload_bytes_written=incoming,
                )
                peak()
                trail.append(
                    ("issue", t, static + sum(memory()), pc if t == WARM else 0)
                )
                if t == WARM - 1:
                    check(snapshots[0])
                if t == WARM:
                    check(snapshots[2])
            check(snapshots[3])
            for u in range(N - gap, N):
                release(u, True)
            check(snapshots[4])
            if traces is not None:
                traces[c, a] = trail
            summary[c][a] = dict(
                peak_numeric_bytes=pk,
                peak_workspace_bytes=workspace,
                peak_bank_vector_bytes=pb,
                peak_pending_bytes=pp,
                peak_archive_bytes=pa,
                peak_history_bytes=ph,
            )
    return summary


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
            "growth_pair",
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
                if a in ("reference", "proposal", "empty8", "base", "anchor", "bank"):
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
            if a not in ("calendar_joint", "growth_pair"):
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
        profiled_head_replays=24,
        stored_artifact_bytes=total,
        uncompressed_bytes=decoded,
        profile_sha256=digest(directory / "allocations.json"),
    )


def wrapper_work(directory, blocks, panels):
    """Rebuild quote, group, bisection and storage counters from original argument rows and outputs."""
    work = read(directory / "work.json")
    with gzip.open(directory / "issues.jsonl.gz", "rt") as f:
        events = [json.loads(s) for s in f]
    totals = {}
    for c, delay in CLOCKS.items():
        totals[c] = {}
        for arm in (*WRAPPERS, "half", "bayes"):
            guard = arm in WRAPPERS
            bayes = arm == "bayes"
            acc = {"warm": Counter(), "scored": Counter()}
            pending = {}
            high_rows = 0
            high_bytes = 0
            static = 8 * delay * int(bayes)

            def checkpoints(label):
                ob = work["clocks"][c][label]["arms"][arm]
                n = sum(pending.values())
                bytes_ = n * (24 if guard or bayes else 16)
                subset(
                    ob,
                    dict(
                        pending_blocks=list(pending),
                        pending_rows=n,
                        peak_pending_rows=high_rows,
                        pending_payload_bytes=bytes_,
                        peak_pending_payload_bytes=high_bytes,
                        state_array_bytes=bytes_ + static,
                        peak_state_array_bytes=high_bytes + static,
                        terminal=label == "after_terminal",
                    ),
                )
                for phase, stats in acc.items():
                    assert set(stats) <= set(ob[phase])
                    for k, n_ in ob[phase].items():
                        assert n_ == stats[k], (c, arm, label, k, n_, stats[k])

            for rec in (x for x in events if x["clock"] == c):
                due = rec["due"]
                t = rec["block"]
                ordinary = rec["kind"] == "issue"
                if due is not None:
                    n = pending.pop(due)
                    v = int(blocks[due].counts.sum())
                    z = acc["warm" if due < WARM else "scored"]
                    z.update(
                        release_blocks=1,
                        released_rows=n,
                        valid_rows=v,
                        missing_rows=n - v,
                        terminal_releases=int(not ordinary),
                        settled_benchmark_gain_rows=v,
                        pending_bytes_returned=n * (24 if guard or bayes else 16),
                    )
                    if guard:
                        z["missing_debits"] += n - v
                    if bayes:
                        z.update(bayes_updates=1, bayes_eligible_expert_rows=2 * v)
                if not ordinary:
                    continue
                if t == WARM:
                    checkpoints("cut_after_due_release_before_first_scored_head_issue")
                ref = panels[c][t]["reference"]
                p = panels[c][t]["proposal"]
                m = panels[c][t][arm]
                n = len(m)
                rec_a = rec["wrappers"][arm]
                lam = rec_a["exposure"]
                dd = np.abs(ref - p) / np.where(p >= ref, 1 - ref, ref)
                rem = np.where(p >= ref, 1 - p, p) / np.where(p >= ref, 1 - ref, ref)
                k = acc["warm" if t < WARM else "scored"]
                k.update(
                    issue_blocks=1,
                    issued_rows=n,
                    input_probability_reads=2 * n,
                    d_rows=n,
                    blend_rows=n,
                    nontrivial_blend_rows=n * int(0 < lam < 1),
                    issued_divergent_rows=int(np.sum(ref != p)),
                    emitted_nonreference_rows=int(np.sum(m != ref)),
                    pending_bytes_written=n * (24 if guard or bayes else 16),
                )
                if guard and np.any(dd):
                    grouped, counts = np.unique(
                        np.column_stack((dd, rem)), axis=0, return_counts=True
                    )
                    g = len(grouped)
                    d, r = grouped.T
                    assert rec_a["unique_prices"] == g

                    def metered(dense):
                        k.update(
                            price_calls=1,
                            compressed_price_evaluations=g,
                            dense_equivalent_price_rows=n,
                            dense_sum_checks=int(dense),
                            dense_sum_rows=n * int(dense),
                        )

                    def high_precision_lower(iterate, dense):
                        lo = 0
                        hi = 0x3FF0000000000000
                        nit = 0
                        while hi - lo > 1:
                            mid = (lo + hi) // 2
                            lam_ = float(
                                np.asarray(mid, dtype="uint64").view("float64")
                            )
                            nit += 1
                            if iterate(lam_):
                                lo = mid
                            else:
                                hi = mid
                            metered(dense)
                        return lo, nit

                    metered(True)
                    if lam < 1:
                        cap = rec_a["capacity"]
                        wbits = int(np.asarray(lam).view(np.uint64))

                        def fits_group(x):
                            u = x * d
                            high = u > 0.5
                            a = np.empty_like(d)
                            a[~high] = -np.log1p(-u[~high])
                            a[high] = -np.log((1.0 - x) + x * r[high])
                            return float(counts @ a) <= cap

                        first, iterations = high_precision_lower(fits_group, False)
                        metered(True)
                        metered(True)
                        if first != wbits:
                            last, attempts = high_precision_lower(
                                lambda x: int(np.asarray(x).view(np.uint64)) <= wbits,
                                True,
                            )
                            assert last == wbits
                            metered(True)
                            metered(True)
                            iterations += attempts
                        assert iterations == rec_a["price_iterations"], (
                            c,
                            arm,
                            t,
                            iterations,
                            rec_a["price_iterations"],
                        )
                        k["bisection_steps"] += iterations
                    else:
                        assert rec_a["price_iterations"] == 0
                elif guard:
                    assert (
                        rec_a["price_iterations"] == 0
                        and rec_a["unique_prices"] == 1
                        and lam == 1
                    )
                if guard and 0 < lam < 1:
                    candidate = (
                        0.5 * ref + 0.5 * p
                        if lam == 0.5
                        else ref + lam * (p - ref)
                        if lam < 0.5
                        else p + (1 - lam) * (ref - p)
                    )
                    steps = np.abs(candidate.view(np.int64) - m.view(np.int64))
                    assert (
                        np.all(
                            (steps == 0) | ((candidate - m) * (candidate - ref) >= 0)
                        )
                        and steps.max() < 50
                    )
                    k.update(
                        rounded_mixture_steps=int(steps.sum()),
                        actual_row_bound_checks=n * (1 + int(steps.max())),
                    )
                pending[t] = n
                high_rows = max(high_rows, sum(pending.values()))
                high_bytes = max(
                    high_bytes, sum(pending.values()) * (24 if guard or bayes else 16)
                )
                if t == WARM - 1:
                    checkpoints("last_warm_issue")
                if t == WARM:
                    checkpoints("first_scored_issue_after_commission")
                if t == len(blocks) - 1:
                    checkpoints("last_scored_issue")
            checkpoints("after_terminal")
            totals[c][arm] = dict(
                peak_pending_rows=high_rows,
                peak_numeric_bytes=high_bytes + static,
                scored_quote_evaluations=acc["scored"]["price_calls"],
                scored_dense_equivalent_rows=acc["scored"][
                    "dense_equivalent_price_rows"
                ],
                scored_group_charge_evaluations=acc["scored"][
                    "compressed_price_evaluations"
                ],
            )
    return totals


def verify_service(directory, runs, blocks):
    meta = read(directory / "mechanism.json")
    for key in ("input_sha256", "output_sha256"):
        for n, v in meta[key].items():
            assert digest(directory / n) == v
    heads = (*GATES, "reference", "anchor", "base")

    def effects(r, from_, to, old, new, anchor):
        before = []
        after = []
        settled = changed = valid_changed = n = 0
        first = None
        for t in range(from_, to):
            m = r.months[t]
            b = blocks[t]
            previous = r17.issued(m, anchor, old)
            v = r17.issued(m, anchor, new)
            delta = np.abs(previous[b.cells] - v[b.cells]) > 1e-12
            n += len(b.dates)
            settled += int(m.counts.sum())
            changed += int(delta.sum())
            valid_changed += int((delta & (b.outcome >= 0)).sum())
            if first is None and delta.any():
                i = int(np.flatnonzero(delta)[0])
                first = (b.dates[i].isoformat(), b.direction[i])
            before.append(r15.table_loss(previous, m.counts))
            after.append(r15.table_loss(v, m.counts))
        a = math.fsum(before)
        b = math.fsum(after)
        return dict(
            months=to - from_,
            intended=n,
            settled=settled,
            missing=n - settled,
            old_nats=a,
            new_nats=b,
            gain_nats=a - b,
            changed_issued=changed,
            changed_valid=valid_changed,
            first_changed_stamp=first[0] if first else "",
            first_changed_direction=first[1] if first else "",
        )

    def fields(rec, expected):
        for k, v in expected.items():
            if isinstance(v, float):
                close(float(rec[k]), v, 2e-8)
            else:
                assert rec[k] == str(v), (k, rec[k], v)

    def csv_rows(name):
        with (directory / name).open(newline="") as f:
            return list(csv.DictReader(f))

    periods = csv_rows("state_runs.csv")
    rr = csv_rows("review_service.csv")
    stages = csv_rows("stage_service.csv")
    totals = Counter()
    for c, r in runs.items():
        delay = CLOCKS[c]
        op = meta["clocks"][c]["holdout_release_opportunities"]
        subset(
            op,
            dict(
                total=SCORE,
                before_another_issue=SCORE - delay,
                terminal=delay,
                outstanding_warm_releases_at_first_issue=delay - 1,
                pending_warm_origins=r.pending,
            ),
        )
        for t, entry in zip(
            range(WARM, WARM + SCORE), op["panel_calendar"], strict=True
        ):
            end = t + delay
            subset(
                entry,
                dict(
                    block=t,
                    month=r12.name(blocks[t].mid),
                    release_phase="ordinary" if end < WARM + SCORE else "terminal",
                    first_possible_effective_block=end if end < WARM + SCORE else None,
                    future_months_after_release=max(0, WARM + SCORE - end),
                ),
            )
        for a in heads:
            h = r.paths.get(a)
            states = (
                [s["served"] for s in h.steps]
                if h
                else [r.fixed if a == "reference" else EMPTY] * SCORE
            )
            loc = [
                WARM + i for i, v in enumerate(states) if i == 0 or v != states[i - 1]
            ]
            events = {ev["at"]: ev for ev in h.changed} if h else {}
            gains = []
            loss = []
            sel = [p for p in periods if (p["clock"], p["arm"]) == (c, a)]
            for rec, t, end in zip(sel, loc, (*loc[1:], WARM + SCORE), strict=True):
                old = (
                    states[t - WARM - 1]
                    if t > WARM
                    else r.fixed
                    if a == "proposal"
                    else EMPTY
                )
                cur = states[t - WARM]
                kind = (
                    "commission"
                    if t not in events
                    else "immediate"
                    if a == "immediate"
                    else "gated"
                )
                fields(
                    rec,
                    dict(
                        residual_id=INDEX[cur[0]],
                        residual_coef=cur[1],
                        previous_id=INDEX[old[0]],
                        previous_coef=old[1],
                        start_block=t,
                        end_block=end - 1,
                        cause=kind,
                    ),
                )
                for prefix, j in (("service", end), ("suffix", WARM + SCORE)):
                    ef = effects(
                        r,
                        t,
                        j,
                        old,
                        cur,
                        np.zeros_like(r.anchor) if a == "base" else r.anchor,
                    )
                    fields(rec, {prefix + "_" + k: v for k, v in ef.items()})
                    if prefix == "service":
                        loss.append(ef["new_nats"])
                    else:
                        gains.append(ef["gain_nats"])
                totals["state_runs"] += 1
            agg = meta["clocks"][c]["arms"][a]
            close(agg["telescope_gain_nats"], math.fsum(gains), 2e-8)
            close(agg["observed_nats"], math.fsum(loss), 2e-8)
            if not h:
                continue
            for rec in (v for v in rr if (v["clock"], v["arm"]) == (c, a)):
                t = int(rec["origin_block"])
                s = h.steps[t - WARM]
                rank = s["rank"]
                old = rank["inc"]
                new = rank["winner"]
                assert rank["strict"]
                fields(
                    rec,
                    dict(
                        old_id=INDEX[old[0]],
                        old_coef=old[1],
                        new_id=INDEX[new[0]],
                        new_coef=new[1],
                        history_blocks=" ".join(map(str, rank["history"])),
                        historical_gain_nats=rank["table"][old] - rank["table"][new],
                    ),
                )
                if a != "immediate":
                    q = next(x for x in h.reviews if x.origin == t)
                    unused = set(q.shadow) - set(q.applied)
                    fields(
                        rec,
                        dict(
                            validation_gain_nats=q.total,
                            valid_used=q.labels,
                            stages_used=len(q.applied),
                            stages_discarded=len(unused),
                            discarded_uncredited_gain_nats=math.fsum(
                                next(
                                    x["gain"] for x in h.settlements if x["panel"] == v
                                )
                                for v in unused
                            ),
                        ),
                    )
                totals["review_service_rows"] += 1
            for rec, s in zip(
                (v for v in stages if (v["clock"], v["arm"]) == (c, a)),
                h.settlements,
                strict=True,
            ):
                fields(
                    rec,
                    dict(
                        origin_block=s["origin"],
                        issue_block=s["panel"],
                        intended=len(blocks[s["panel"]].dates),
                        settled=s["valid"],
                        used=s["applied"],
                        discarded=not s["applied"],
                        original_old_nats=s["old_nats"],
                        original_new_nats=s["new_nats"],
                        original_gain_nats=s["gain"],
                    ),
                )
                totals["stages"] += 1
    assert (
        totals
        == dict(
            state_runs=len(periods),
            review_service_rows=sum(
                len(h.reviews) if a != "immediate" else len(h.changed)
                for r in runs.values()
                for a, h in r.paths.items()
            ),
            stages=len(stages),
        )
        and len(rr) == totals["review_service_rows"]
    )
    return dict(totals)


def custody(directory):
    registration = HERE / "protocol_lock.json"
    base = HERE / "source/source_lock.json"
    source_impl = base.parent / "implementation_lock.json"
    proto = ROUND / "prototype/model_lock.json"
    seal = HERE / "implementation_lock.json"
    locks = (base, registration, source_impl, proto, seal)
    for lock in locks:
        for name, expected in read(lock)["sha256"].items():
            assert digest(ROOT / name) == expected, (lock, name)
    locked = read(seal)
    assert (
        digest(seal)
        == "1c565442740713238c9cf4ee99dd8a95aa134218484b1c132954527a0919666a"
    )
    assert (
        digest(registration) == locked["registration_sha256"]
        and digest(source_impl) == locked["source_lock_sha256"]
        and digest(proto) == locked["model_lock_sha256"]
    )
    assert (
        digest(ROUND / "prototype/shared_model.zip") == locked["model_package_sha256"]
    )
    archive = HERE / "execution_files.zip"
    assert digest(archive) == locked["package_sha256"]
    with ZipFile(archive) as z:
        for name, expected in locked["sha256"].items():
            if not name.endswith(".gz"):
                assert hashlib.sha256(z.read(name)).hexdigest() == expected
    rec = read(directory / "execution_receipt.json")
    subset(
        rec,
        dict(
            identical_passes=3,
            implementation_lock_sha256=digest(seal),
            protocol_lock_sha256=digest(registration),
        ),
    )
    for n, val in rec["sha256"].items():
        assert digest(directory / n) == val
    src = read(base.parent / "source_receipt.json")
    timeline = [
        read(base)["locked_utc"],
        read(registration)["locked_utc"],
        src["request_setup_utc"],
        src["response_file_mtime_utc"],
        src["preserved_utc"],
        read(source_impl)["locked_utc"],
        locked["locked_utc"],
        rec["started_utc"],
        rec["finished_utc"],
    ]
    dates = list(map(datetime.fromisoformat, timeline))
    assert (
        dates == sorted(dates)
        and datetime.fromisoformat(read(proto)["locked_utc"]) <= dates[-3]
    )
    repeat = read(directory / "reproduction.json")
    assert repeat["verified"] and repeat["original_execution_receipt_sha256"] == digest(
        directory / "execution_receipt.json"
    )
    other = repeat["second_execution_receipt"]
    assert (
        other["identical_passes"] == 3
        and other["forecast_fingerprints"] == rec["forecast_fingerprints"]
        and set(rec["deterministic"]) <= set(repeat["byte_identical_sha256"])
    )
    for key, val in repeat["byte_identical_sha256"].items():
        assert digest(directory / key) == val and (
            key not in rec["deterministic"]
            or other["sha256"][key] == rec["sha256"][key] == val
        )
    return rec, dict(
        locks={str(p.relative_to(ROUND)): digest(p) for p in locks},
        registered_inputs=len(locked["sha256"]),
        verified_input_digests=sum(len(read(p)["sha256"]) for p in locks),
        original_execution_sha256=digest(directory / "execution_receipt.json"),
        reproduction_sha256=digest(directory / "reproduction.json"),
        byte_identical_artifacts=len(repeat["byte_identical_sha256"]),
        results_sha256=digest(directory / "results.json"),
    )


def exposures(directory, blocks, runs, wrappers, paths):
    with (directory / "exposure.csv").open(newline="") as f:
        quotes = list(csv.DictReader(f))
    with (directory / "prefixes.csv").open(newline="") as f:
        prefix = list(csv.DictReader(f))
    metrics = read(directory / "exposure.json")
    subset(
        metrics,
        dict(
            material_threshold=1e-12,
            prefixes=len(prefix),
            monthly_quotes=len(quotes),
            row_liabilities_sha256=digest(directory / "row_liabilities.csv.gz"),
            panel_sha256=digest(directory / "panels.csv.gz"),
        ),
    )
    for c, w in wrappers.items():
        for a in (*WRAPPERS, "bayes", "half"):
            q = [v for v in quotes if v["clock"] == c and v["policy"] == a]
            for t, (rec, frame) in enumerate(
                zip(q, paths[c][WARM:], strict=True), WARM
            ):
                r = frame["reference"]
                p = frame["proposal"]
                m = frame[a]
                y = blocks[t].outcome
                d = abs(r - p)
                dm = abs(m - r)
                compare = dict(
                    intended=len(y),
                    settled=int((y >= 0).sum()),
                    reference_proposal_material_rows=int((d > 1e-12).sum()),
                    sent_reference_material_rows=int((dm > 1e-12).sum()),
                    proposal_max_abs_delta=float(d.max()),
                    sent_max_abs_delta=float(dm.max()),
                    exposure=w.lambdas[t][a],
                    proposal_loss_minus_reference=-loggain(r, p, y),
                    sent_loss_minus_reference=-loggain(r, m, y),
                    sent_loss_minus_proposal=-loggain(p, m, y),
                )
                for k, v in compare.items():
                    close(float(rec[k]), v, 2e-8)
                assert rec["reference_proposal_bitwise_equal"] == str(
                    np.array_equal(r, p)
                )
                assert rec["reference_proposal_identical_state"] == str(
                    runs[c].fixed == runs[c].proposal.steps[t - WARM]["served"]
                )
            vec = np.asarray([w.lambdas[t][a] for t in range(WARM, WARM + SCORE)])
            divergent = np.asarray(
                [int(x["reference_proposal_material_rows"]) > 0 for x in q]
            )
            doc = metrics["clocks"][c][a]
            subset(
                doc,
                dict(
                    issues=SCORE,
                    material_issues=int(divergent.sum()),
                    exposure_categories=dict(
                        zero=int(sum(vec == 0)),
                        near_zero=int(sum((vec > 0) & (vec <= 1e-6))),
                        interior=int(sum((vec > 1e-6) & (vec < 1 - 1e-6))),
                        near_one=int(sum((vec >= 1 - 1e-6) & (vec < 1))),
                        one=int(sum(vec == 1)),
                    ),
                ),
            )
            close(doc["mean_exposure"], float(vec.mean()), 1e-10)
            if divergent.any():
                close(
                    doc["mean_exposure_divergent"], float(vec[divergent].mean()), 1e-10
                )
            else:
                assert doc["mean_exposure_divergent"] is None
            if a not in WRAPPERS:
                continue
            summary = w.summary[a]
            for key, target in (
                ("realized_gain_nats", "observed_gain"),
                ("missing_charge", "missing_charge"),
                ("final_capital", "final_capital"),
                ("min_free", "min_free"),
                ("max_outstanding", "max_outstanding"),
            ):
                close(doc[key], summary[target], 2e-8)
            states = w.accounts[a].states
            budget = w.accounts[a].initial
            recs = [v for v in prefix if (v["clock"], v["policy"]) == (c, a)]
            for native, prefix_row in zip(states, recs, strict=True):
                assert int(prefix_row["origin_block"]) == native[
                    "block"
                ] and prefix_row["kind"].endswith(native["op"])
                for k, expected in dict(
                    free_after=native["free"],
                    capital_after=native["capital"],
                    outstanding_after=native["outstanding"],
                    worst_completed_prefix_loss_above_reference=budget
                    - native["any_completion_margin"],
                    slack_to_lifetime_allowance=native["any_completion_margin"],
                ).items():
                    close(float(prefix_row[k]), expected, 2e-8)
    return dict(compared_issued_quotes=len(quotes), sharp_lifetime_prefixes=len(prefix))


def standalone_costs(directory, blocks, traces):
    timing = read(directory / "standalone_costs.json")
    assert timing["panels_sha256"] == digest(directory / "panels.csv.gz")
    work = read(directory / "work.json")["clocks"]
    audit = {}
    singles = ("reference", "proposal", "anchor", "base", "bank", "empty8")
    for c, lag in CLOCKS.items():
        audit[c] = {}
        prev = 16 * len(PAIRS) + 8 * 381
        pair_peak = 2 * prev
        stages = {}
        for (op, t, ref, rc), (op2, t2, prop, pc) in zip(
            traces[c, "reference"], traces[c, "proposal"], strict=True
        ):
            assert (op, t) == (op2, t2)
            pair_peak = max(pair_peak, ref + prev, ref + prop)
            if op == "issue" and t == WARM:
                pair_peak = max(pair_peak, rc + prev, ref + pc)
            stages[op, t] = (ref + prop, pair_peak)
            prev = prop
        for label, step in (
            ("last_warm_issue", ("issue", WARM - 1)),
            (
                "cut_after_due_release_before_first_scored_head_issue",
                ("release", WARM - lag),
            ),
            ("first_scored_issue_after_commission", ("issue", WARM)),
            ("last_scored_issue", ("issue", WARM + SCORE - 1)),
            ("after_terminal", ("release", WARM + SCORE - 1)),
        ):
            snapshot = work[c][label]
            core = snapshot["growth_pair"]
            assert all(
                core[a] == snapshot["arms"][a] for a in ("reference", "proposal")
            )
            assert (
                core["state_array_bytes"],
                core["peak_state_array_bytes"],
            ) == stages[step]
        for a, rec in timing["clocks"][c].items():
            assert len(rec["passes_ns"]) == 3
            keys = rec["passes_ns"][0].keys()
            assert all(
                x.keys() == keys and min(x.values()) > 0 for x in rec["passes_ns"]
            )
            for k in keys:
                assert (
                    statistics.median(x[k] for x in rec["passes_ns"])
                    == rec["median_ns"][k]
                )
            for name, ops in (
                ("issue", ("cut_issue", "scored_issue")),
                ("release", ("scored_release", "terminal_release")),
            ):
                elapsed = statistics.median(
                    sum(x[k] for k in ops) for x in rec["passes_ns"]
                )
                count = sum(len(b.dates) for b in blocks[WARM:])
                close(
                    elapsed / (count * 1000),
                    rec["median_scored_" + name + "_us_per_intended"],
                    1e-10,
                )
            ob = work[c]["after_terminal"]["arms"]
            if a in singles:
                expected = ob[a]["peak_state_array_bytes"]
                final = ob[a]["state_array_bytes"]
            else:
                # The reference updates first, then the proposal, then the wrapper. The two cut archives can coexist.
                pending = 0
                bayes = a == "bayes"
                fmt = 16 if a == "half" else 24
                static = 8 * lag if bayes else 0
                prev_proposal = 16 * len(PAIRS) + 8 * 381
                expected = 2 * prev_proposal + static
                for (op, t, ref, ref_cut), (op2, t2, prop, prop_cut) in zip(
                    traces[c, "reference"], traces[c, "proposal"], strict=True
                ):
                    assert (op, t) == (op2, t2)
                    before = pending * fmt + static
                    expected = max(
                        expected, ref + prev_proposal + before, ref + prop + before
                    )
                    if op == "issue" and t == WARM:
                        expected = max(
                            expected,
                            ref_cut + prev_proposal + before,
                            ref + prop_cut + before,
                        )
                    pending += (1 if op == "issue" else -1) * len(blocks[t].dates)
                    expected = max(expected, ref + prop + pending * fmt + static)
                    prev_proposal = prop
                final = sum(
                    ob[head]["state_array_bytes"]
                    for head in ("reference", "proposal", a)
                )
            assert (
                expected == rec["peak_state_array_bytes"]
                and final == rec["state_array_bytes_after_terminal"]
            ), (c, a, expected, rec["peak_state_array_bytes"])
            audit[c][a] = dict(
                simultaneous_peak_numeric_bytes=expected, terminal_numeric_bytes=final
            )
    return audit


def validate(directory):
    assert fixtures()
    execution, chain = custody(directory)
    blocks, src = source()
    src["scored_quality_mask_rows"] = source_masks(directory, blocks)
    domain = read(directory / "domain.json")
    assert (
        domain["max_panel_rows"] == M
        and domain["axes"] == [23, 3, 1]
        and set(domain["policies"]) == set(LABELS)
    )
    assert domain["physical_terms"] == [None, *map(list, r17.PHYSICAL[1:])] and domain[
        "entries"
    ] == [None, *[[*p, b] for p in PAIRS for b in r17.COARSE]]
    assert domain["bank_states"] == [
        [0, 0.0],
        *[[INDEX[t], x] for t in TRIPLES for x in FINE],
    ]
    runs = {}
    cal = {}
    wrapped = {}
    for c, gap in CLOCKS.items():
        months, cal[c] = r15.calendar(blocks, gap)
        runs[c] = replay_heads(months, gap)
        wrapped[c] = replay_wrappers(blocks, runs[c], gap)
    data, served, hashes = compare_panels(directory, blocks, runs, wrapped)
    # Repeat the independent account with the exact binary64 ingredients and original issue order.
    exact = {
        c: replay_wrappers(blocks, runs[c], gap, data[c]) for c, gap in CLOCKS.items()
    }
    traces = {}
    model_work = native_costs(directory, blocks, runs, traces)
    doc, orders, loss = check_outcome_groups(directory, blocks, data)
    return dict(
        status="passed",
        verifier_sha256=digest(Path(__file__)),
        prior_independent_sha256=digest(PREVIOUS),
        custody=chain,
        source=src,
        method="Independent UTC and direction enumeration, original-q cell-stratum fitted/history forecasts and direct dense per-row cash accounts. Settled losses, unresolved original reservations and pessimistic missing-row charges are checked at each chronological prefix.",
        fixtures="Exact finite completion enumeration with overlapping liabilities, partial and permanent missingness, profit, depletion, comparator lanes and analytic tiny-budget limit.",
        cut=commission(directory, runs, blocks),
        served=served,
        issues=issues(directory, blocks, runs, cal, hashes),
        search=tables(directory, runs),
        fitted=audit_fits(directory, runs),
        row_charges=row_prices(directory, blocks, exact, data),
        wrapper_ledgers=wrapper_events(directory, blocks, exact, data),
        frontiers=exposures(directory, blocks, runs, exact, data),
        service=verify_service(directory, runs, blocks),
        loss=loss,
        schedule=decisions(directory, doc, data, blocks, orders),
        model_work=model_work,
        standalone_work=standalone_costs(directory, blocks, traces),
        wrapper_work=wrapper_work(directory, blocks, data),
        calendar_work=calendar_resources(
            directory, read(directory / "work.json"), blocks, data
        ),
        recorded_resources=recorded_costs(
            directory, SimpleNamespace(blocks=blocks), execution
        ),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fixtures-only", action="store_true")
    p.add_argument("--directory", type=Path, default=HERE)
    p.add_argument("--output", type=Path)
    opt = p.parse_args()
    if not __debug__:
        raise RuntimeError("Run without Python assertion suppression.")
    res = {"synthetic": fixtures()} if opt.fixtures_only else validate(opt.directory)
    encoded = json.dumps(res, indent=2, allow_nan=False) + "\n"
    if opt.output:
        opt.output.write_text(encoded)
    else:
        sys.stdout.write(encoded)


if __name__ == "__main__":
    main()
