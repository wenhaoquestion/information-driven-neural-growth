"""Independently verify the public Round 26 issuance, protection envelopes, and field scores."""

import argparse
import csv
from collections import Counter, defaultdict
from contextlib import ExitStack, contextmanager
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse, parse_qs
import io
from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import lru_cache
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import statistics
import struct
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[1] / "round_25/evaluation"
ROOT = HERE.parents[3]
GAMMA = Fraction(20, 21)
A = 1 - GAMMA
EPS = math.log1p(1 / 20)
ARMS = ("casewise", "uniform", "subset_common", "hourly_common")
NEUTRAL = "bank"
GROW = "domain_direct"
CLOCKS = {"delayed": 2, "prompt": 1}
FULL = 1 << 62


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(Path(path).read_bytes())


def independent_prior():
    path = PRIOR / "verify.py"
    assert (
        digest(path)
        == "cce075c2a4339e10fbcb7868ccf78ce5e53fc98239705a9f27dddb7c3689e652"
    )
    name = "independent_round25_field"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


prev = independent_prior()
fsum = math.fsum
ALL_ARMS = ARMS + prev.COMPETITORS
COHORTS = {
    "broadway_2019": ("broadway", 2017, "R26-A"),
    "broadway_2017": ("broadway", 2015, "R25-A"),
    "fremont_2015": ("fremont", 2013, "R23-A"),
}


@lru_cache(maxsize=16384)
def fraction(x):
    return Fraction.from_float(float(x))


@lru_cache(maxsize=16384)
def severity(q, g):
    q, g = fraction(q), fraction(g)
    return (g - q) / (1 - q) if g >= q else (q - g) / q


def lower_float(x):
    z = float(x)
    return math.nextafter(z, 0.0) if fraction(z) > x else z


def product_safe(weights, w):
    """Use exact rational products to decide a boundary in both signs, avoiding summed-log roundoff."""
    if not weights:
        return True
    u = fraction(w)
    counts = Counter(weights)
    num = 1
    den = 1
    for s, n in counts.items():
        r = 1 - u * s
        num *= r.numerator**n
        den *= r.denominator**n
    return num * (21 ** len(weights)) >= den * (20 ** len(weights))


def sub_weight(top):
    if not top:
        return 1.0
    if product_safe(top, 1.0):
        return 1.0
    tol = 128 * sys.float_info.epsilon * max(1, len(top))
    target = len(top) * EPS
    unique = Counter(map(float, top))

    def safe(w):
        if any(w * s >= 1 for s in unique):
            return product_safe(top, w)
        est = fsum(-count * math.log1p(-w * s) for s, count in unique.items())
        if abs(target - est) > tol:
            return est < target
        return product_safe(top, w)

    # Bisect on the ordered set of representable unit-interval doubles.
    lo = 0
    hi = struct.unpack(">Q", struct.pack(">d", 1.0))[0]
    while hi - lo > 1:
        k = (lo + hi) // 2
        u = struct.unpack(">d", struct.pack(">Q", k))[0]
        if safe(u):
            lo = k
        else:
            hi = k
    lower = struct.unpack(">d", struct.pack(">Q", lo))[0]
    upper = struct.unpack(">d", struct.pack(">Q", hi))[0]
    assert product_safe(top, lower) and not product_safe(top, upper)
    return lower


@dataclass
class Oracle:
    q: np.ndarray
    g: np.ndarray
    severity: tuple
    k: int
    order: tuple
    common: dict

    @classmethod
    def from_panel(cls, q, g):
        q = np.asarray(q, dtype=float)
        g = np.asarray(g, dtype=float)
        if (
            q.ndim != 1
            or q.shape != g.shape
            or not np.all((q > 0) & (q < 1) & (g > 0) & (g < 1))
        ):
            raise ValueError(
                "Expected equal one-dimensional interior probability vectors"
            )
        s = tuple(severity(x, z) for x, z in zip(q, g, strict=True))
        idx = tuple(sorted(range(len(s)), key=lambda i: -s[i]))
        k = max(1, len(s) // 10)
        top = tuple(s[i] for i in idx[:k])
        hour = lower_float(min(1, A / top[0])) if top and top[0] else 1.0
        return cls(
            q,
            g,
            s,
            k,
            idx,
            {
                "uniform": float(A),
                "hourly_common": hour,
                "subset_common": sub_weight(top),
            },
        )

    def expected(self, arm):
        if arm == "casewise":
            # Projection acts directly on the supplied probability, using the exact ratio 20/21.
            target = [
                min(
                    max(fraction(y), GAMMA * fraction(x)), 1 - GAMMA * (1 - fraction(x))
                )
                for x, y in zip(self.q, self.g, strict=True)
            ]
            weights = [float(min(1, A / s)) if s else 1.0 for s in self.severity]
        else:
            w = self.common[arm]
            weights = [w] * len(self.q)
            u = A if arm == "uniform" else fraction(w)
            target = [
                fraction(x) + u * (fraction(y) - fraction(x))
                for x, y in zip(self.q, self.g, strict=True)
            ]
        return np.array(list(map(float, target))), np.array(weights)

    def verify(self, arm, issued):
        """Nearest rounding and a single inward repair are allowed; prove the guarantee on the actual emitted doubles."""
        issued = np.asarray(issued, float)
        assert issued.shape == self.q.shape and ((issued > 0) & (issued < 1)).all()
        wanted, weights = self.expected(arm)
        for p, t, q in zip(issued, wanted, self.q, strict=True):
            assert p == t or abs(p - t) <= 2 * max(math.ulp(t), math.ulp(p)), (
                arm,
                p,
                t,
                q,
            )
        assert np.array_equal(issued[self.q == self.g], self.q[self.q == self.g])
        assert np.all(
            (issued >= np.minimum(self.q, self.g))
            & (issued <= np.maximum(self.q, self.g))
        )
        hazards = tuple(severity(q, p) for q, p in zip(self.q, issued, strict=True))
        if arm == "subset_common":
            worst = sorted(hazards, reverse=True)[: self.k]
            assert product_safe(worst, 1.0)
        else:
            assert all(h <= A for h in hazards), (arm, max(hazards, default=0))
        return weights, hazards


def direct_excess(q, p):
    q = np.asarray(q)
    p = np.asarray(p)
    return np.c_[np.log1p(-q) - np.log1p(-p), np.log(q) - np.log(p)]


def literal_labels(q, p, indices, labels):
    den = math.prod(
        fraction(q[i]) if y else 1 - fraction(q[i])
        for i, y in zip(indices, labels, strict=True)
    )
    num = math.prod(
        fraction(p[i]) if y else 1 - fraction(p[i])
        for i, y in zip(indices, labels, strict=True)
    )
    return den / num


def fixtures():
    cases = [
        ([0.2, 0.55, 0.9, 0.31, 0.42], [0.81, 0.11, 0.9, 0.01, 0.93]),
        ([0.03, 0.97, 0.6, 0.6], [0.03, 0.97, 0.6, 0.6]),
        ([0.19, 0.81, 0.19, 0.81], [0.8, 0.2, 0.8, 0.2]),
        ([0.52, 0.6, 0.2], [0.523, 0.587, 0.198]),
        ([0.0125, 0.9, 0.3], [0.99, 0.01, 0.31]),
    ]
    checks = 0
    for q, g in cases:
        oracle = Oracle.from_panel(q, g)
        q = oracle.q
        g = oracle.g
        for arm in ARMS:
            p, _ = oracle.expected(arm)
            # Inward rounding gives a fabricated representation guaranteed to satisfy the exact constraint.
            for i in range(len(p)):
                u = (
                    (min(1, A / oracle.severity[i]) if oracle.severity[i] else 1)
                    if arm == "casewise"
                    else A
                    if arm == "uniform"
                    else fraction(oracle.common[arm])
                )
                if severity(q[i], p[i]) > u * oracle.severity[i]:
                    p[i] = math.nextafter(p[i], q[i])
            oracle.verify(arm, p)
            costs = direct_excess(q, p)
            for n in range(1, len(q) + 1):
                for subset in itertools.combinations(range(len(q)), n):
                    losses = [
                        literal_labels(q, p, subset, y)
                        for y in itertools.product((0, 1), repeat=n)
                    ]
                    expected = math.prod(1 / (1 - severity(q[i], p[i])) for i in subset)
                    assert max(losses) == expected
                    assert expected <= Fraction(21, 20) ** n
                    observed = fsum(np.max(costs[list(subset)], axis=1))
                    assert abs(math.log(float(expected)) - observed) < 2e-14
                    checks += len(losses)
    mixed = Oracle.from_panel(np.full(20, 0.5), np.r_[0.99, 0.61, np.full(18, 0.51)])
    assert (
        mixed.k == 2
        and 0 < mixed.common["hourly_common"] < mixed.common["subset_common"] < 1
    )
    assert not product_safe(
        tuple(mixed.severity[i] for i in mixed.order[:2]),
        math.nextafter(mixed.common["subset_common"], 1.0),
    )
    # With only one measured member, the K-hour average bound does not constrain its cost by itself.
    scalar = mixed.common["subset_common"]
    assert (1 - fraction(scalar) * mixed.severity[0]) < GAMMA
    mp, _, _, _ = exact_emission(mixed, "subset_common")
    subsets = 0
    for size in (2, 3):
        for ii in itertools.combinations(range(20), size):
            worst = max(
                literal_labels(mixed.q, mp, ii, ys)
                for ys in itertools.product((0, 1), repeat=size)
            )
            assert worst == math.prod(1 / (1 - severity(mixed.q[i], mp[i])) for i in ii)
            assert worst <= Fraction(21, 20) ** size
            subsets += 1
    stamps = [f"2019-01-01T{i:02}:00:00-08:00" for i in range(5)]
    m = np.full(5, 0.5)
    fake_joint = np.full((5, 4), 0.25)
    v.configure(prev.SITES["broadway"])
    for design in prev.DESIGNS:
        assignments, selected, _, meta = v.plan(
            design,
            fake_joint,
            m,
            stamps,
            v.datekeys(prev.SITES["broadway"].peers, stamps),
        )
        assert (
            len(selected) == meta["budget"] == 0
            and np.all(assignments == -1)
            and Oracle.from_panel(m, m).k == 1
        )
    candidates = (0.3, 0.7, 0.4, 0.8)
    baseline = (0.5, 0.5, 0.5, 0.5)
    idx = (0, 2)
    ys = (0, 1)
    known = literal_labels(baseline, candidates, idx, ys)
    completions = [
        literal_labels(baseline, candidates, (0, 1, 2, 3), (0, a, 1, b))
        for a, b in itertools.product((0, 1), repeat=2)
    ]
    bounds = [
        known
        * math.prod(
            fn(literal_labels(baseline, candidates, [i], [y]) for y in (0, 1))
            for i in (1, 3)
        )
        for fn in (min, max)
    ]
    assert [min(completions), max(completions)] == bounds
    return dict(
        fabricated_binary_subsets_and_assignments=checks,
        exhaustive_k2_pair_and_triple_subsets=subsets,
        short_issue_shift_budget=0,
        short_issue_protection_budget=1,
        mixed_issue_k=2,
        singleton_exceeds_nominal_epsilon_under_subset_cap=True,
        two_missing_binary_completion_labels=4,
        safe_lower_and_next_float_infeasible=True,
    )


r12, r19, r20, r21, v = prev.r12, prev.r19, prev.r20, prev.r21, prev.v
check_values, close, subset = prev.check_values, prev.close, prev.subset
sha = prev.sha
CODES = prev.CODES
WARM = SCORE = 24


def day(site, stamp):
    prefix = (
        "R26-A"
        if site.start == 2017
        else "R23-A"
        if site.name == "fremont"
        else "R25-A"
    )
    return (
        hashlib.sha256(
            f"{prefix}|{site.resource}|{stamp.date().isoformat()}".encode()
        ).digest()[0]
        < 64
    )


def native_index(site, receipt, first, last):
    pinned = receipt
    raw_file = ROOT / pinned["archive"] if pinned["status"] == "available" else None
    data = defaultdict(set)
    seen = Counter()
    subhour = set()
    rawstamp = set()
    row_count = 0
    if raw_file:
        assert digest(raw_file) == pinned["gzip_sha256"]
        plain = gzip.decompress(raw_file.read_bytes())
        assert sha(plain) == pinned["raw_response_sha256"]
        tab = csv.reader(io.StringIO(plain.decode("utf-8-sig"), newline=""))
        assert tuple(next(tab)) == site.fields
        for r in tab:
            assert len(r) == len(site.fields)
            d = datetime.fromisoformat(r[0])
            assert d.tzinfo is None and first <= d < last
            h = d.replace(minute=0, second=0, microsecond=0)
            rawstamp.add(r[0])
            row_count += 1
            if d != h or r[0].partition(".")[2].strip("0"):
                subhour.add(h)
            else:
                data[h].add(tuple(r[1:]))
                seen[h] += 1
        assert row_count == pinned["source_records"] and row_count < 100000
        u = urlparse(pinned["query_url"])
        assert (
            u.hostname in ("cos-data.seattle.gov", "data.seattle.gov")
            and u.path == f"/resource/{site.resource}.csv"
        )
        assert parse_qs(u.query) == {
            "$select": [",".join(site.fields)],
            "$where": [
                f"date >= '{first:%Y-%m-%dT%H:%M:%S}' AND date < '{last:%Y-%m-%dT%H:%M:%S}'"
            ],
            "$order": ["date"],
            "$limit": ["100000"],
        }
    transport = (
        dict(
            raw_records=row_count,
            distinct_timestamp_tokens=len(rawstamp),
            distinct_wall_hours=len(set(data) | subhour),
            unsupported_wall_hours=len(subhour),
            native_repeated_wall_hours=sum(seen[k] > 1 for k in set(data) - subhour),
            exact_duplicate_native_rows=sum(
                seen[k] - len(data[k]) for k in set(data) - subhour
            ),
            conflicting_native_wall_hours=sum(
                len(data[k]) > 1 for k in set(data) - subhour
            ),
        )
        if raw_file
        else {}
    )
    return data, subhour, transport


def fresh_source(site):
    store = HERE / "source" / site.name
    receipt = read(store / "source_receipt.json")
    start = datetime(site.start, 1, 1)
    cut = datetime(site.start + 2, 1, 1)
    end = datetime(site.start + 4, 1, 1)
    original = read(PRIOR / "source/broadway/source_receipt.json")
    wd, mw, wt = native_index(site, original, datetime(2015, 1, 1), cut)
    td, mt, tt = native_index(site, receipt, cut, end)
    assert not (set(wd) & set(td))
    data = wd | td
    subhour = mw | mt
    hour = timedelta(hours=1)
    utc = lambda d: d.replace(tzinfo=r12.SEATTLE).astimezone(timezone.utc)
    physical = defaultdict(list)
    t0, t1 = utc(start), utc(end)
    for i in range((t1 - t0) // hour):
        z = (t0 + i * hour).astimezone(r12.SEATTLE)
        physical[z.replace(tzinfo=None)].append(z)
    mo = defaultdict(list)
    stats = defaultdict(Counter)
    published = defaultdict(Counter)
    held = {}
    runs = defaultdict(list)

    def pattern(y):
        return ("neither", "b_only", "a_only", "both")[
            2 * int(y[0] >= 0) + int(y[1] >= 0)
        ]

    with ExitStack() as stack:
        a, f = [
            csv.reader(stack.enter_context(gzip.open(store / k, "rt", newline="")))
            for k in ("assessment.csv.gz", "feedback.csv.gz")
        ]
        assert next(a) == [
            "timestamp",
            *site.peers,
            "A_reason",
            "B_reason",
            "A_count",
            "B_count",
        ] and next(f) == ["timestamp", *site.peers]
        for i in range((end - start) // hour):
            d = start + i * hour
            physical_d = physical.get(d, ())
            phase = "warm" if d < cut else "target"
            keys = (phase, d.strftime("%Y-%m"), d.strftime("%Y"), d.date().isoformat())
            for k in keys:
                stats[k]["wall_hours"] += 1
                if len(physical_d) != 1:
                    stats[k]["ambiguous" if physical_d else "nonexistent"] += 1
            if len(physical_d) != 1:
                continue
            dt = physical_d[0]
            ts = dt.isoformat()
            record = data.get(d)
            reason = (
                "source_unavailable"
                if d >= cut and receipt["status"] != "available"
                else "unsupported_resolution"
                if d in subhour
                else "absent"
                if not record
                else "conflict"
                if len(record) != 1
                else None
            )
            vals = [r12.integer(v) for v in next(iter(record))] if not reason else None
            if vals and None not in vals and vals[0] != sum(vals[1:]):
                reason = "combined_mismatch"
            raw = [None, None] if reason else vals[1:3]
            why = [
                reason or ("accepted" if val is not None else "invalid_channel")
                for val in raw
            ]
            bits = [-1 if val is None else int(val >= 25) for val in raw]
            target = phase == "target"
            audit = target and day(site, dt)
            released = [-1 if audit else bits[0], -1 if target else bits[1]]
            enc = lambda k: "" if k is None or k == -1 else str(k)
            assert next(a) == [ts, *map(enc, bits), *why, *map(enc, raw)] and next(
                f
            ) == [ts, *map(enc, released)]
            if target:
                held[dt.date().isoformat()] = audit
            one = Counter(
                intended=1,
                known_a=int(bits[0] >= 0),
                known_b=int(bits[1] >= 0),
                busy_a=int(bits[0] == 1),
                busy_b=int(bits[1] == 1),
                audit_slots=int(audit),
                valid_audit=int(audit and bits[0] >= 0),
                busy_audit=int(audit and bits[0] == 1),
                zero_a=int(raw[0] == 0),
                zero_b=int(raw[1] == 0),
            )
            one["native_" + pattern(bits)] += 1
            one["feedback_" + pattern(released)] += 1
            if min(bits) >= 0:
                one["state_" + "".join(map(str, bits))] += 1
            for j, field in enumerate(site.peers):
                one[field + "_reason_" + why[j]] += 1
                one[field + "_released_known"] += int(released[j] >= 0)
                one[field + "_withheld_known"] += int(bits[j] >= 0 and released[j] < 0)
                for status, ok in [
                    ("native_missing", raw[j] is None),
                    ("recorded_zero", raw[j] == 0),
                ]:
                    if ok:
                        runs[phase, field, status].append(dt)
            quality = Counter(intended=1, audit_hours=int(audit))
            quality[
                {
                    "both": "both_valid",
                    "neither": "both_missing",
                    "a_only": "A_only",
                    "b_only": "B_only",
                }[pattern(bits)]
            ] += 1
            if vals is not None:
                quality[
                    "incomplete_numeric"
                    if None in vals
                    else "complete_mismatch"
                    if reason == "combined_mismatch"
                    else "complete_agree"
                ] += 1
            for j, letter in enumerate(("A", "B")):
                if bits[j] < 0:
                    quality[letter + "_missing"] += 1
                    quality[letter + "_reason_" + why[j]] += 1
                else:
                    quality[letter + "_valid"] += 1
                    quality[letter + ("_busy" if bits[j] else "_quiet")] += 1
                    quality[letter + "_zero"] += int(raw[j] == 0)
                    quality[letter + "_exposed"] += int(released[j] >= 0)
                    quality[letter + "_exposed_busy"] += int(released[j] == 1)
                    quality[letter + "_withheld_valid"] += int(released[j] < 0)
            if audit:
                quality["audit_valid"] += int(bits[0] >= 0)
                quality[
                    "audit_missing"
                    if bits[0] < 0
                    else "audit_busy"
                    if bits[0]
                    else "audit_quiet"
                ] += 1
            for k in keys:
                stats[k].update(one)
                published[k].update(quality)
            mo[r12.month_id(dt.year, dt.month)].append(
                (
                    dt,
                    3 * dt.hour + max(0, dt.weekday() - 4),
                    bits,
                    [val == 0 for val in raw],
                    why,
                )
            )
        assert next(a, None) is next(f, None) is None
    assert len(mo) == 48 and len(held) == (end - cut).days
    with (store / "day_mask.csv").open(newline="") as f:
        rd = csv.reader(f)
        assert next(rd) == ["date", "sha256", "first_byte", "A_held_out"]
        for (date, bit), row in zip(held.items(), rd, strict=True):
            salt = "R26-A"
            h = sha(f"{salt}|{site.resource}|{date}".encode())
            assert row == [date, h, str(int(h[:2], 16)), str(int(bit))]
    coverage = json.loads(gzip.decompress((store / "coverage.json.gz").read_bytes()))
    check_values(
        coverage,
        fields=list(site.fields),
        audit_days=sum(held.values()),
        target_days=len(held),
        site=site.name,
        resource=site.resource,
    )
    assert (
        wt == coverage["transport_original_warm_edition"]
        and tt == coverage["transport_target"]
    )
    nper = 0
    for kind, periods in coverage["periods"].items():
        for k, z in periods.items():
            assert z == {name: published[k][name] for name in z} and not (
                set(published[k]) - set(z)
            )
            nper += 1
    assert nper == len(published)
    census = read(HERE / "source/census.json")["sites"]["broadway"]
    for k, values in census["period_values"].items():
        for period, sequence in values.items():
            assert sequence == [published[period][field] for field in census["columns"]]
    assert (
        census["raw_response_sha256"] == receipt["raw_response_sha256"]
        and census["warm_raw_sha256"] == original["raw_response_sha256"]
    )
    assert census["transport"] == tt
    assert census["files_sha256"] == {
        f: digest(store / f) for f in census["files_sha256"]
    }
    recs = []
    for (ph, field, kind), vals_ in runs.items():
        for _, rseq in itertools.groupby(
            enumerate(vals_), lambda e: e[1].astimezone(timezone.utc) - e[0] * hour
        ):
            dates = list(rseq)
            recs.append(
                (
                    ph,
                    field,
                    "missing" if kind == "native_missing" else "observed_zero",
                    dates[0][1].isoformat(),
                    dates[-1][1].isoformat(),
                    str(len(dates)),
                )
            )
    recs.sort(key=lambda r: (r[3], r[1], r[2]))
    with gzip.open(store / "direction_runs.csv.gz", "rt") as f:
        tab = csv.reader(f)
        assert next(tab) == ["phase", "field", "status", "start", "end", "hours"]
        assert all(tuple(row) == x for row, x in zip(tab, recs, strict=True))
    blocks = []
    for t, rows in mo.items():
        d, c, y, z, why = zip(*rows, strict=True)
        blocks.append(
            r21.Assessment(
                t, d, np.asarray(c), np.asarray(y, np.int8), np.asarray(z, bool), why
            )
        )
    return (
        blocks,
        dict(
            source_census_periods=nper,
            zero_and_missing_runs=len(recs),
            resource=site.resource,
            fields=list(site.peers),
            raw_sha256=receipt.get("raw_response_sha256"),
            warm_raw_sha256=original["raw_response_sha256"],
            warm=stats["warm"],
            target=stats["target"],
            warm_transport=wt,
            target_transport=tt,
            held_dates=sum(held.values()),
            tape_sha256=digest(store / "feedback.csv.gz"),
            assessment_sha256=digest(store / "assessment.csv.gz"),
        ),
        stats,
        runs,
    )


@contextmanager
def bind_prior(**values):
    previous = {k: getattr(prev, k) for k in values}
    for k, v in values.items():
        setattr(prev, k, v)
    try:
        yield
    finally:
        for k, v in previous.items():
            setattr(prev, k, v)


def source_and_controls(name):
    fresh = name == "broadway_2019"
    key, start, prefix = COHORTS[name]
    template = prev.SITES[key]
    site = v.Site(key, template.resource, start, template.fields)
    if fresh:
        assess, proof, *_ = fresh_source(site)
        # Independently compare the earlier *assessment*, not its scoring-time feedback, with the new warm vintage.
        historical, _, *_ = prev.source(template)
        for new, old in zip(assess[:24], historical[24:], strict=True):
            assert (
                new.dates == old.dates
                and np.array_equal(new.y, old.y)
                and np.array_equal(new.zero, old.zero)
                and new.reasons == old.reasons
            )
        proof["matched_prior_assessment_hours"] = sum(len(b.y) for b in assess[:24])
    else:
        assess, proof, *_ = prev.source(site)
    with bind_prior(day=day):
        supplied = prev.supplied(site, assess)
        proof["withheld_canary"] = prev.masking_canary(site, assess, supplied)
    native_dir = HERE / name / "native" if fresh else PRIOR / key
    if fresh:
        native_site = v.Site("native", template.resource, start, template.fields)
        with bind_prior(HERE=HERE / name):
            panels, _, bs, native, checks = prev.original_models(native_site, supplied)
            events, details = prev.inspect_events(
                native_site, supplied, bs, panels, native
            )
            checks["native_events"] = events["counts"]
            checks["native_costs"] = prev.resources(
                native_site, supplied, bs, details, native, prices=False
            )
    else:
        with gzip.open(native_dir / "panels.csv.gz", "rt") as f:
            panels = prev.p.echo_rows(site, supplied, f)
        prev_receipt = read(PRIOR / "verification.json")
        assert prev_receipt["verifier_sha256"] == digest(PRIOR / "verify.py")
        rec = read(native_dir / "execution_receipt.json")
        assert rec["sha256"]["panels.csv.gz"] == digest(native_dir / "panels.csv.gz")
        assert prev_receipt["sites"][key]["execution_receipt_sha256"] == digest(
            native_dir / "execution_receipt.json"
        )
        checks = {
            "pinned_previous_raw_models_and_evidence_sha256": digest(
                PRIOR / "verification.json"
            ),
            "original_panel_sha256": rec["sha256"]["panels.csv.gz"],
        }
    return site, assess, supplied, proof, panels, checks


def exact_emission(oracle, arm):
    """Round each feature-pair's real projection, then impose the cap on emitted binary64 probabilities."""
    x, w = oracle.expected(arm)
    unrounded = [
        fraction(q) + u * (fraction(g) - fraction(q))
        for q, g, s, u in zip(
            oracle.q,
            oracle.g,
            oracle.severity,
            (
                [min(1, A / s) if s else 1 for s in oracle.severity]
                if arm == "casewise"
                else [A if arm == "uniform" else fraction(oracle.common[arm])] * len(x)
            ),
            strict=True,
        )
    ]
    raw = tuple(severity(q, p) for q, p in zip(oracle.q, x, strict=True))
    subset = arm == "subset_common" and oracle.k > 1
    binding = subset and not product_safe(sorted(raw, reverse=True)[: oracle.k], 1.0)
    if subset:
        guard = np.array(
            [
                binding and ((fraction(m) > t and g > q) or (fraction(m) < t and g < q))
                for q, g, m, t in zip(oracle.q, oracle.g, x, unrounded, strict=True)
            ],
            bool,
        )
    else:
        guard = np.fromiter((s > A for s in raw), bool, count=len(raw))
    x[guard] = np.nextafter(x[guard], oracle.q[guard])
    return x, w, guard, binding


def ratio_ln(x):
    """Accurate signed logarithm of an exact positive ratio; works across subnormal binary64 inputs."""
    if x == 1:
        return 0.0
    if Fraction(1, 2) <= x <= 2:
        return math.log1p(float(x - 1))
    try:
        z = float(x)
        if math.isfinite(z) and z > 0:
            return math.log(z)
    except OverflowError:
        pass
    with localcontext() as ctx:
        ctx.prec = 60
        return float((Decimal(x.numerator) / Decimal(x.denominator)).ln())


@lru_cache(maxsize=32768)
def signed_pair(q, p):
    base, issue = fraction(q), fraction(p)
    return ratio_ln((1 - base) / (1 - issue)), ratio_ln(base / issue)


def stable_excess(q, p):
    return np.asarray(
        [signed_pair(float(a), float(b)) for a, b in zip(q, p, strict=True)]
    ).reshape(-1, 2)


def kernel_accounting(oracle, arm, outgoing, guarded):
    """Audit the implementation's recorded work separately from the exact root proof."""
    unique = dict.fromkeys(
        (float(q), float(g)) for q, g in zip(oracle.q, oracle.g, strict=True)
    )
    groups = {
        key: (fraction(q), fraction(g), severity(q, g))
        if q != g
        else (Fraction(0),) * 3
        for key in unique
        for q, g in [key]
    }
    meter = Counter()
    meter["exact_input_group_estimate_bytes"] = sys.getsizeof(groups) + sum(
        sys.getsizeof(key)
        + sum(map(sys.getsizeof, key))
        + sys.getsizeof(tup)
        + sum(
            sys.getsizeof(f) + sys.getsizeof(f.numerator) + sys.getsizeof(f.denominator)
            for f in tup
        )
        for key, tup in groups.items()
    )

    def estimate_product(seq, w):
        # Numerator/denominator storage before reduction; the independent decision uses a reduced product.
        u, v = w.as_integer_ratio()
        num = den = 1
        for f, count in Counter(seq).items():
            den *= (20 * v * f.denominator) ** count
            num *= (21 * (v * f.denominator - u * f.numerator)) ** count
        meter["exact_product_evaluations"] += 1
        meter["exact_product_group_factors"] += len(set(seq))
        meter["peak_product_integer_bits"] = max(
            meter["peak_product_integer_bits"], num.bit_length(), den.bit_length()
        )

    if arm.endswith("_common"):
        top = [
            oracle.severity[i]
            for i in oracle.order[: oracle.k if arm == "subset_common" else 1]
        ]
        w = oracle.common[arm]
        if top and top[0]:
            if len(top) == 1:
                estimate_product(top, w)
            else:
                estimate_product(top, 1.0)
                if w < 1:
                    low, high = 0.0, 1.0
                    freq = Counter(top)
                    while low < (mid := (low + high) / 2) < high:
                        meter["floating_root_steps"] += 1
                        meter["floating_root_group_logs"] += len(freq)
                        occupied = math.fsum(
                            -n * math.log1p(-mid * float(f)) for f, n in freq.items()
                        )
                        if occupied <= len(top) * EPS:
                            low = mid
                        else:
                            high = mid
                    for _ in range(12):
                        estimate_product(top, low)
                        if low > w:
                            low = math.nextafter(low, 0.0)
                            continue
                        following = math.nextafter(low, 1.0)
                        estimate_product(top, following)
                        if low == w:
                            break
                        low = following
                    else:
                        low, high = 0.0, 1.0
                        while low < (mid := (low + high) / 2) < high:
                            estimate_product(top, mid)
                            meter["exact_fallback_steps"] += 1
                            if mid <= w:
                                low = mid
                            else:
                                high = mid
                        estimate_product(top, low)
                if arm == "subset_common":
                    before = oracle.expected(arm)[0]
                    raw = sorted(
                        (severity(q, p) for q, p in zip(oracle.q, before, strict=True)),
                        reverse=True,
                    )
                    estimate_product(raw[: oracle.k], 1.0)
                    if guarded:
                        estimate_product(
                            sorted(outgoing, reverse=True)[: oracle.k], 1.0
                        )
    return meter


def price_receipt(oracle, arm, p, qjoint, orig_joint, weight, c, record):
    ideal, ww, guards, subset_guard = exact_emission(oracle, arm)
    assert np.array_equal(ideal, p) and np.array_equal(ww, weight), arm
    _, severity_out = oracle.verify(arm, p)
    inc = stable_excess(oracle.q, p)
    worst = inc.max(axis=1)
    np.testing.assert_allclose(c, worst, rtol=4e-14, atol=8e-16)
    # Untouched rows keep the original four floats. The changed group inherits the bank's conditional distribution.
    same = oracle.q == p
    assert np.array_equal(qjoint[same], orig_joint[same])
    for i, j, mass in [(0, 2, 1 - p), (1, 3, p)]:
        if np.any(~same):
            a, b = orig_joint[~same, i], orig_joint[~same, j]
            small = np.minimum(a, b) / (a + b) * mass[~same]
            for mask, first, second in ((a <= b, i, j), (a > b, j, i)):
                assert np.array_equal(qjoint[~same, first][mask], small[mask])
                assert np.array_equal(
                    qjoint[~same, second][mask], (mass[~same] - small)[mask]
                )
            np.testing.assert_allclose(
                qjoint[~same, i], mass[~same] * a / (a + b), rtol=8e-15, atol=2e-16
            )
            np.testing.assert_allclose(
                qjoint[~same, j], mass[~same] * b / (a + b), rtol=8e-15, atol=2e-16
            )
    assert (
        np.all((qjoint > 0) & (qjoint < 1))
        and np.max(abs(qjoint.sum(axis=1) - 1)) < 6e-15
    )
    n = len(p)
    k = oracle.k
    ranks = sorted(range(n), key=lambda i: -severity_out[i])
    order_hash = hashlib.sha256(
        np.asarray(oracle.order, dtype="<i8").tobytes()
        + np.asarray(ranks, dtype="<i8").tobytes()
    ).hexdigest()
    result = dict(
        order_sha256=order_hash,
        max_cost=float(worst[ranks[0]]) if n else 0.0,
        top_k_cost=fsum(worst[ranks[:k]]),
        k=k,
        common_weight=oracle.common.get(arm),
    )
    w = oracle.common.get(arm)
    common = arm.endswith("_common")
    if common:
        top = oracle.order[: k if arm == "subset_common" else 1]
        scale = math.prod(1 - fraction(w) * oracle.severity[i] for i in top) / (
            GAMMA ** len(top)
        )
        result.update(
            lower=w,
            upper=math.nextafter(w, 1.0) if w < 1 else 1.0,
            residual=ratio_ln(scale),
            binding=w < 1,
        )
    else:
        result.update(lower=None, upper=None, residual=None, binding=False)
    unique = set(zip(oracle.q, oracle.g))
    expected = Counter(
        validated_direct_values=2 * n,
        validated_joint_values=4 * n,
        input_rows=n,
        ranked_severity_rows=n,
        ranked_emitted_rows=n,
        scored_binary_label_cases=2 * n,
        distinct_input_pairs=len(unique),
        rounded_cap_check_rank_rows=n if arm == "subset_common" and oracle.k > 1 else 0,
        emitted_subset_guard_passes=int(subset_guard),
        near_endpoint_guarded_rows=int(guards.sum()),
        unchanged_input_rows=int((oracle.q == oracle.g).sum()),
        full_growth_rows=int(((oracle.g != oracle.q) & (p == oracle.g)).sum()),
        partial_growth_rows=int(((oracle.g != p) & (p != oracle.q)).sum()),
        no_growth_despite_disagreement_rows=int(
            ((oracle.g != oracle.q) & (p == oracle.q)).sum()
        ),
        joint_copy_rows=n,
        joint_lift_rows=int((p != oracle.q).sum()),
        post_issue_state_bytes=0,
        shared_input_array_bytes=48 * n,
        returned_array_bytes=n * (9 * 8 + 1 + 32),
        order_commitment_bytes_hashed=16 * n,
    )
    expected["exact_interpolations"] = sum(
        a != b
        and (
            (arm == "casewise" and severity(a, b) > A)
            or (arm != "casewise" and oracle.common[arm] != 1)
        )
        for a, b in unique
    )
    work = record["work"]
    if len(unique) == 0 or np.array_equal(oracle.q, oracle.g):
        expected.update(identity_issue_fast_path=1)
        for key in (
            "ranked_severity_rows",
            "ranked_emitted_rows",
            "scored_binary_label_cases",
            "rounded_cap_check_rank_rows",
            "distinct_input_pairs",
            "exact_input_group_estimate_bytes",
        ):
            expected[key] = 0
        expected["returned_array_bytes"] = 65 * n
    else:
        expected.update(kernel_accounting(oracle, arm, severity_out, subset_guard))
    for key, val in expected.items():
        assert work.get(key, 0) == val, (arm, key, work.get(key), val)
    assert all(work.get(key, 0) == expected.get(key, 0) for key in work), (
        arm,
        set(work) - set(expected),
    )
    if arm == "subset_common" and w != 1:
        assert work["floating_root_steps"] > 0 and work[
            "floating_root_group_logs"
        ] == work["floating_root_steps"] * len(
            set(oracle.severity[i] for i in oracle.order[:k])
        )
    return result, inc, worst, expected


def fixed_set_stats(y, select, d, worst, ordered, k, arm):
    sel = np.flatnonzero(select)
    known = sel[y[sel] >= 0]
    missing = sel[y[sel] < 0]
    size = len(sel)
    valid = len(known)
    observed = fsum(d[i, y[i]] for i in known)
    lo = fsum([observed, *d[missing].min(axis=1)])
    hi = fsum([observed, *d[missing].max(axis=1)])
    total = fsum(worst[sel])
    maximum = fsum(ordered[:size])
    theorem = bool(size) and (arm != "subset_common" or size >= k)
    if theorem:
        assert maximum <= size * EPS + 2e-13 * size
    return dict(
        n=size,
        valid=valid,
        missing=len(missing),
        busy=int(np.sum(y[sel] == 1)),
        quiet=int(np.sum(y[sel] == 0)),
        realized_excess_nats=observed if valid else None,
        observed_additive_excess_nats=observed,
        compatible_min_excess_nats=lo,
        compatible_max_excess_nats=hi,
        all_labels_worst_nats=total,
        all_labels_worst_nats_per_member=total / size if size else None,
        size_only_max_nats=maximum,
        e_times_n_nats=size * EPS,
        nonempty_below_K=0 < size < k,
        point_or_size_theorem_applies=theorem,
        exact_bound_within_e_times_n=total <= size * EPS + 2e-12 if size else None,
    )


def exposure_stats(y, sel, q, g, p, weight, d, worst):
    sel = np.asarray(sel, bool)
    use = sel & (y >= 0)
    ii = np.flatnonzero(use)
    diff = sel & (q != g)
    frac = (p[diff] - q[diff]) / (g[diff] - q[diff])
    all_raw = stable_excess(q, g)
    raw = fsum(all_raw[ii, y[ii]])
    actual = fsum(d[ii, y[ii]])
    has = bool(len(ii))
    return dict(
        n=int(sel.sum()),
        known=len(ii),
        q_equals_g=int((sel & (q == g)).sum()),
        growth_disagrees=int(diff.sum()),
        fully_retained=int((diff & (p == g)).sum()),
        partially_retained=int((sel & (p != g) & (p != q)).sum()),
        no_retained_move=int((diff & (p == q)).sum()),
        realized_fraction_sum=fsum(frac),
        nominal_weight_sum=fsum(weight[sel]),
        absolute_candidate_movement=fsum(abs(g[sel] - q[sel])),
        absolute_issued_movement=fsum(abs(p[sel] - q[sel])),
        all_label_max_raw_growth_harm=fsum(all_raw[sel].max(axis=1)),
        all_label_max_issued_harm=fsum(worst[sel]),
        all_label_max_raw_growth_gain=-fsum(all_raw[sel].min(axis=1)),
        growth_gain_over_bank_nats=-raw if has else None,
        issued_gain_over_bank_nats=-actual if has else None,
        issued_gain_over_growth_nats=raw - actual if has else None,
    )


plan, payoff, loss_a, datekeys, score_check, calibration = (
    prev.plan,
    prev.payoff,
    prev.loss_a,
    prev.datekeys,
    prev.score_check,
    prev.calibration,
)


def field_outcomes(name, site, directory, assessment, original):
    ARMS = ALL_ARMS
    SIDE = site.peers
    SCENARIOS = prev.SCENARIOS
    DESIGNS = prev.DESIGNS
    v.configure(site)
    meta = read(directory / "results.json")
    native_dir = directory / "native" if name == "broadway_2019" else PRIOR / site.name
    source_dir = (HERE if name == "broadway_2019" else PRIOR) / "source" / site.name
    check_values(
        meta,
        site=name,
        arms=list(ALL_ARMS),
        field_ids=list(site.peers),
        comparisons=231,
        primary="casewise_vs_uniform",
        secondary="subset_common_vs_hourly_common",
        protocol_sha256=digest(HERE / "OUTCOMES_PROTOCOL.md"),
        assessment_sha256=digest(source_dir / "assessment.csv.gz"),
        feedback_sha256=digest(source_dir / "feedback.csv.gz"),
        census_sha256=digest(source_dir.parent / "census.json"),
        native_panel_sha256=digest(native_dir / "panels.csv.gz"),
        transformed_sha256=digest(directory / "transformed.csv.gz"),
    )
    for fn, rec in meta["artifacts"].items():
        assert rec["sha256"] == digest(directory / fn)
    with gzip.open(directory / "score_groups.json.gz", "rt") as f:
        R = json.load(f)
    stored = {}
    stats = Counter()
    prim = {s: {} for s in SCENARIOS}
    bs = assessment[WARM:]
    ym = np.concatenate([[r12.name(b.mid)] * len(b.y) for b in bs])
    dates = [d for b in bs for d in b.dates]
    times = [d.isoformat() for d in dates]
    hold = np.asarray([day(site, d) for d in dates])
    y = np.vstack([b.y for b in bs])
    why = np.vstack([b.reasons for b in bs])
    zeros = np.vstack([b.zero for b in bs])
    f = r19.possible(y)
    full = (y >= 0).all(axis=1)
    labels = ["|".join(z for z, ok in zip(CODES, mask) if ok) for mask in f]
    periods = [
        ("all", None, np.ones(len(y), bool)),
        *[
            ("years", str(yr), np.char.startswith(ym, str(yr)))
            for yr in sorted({d.year for d in dates})
        ],
        *[("months", mo, ym == mo) for mo in dict.fromkeys(ym)],
    ]
    with ExitStack() as stack:
        selections, ties, witness = (
            r20.table_reader(stack, directory, n)
            for n in (
                "schedules.csv.gz",
                "schedule_ties.csv.gz",
                "bounds_witness.csv.gz",
            )
        )
        for s in SCENARIOS:
            for c in CLOCKS:
                path = original[s, c]
                allslots = defaultdict(list)
                st = 0
                for t, b in enumerate(bs, WARM):
                    q, m = path[t]
                    n = len(b.y)
                    stamps = times[st : st + n]
                    keys = datekeys(site.peers, stamps)
                    ok = f[st : st + n]
                    mo = r12.name(b.mid)
                    for a in ARMS:
                        for design in DESIGNS:
                            slot, ids, p, edge = plan(design, q[a], m[a], stamps, keys)
                            allslots[design, a].append(slot)
                            h = payoff(slot, design)
                            row = next(ties)
                            subset(
                                row,
                                dict(
                                    scenario=s, clock=c, month=mo, arm=a, design=design
                                )
                                | {k: str(v) for k, v in edge.items()},
                            )
                            stats["tie_receipts"] += 1
                            for no, i in enumerate(ids, 1):
                                row = next(selections)
                                d = slot[i]
                                seen = h[i, ok[i]]
                                lo = int(seen.min())
                                hi = int(seen.max())
                                valid = (
                                    (b.y[i, 0] >= 0) if design == "a" else full[st + i]
                                )
                                subset(
                                    row,
                                    dict(
                                        clock=c,
                                        month=mo,
                                        arm=a,
                                        design=design,
                                        rank=str(no),
                                        timestamp=stamps[i],
                                        direction=SIDE[d],
                                        tie_sha256=keys[i][d].hex(),
                                        audit=str(int(hold[st + i])),
                                        feasible_states=labels[st + i],
                                        observed_hit=str(lo) if valid else "",
                                        min_hit=str(lo),
                                        max_hit=str(hi),
                                    ),
                                )
                                assert float(row["objective_p"]) == p[i]
                                stats["slots"] += 1
                    st += n
                ac = {k: np.concatenate(v) for k, v in allslots.items()}
                q = {a: np.vstack([path[t][0][a] for t in path]) for a in ARMS}
                m = {a: np.concatenate([path[t][1][a] for t in path]) for a in ARMS}
                stored[s, c] = (q, m, ac)
                loss = (loss_a(m["uniform"]) - loss_a(m["casewise"]))[:, [0, 1, 0, 1]]
                joint = np.log(q["casewise"]) - np.log(q["uniform"])
                for a, b in itertools.combinations(ARMS, 2):
                    term = np.log(q[a]) - np.log(q[b])
                    binary = (loss_a(m[b]) - loss_a(m[a]))[:, [0, 1, 0, 1]]
                    assert float(np.abs(term - binary).max()) < 1e-12
                    stats["common_conditional_complete_state_gain_identities"] += (
                        term.size
                    )
                for kind, delta, use in [
                    ("withheld_a_loss", loss, hold & (y[:, 0] < 0)),
                    ("all_a_loss", loss, y[:, 0] < 0),
                    ("joint_loss", joint, ~full),
                    *(
                        (
                            k + "_hits",
                            payoff(ac[k, "casewise"], k) - payoff(ac[k, "uniform"], k),
                            y[:, 0] < 0 if k == "a" else ~full,
                        )
                        for k in DESIGNS
                    ),
                ]:
                    _, _, lower, upper = r19.sharp(delta, f)
                    for i in np.flatnonzero(use):
                        row = next(witness)
                        subset(
                            row,
                            dict(
                                scenario=s,
                                clock=c,
                                month=ym[i],
                                timestamp=times[i],
                                quantity=kind,
                                feasible_states=labels[i],
                                min_state=CODES[lower[i]],
                                max_state=CODES[upper[i]],
                            ),
                        )
                        close(float(row["min_gain"]), delta[i, lower[i]], 1e-13)
                        close(float(row["max_gain"]), delta[i, upper[i]], 1e-13)
                        stats["jointly_feasible_witnesses"] += 1
                report = R["scenarios"][s]["clocks"][c]
                for tag, key, ix in periods:
                    rec = report[tag][key] if key else report["all"]
                    known = y[ix]
                    az = rec["availability"]
                    check_values(
                        az,
                        audit_dates_intended_hours=int(hold[ix].sum()),
                        audit_valid_a=int((hold[ix] & (known[:, 0] >= 0)).sum()),
                    )
                    for j, side in enumerate(SIDE):
                        hidden = (
                            hold[ix]
                            if j == 0
                            else np.full(len(known), s == "permanent")
                        )
                        valid = known[:, j] >= 0
                        check_values(
                            az["by_direction"][side],
                            naturally_known=int(valid.sum()),
                            naturally_missing=int((~valid).sum()),
                            busy=int((known[:, j] == 1).sum()),
                            recorded_zero=int(zeros[ix, j].sum()),
                            released_known=int((valid & ~hidden).sum()),
                            withheld_known=int((valid & hidden).sum()),
                            suppressed_already_unknown=int((~valid & hidden).sum()),
                            reason_counts=dict(Counter(why[ix, j])),
                        )
                    counts_ = {
                        label: int(np.all(known == state, axis=1).sum())
                        for label, state in zip(CODES, r19.OUTCOMES)
                    }
                    check_values(
                        rec,
                        intended=int(ix.sum()),
                        complete=sum(counts_.values()),
                        by_state=counts_,
                        budget=sum(
                            len(b.y) // 10
                            for b in bs
                            if key is None or r12.name(b.mid).startswith(key)
                        ),
                    )
                    for a in ARMS:
                        score_check(
                            rec["arms"][a],
                            q[a][ix],
                            m[a][ix],
                            {k: ac[k, a][ix] for k in DESIGNS},
                            known,
                            hold[ix],
                        )
                    for kind, eligible in [
                        ("all", np.ones(len(known), bool)),
                        ("withheld", hold[ix]),
                        ("nonwithheld", ~hold[ix]),
                    ]:
                        valid = eligible & (known[:, 0] >= 0)
                        ls = {}
                        for arm in ARMS:
                            calibration(
                                rec["arms"][arm]["calibration"][kind],
                                m[arm][ix],
                                known[:, 0],
                                eligible,
                            )
                            ls[arm] = fsum(
                                loss_a(m[arm][ix])[
                                    np.flatnonzero(valid), known[valid, 0]
                                ]
                            )
                        for arm in ARMS:
                            check_values(
                                rec["arms"][arm]["a"][kind],
                                rank=1 + sum(score < ls[arm] for score in ls.values())
                                if np.any(valid)
                                else None,
                            )
                        stats["calibration_tables"] += len(ARMS)
                    for a, b in itertools.combinations(ARMS, 2):
                        name = a + "_vs_" + b
                        rr = rec["comparisons"][name]
                        score_check(
                            rr,
                            q[a][ix],
                            m[a][ix],
                            {k: ac[k, a][ix] for k in DESIGNS},
                            known,
                            hold[ix],
                            (q[b][ix], m[b][ix], {k: ac[k, b][ix] for k in DESIGNS}),
                        )
                        for kind, eligible in [
                            ("withheld", hold[ix]),
                            ("nonwithheld", ~hold[ix]),
                            ("all", np.ones(len(known), bool)),
                        ]:
                            unknown = eligible & (known[:, 0] < 0)
                            delta = loss_a(m[b][ix]) - loss_a(m[a][ix])
                            for i, label in enumerate(("quiet", "busy")):
                                cls = rr["a"][kind]["by_class"][label]
                                term = delta[:, i]
                                seen = fsum(term[eligible & (known[:, 0] == i)])
                                check_values(
                                    cls,
                                    class_gain_lower_nats=seen
                                    + fsum(np.minimum(0.0, term[unknown])),
                                    class_gain_upper_nats=seen
                                    + fsum(np.maximum(0.0, term[unknown])),
                                )
                                stats["class_gain_bounds_verified"] += 1
                        stats["within_view_pairs"] += 1
                prim[s][c] = {
                    k: dict(
                        report["all"]["comparisons"]["casewise_vs_" + k]["a"][
                            "withheld"
                        ]
                    )
                    for k in ARMS[1:]
                }
        assert all(next(rr, None) is None for rr in (selections, ties, witness))
    price = read(directory / "schedule_costs.json")
    assert price["transformed_sha256"] == meta["transformed_sha256"]
    for s in SCENARIOS:
        for c in CLOCKS:
            assert set(price["clocks"][c]) == {
                "tie_keys",
                *(a + "/" + d for a in ARMS for d in DESIGNS),
            }
            for rec in price["clocks"][c].values():
                assert (
                    rec["calls"] == SCORE
                    and len(rec["pass_ns"]) == 3
                    and min(rec["pass_ns"]) > 0
                    and statistics.median(rec["pass_ns"]) == rec["median_ns"]
                    and 0 <= rec["temporary_bytes"] <= rec["peak_above_entry"]
                )
                stats["schedule_prices"] += 1
    for c, z in meta["clocks"].items():
        whole = R["scenarios"]["permanent"]["clocks"][c]["all"]
        for short, key in [
            ("primary", "casewise_vs_uniform"),
            ("secondary", "subset_common_vs_hourly_common"),
        ]:
            assert z[short] == whole["comparisons"][key]
    return dict(counts=stats, a_withheld_gains=prim)


def number_fields(row, values, tol=3e-10):
    for k, number in values.items():
        if isinstance(number, (np.floating, float)):
            assert abs(float(row[k]) - number) <= tol, (k, row[k], number)
        else:
            assert row[k] == ("" if number is None else str(number)), (
                k,
                row[k],
                number,
            )


def transform_panels(name, site, assessment, original):
    directory = HERE / name
    combined = {}
    extra = {}
    counters = Counter()
    peaks = Counter()
    keys = (
        "scenario",
        "clock",
        "phase",
        "block",
        "month",
        "issue_time",
        "timestamp",
        "cell",
    )
    output = (
        *keys,
        *(f"p_{a}_{s}" for a in ARMS for s in CODES),
        *(f"m_{a}" for a in ARMS),
        *(f"u_{a}" for a in ARMS),
        *(f"c_{a}" for a in ARMS),
    )
    with (
        gzip.open(directory / "transformed.csv.gz", "rt") as f,
        gzip.open(directory / "transform_issues.jsonl.gz", "rt") as fp,
    ):
        rd = csv.DictReader(f)
        assert tuple(rd.fieldnames) == output
        for clock in CLOCKS:
            combined["permanent", clock] = {}
            for t, block in enumerate(assessment):
                native, scalars = original[clock][t]
                n = len(block.y)
                rows = list(itertools.islice(rd, n))
                stamps = [z.isoformat() for z in block.dates]
                for row, stamp, cell in zip(rows, stamps, block.cells, strict=True):
                    assert tuple(row[k] for k in keys) == (
                        "permanent",
                        clock,
                        "warm" if t < WARM else "scored",
                        str(t),
                        stamps[0][:7],
                        stamps[0],
                        stamp,
                        str(cell),
                    )
                oracle = Oracle.from_panel(scalars["bank"], scalars["domain_direct"])
                audited_q = {}
                audited_m = {}
                for arm in ARMS:
                    note = json.loads(next(fp))
                    m = np.array([float(x["m_" + arm]) for x in rows])
                    w = np.array([float(x["u_" + arm]) for x in rows])
                    c = np.array([float(x["c_" + arm]) for x in rows])
                    joint = np.array(
                        [[float(x["p_" + arm + "_" + s]) for s in CODES] for x in rows]
                    )
                    z, delta, worst, work = price_receipt(
                        oracle, arm, m, joint, native["bank"], w, c, note
                    )
                    for key in (
                        "common_weight",
                        "lower",
                        "upper",
                        "binding",
                        "order_sha256",
                    ):
                        assert note[key] == z[key], (name, clock, t, arm, key)
                    check_values(
                        note,
                        clock=clock,
                        block=t,
                        phase="warm" if t < WARM else "scored",
                        month=stamps[0][:7],
                        arm=arm,
                        N=n,
                        K=oracle.k,
                        sha256=prev.stream_hash(joint, m),
                        guards=work["near_endpoint_guarded_rows"],
                        equal=work["unchanged_input_rows"],
                        full=work["full_growth_rows"],
                        partial=work["partial_growth_rows"],
                        no_move=work["no_growth_despite_disagreement_rows"],
                    )
                    assert note["allowance"] == EPS
                    if z["residual"] is None:
                        assert note["residual"] is None
                    else:
                        assert abs(note["residual"] - z["residual"]) < 1e-14
                    close(note["sum_c"], fsum(worst), 2e-12)
                    close(note["top_k_sum_c"], z["top_k_cost"], 5e-13)
                    close(note["max_c"], z["max_cost"], 2e-15)
                    close(
                        note["projected_maximum_budget_residual"],
                        (
                            z["max_cost"] - EPS
                            if arm != "subset_common"
                            else z["top_k_cost"] - oracle.k * EPS
                        ),
                        6e-13,
                    )
                    counters["original_certificates"] += 1
                    counters["reconstructed_binary_and_joint_probabilities"] += n
                    counters["exact_common_roots"] += arm.endswith("_common")
                    counters["binding_common_roots"] += z["binding"]
                    counters["inward_adjustments"] += note["guards"]
                    counters["compared_numeric_work_fields"] += len(work)
                    counters["hypothetical_binary_outcome_excesses"] += n * 2
                    peaks["max_abs_emitted_harm_difference"] = max(
                        peaks["max_abs_emitted_harm_difference"],
                        float(np.max(abs(c - worst))),
                    )
                    audited_q[arm] = joint
                    audited_m[arm] = m
                    if t >= WARM:
                        extra[clock, t, arm] = w, c, delta, worst
                if t >= WARM:
                    combined["permanent", clock][t] = (
                        native | audited_q,
                        scalars | audited_m,
                    )
        assert next(rd, None) is None and next(fp, None) is None
    return combined, extra, dict(counts=counters, peak=peaks)


def risk_order(q, p, stamps, keys):
    # Resolve exact ties using the allocator's registered binary64 price and A-field digest.
    # The independent rational/log cost above also verifies every value numerically.
    signed = p - q
    zero = np.log1p(-q) - np.log1p(-p)
    one = np.log(q) - np.log(p)
    near = abs(signed) <= 0.5 * (1 - p)
    zero[near] = np.log1p(signed[near] / (1 - p[near]))
    near = abs(signed) <= 0.5 * p
    one[near] = np.log1p(-signed[near] / p[near])
    issue = np.maximum(zero, one)
    return sorted(
        range(len(stamps)), key=lambda i: (-issue[i], keys[i][0], stamps[i])
    ), issue


def budget_tables(name, site, assessment, combined, extra):
    directory = HERE / name
    stats = Counter()
    accum = defaultdict(Counter)
    names = ("same_set_budgets", "exposure", "issue_risk")
    with ExitStack() as stack:
        tables = {
            k: prev.r20.table_reader(stack, directory, k + ".csv.gz") for k in names
        }
        for clock in CLOCKS:
            for t, block in enumerate(assessment[WARM:], WARM):
                jq, ms = combined["permanent", clock][t]
                q, g = ms["bank"], ms["domain_direct"]
                y = block.y[:, 0]
                n = len(y)
                kp = max(1, n // 10)
                ks = n // 10
                st = [z.isoformat() for z in block.dates]
                keys = v.datekeys(site.peers, st)
                audit = np.array([day(site, d) for d in block.dates])
                diff = g != q
                base = dict(
                    all_intended=np.ones(n, bool),
                    all_known=y >= 0,
                    audit_intended=audit,
                    audit_valid=audit & (y >= 0),
                    audit_busy=audit & (y == 1),
                    audit_quiet=audit & (y == 0),
                    all_busy=y == 1,
                    all_quiet=y == 0,
                    non_audit_valid=~audit & (y >= 0),
                )
                sets = dict(base)
                for a in ALL_ARMS:
                    for k in prev.DESIGNS:
                        slots, _, _, _ = v.plan(k, jq[a], ms[a], st, keys)
                        sets["schedule/" + k + "/" + a] = slots >= 0
                for a, b in [ARMS[:2], ARMS[2:], *((a, "bank") for a in ARMS)]:
                    for k in prev.DESIGNS:
                        l, r = (sets[f"schedule/{k}/{arm}"] for arm in (a, b))
                        for cut, mask in [
                            ("union", l | r),
                            ("shared", l & r),
                            ("first_only", l & ~r),
                            ("second_only", r & ~l),
                        ]:
                            sets[f"{cut}/{k}/{a}_vs_{b}"] = mask
                for arm in ARMS:
                    w, c, deltas, worst = extra[clock, t, arm]
                    p = ms[arm]
                    o, actual = risk_order(q, p, st, keys)
                    top = o[:kp]
                    pick = np.zeros(n, bool)
                    pick[top] = True
                    common = dict(
                        site=name,
                        clock=clock,
                        block=t,
                        month=st[0][:7],
                        arm=arm,
                        intended_hours=n,
                        K_protection=kp,
                        K_shifts=ks,
                    )
                    chk = next(tables["issue_risk"])
                    number_fields(chk, common)
                    number_fields(
                        chk,
                        dict(
                            max_case_nats=max(worst),
                            top_K_nats=fsum(worst[top]),
                            K_times_e_nats=kp * EPS,
                            max_reported_cost_discrepancy=float(
                                np.max(abs(c - actual))
                            ),
                            top_K_rows_sha256=hashlib.sha256(
                                np.asarray(top, ">u4").tobytes()
                            ).hexdigest(),
                        ),
                        2e-12,
                    )
                    allsets = sets | {"top_K_worst_emitted": pick}
                    consumed = set()
                    for _ in allsets:
                        row = next(tables["same_set_budgets"])
                        label = row["subset"]
                        assert label not in consumed
                        consumed.add(label)
                        select = allsets[label]
                        data = fixed_set_stats(
                            y, select, deltas, worst, worst[o], kp, arm
                        )
                        number_fields(row, common)
                        number_fields(row, data, 3e-11)
                        stats["same_subset_budget_rows"] += 1
                        if label in ("audit_intended", "audit_valid"):
                            dest = accum[(clock, arm, label)]
                            dest.update(
                                issues=1,
                                rows=data["n"],
                                valid=data["valid"],
                                missing=data["missing"],
                                total_worst_nats=data["all_labels_worst_nats"],
                                unknown_subset_max_nats=data["size_only_max_nats"],
                                theoretical_nats=data["e_times_n_nats"],
                                nonempty_below_K=int(data["nonempty_below_K"]),
                                observed_excess_nats=data[
                                    "observed_additive_excess_nats"
                                ],
                                compatible_lower_nats=data[
                                    "compatible_min_excess_nats"
                                ],
                                compatible_upper_nats=data[
                                    "compatible_max_excess_nats"
                                ],
                            )
                    exposure = base | {
                        "all_disagreement": diff,
                        "audit_disagreement": audit & diff,
                        "audit_valid_disagreement": audit & (y >= 0) & diff,
                    }
                    for label, mask in exposure.items():
                        row = next(tables["exposure"])
                        assert row["subset"] == label
                        number_fields(row, common)
                        number_fields(
                            row,
                            exposure_stats(y, mask, q, g, p, w, deltas, worst),
                            5e-11,
                        )
                        stats["exposure_rows"] += 1
                    stats["emitted_root_and_subset_price_rows"] += 1
        assert all(next(rd, None) is None for rd in tables.values())
    rows = [dict(clock=c, arm=a, subset=s, **z) for (c, a, s), z in accum.items()]
    return dict(counts=stats, issue_specific_audit_budget_sums=rows)


def check_file_map(base, entries):
    for key, value in entries.items():
        assert digest(base / key) == value, (base, key)
    return len(entries)


def isolation(report, site, action, allowed):
    check_values(
        report,
        scenario=site,
        action=action,
        unexpected_denials=[],
        isolated_interpreter=True,
    )
    assert set(report["denied_data_probes"]) == {
        "assessment.csv.gz",
        "counter_raw.csv.gz",
        "day_mask.csv",
        "historical_outcomes.json",
        "alternate_scenario_feedback.csv.gz",
    }
    declared = set(report["allowed_project_inputs"])
    opened = set(report["opened_project_inputs"])
    assert {x for x in declared if not x.endswith(".py")} == set(allowed)
    assert opened <= declared and set(allowed) <= opened
    return dict(
        inputs=sorted(declared),
        observed=sorted(opened),
        denied=sorted(report["denied_data_probes"]),
    )


def projection_hash(native):
    fields = (
        "scenario",
        "clock",
        "phase",
        "block",
        "month",
        "issue_time",
        "timestamp",
        "cell",
    )
    mapped = (*fields, "m_bank", "m_domain_direct", *("p_bank_" + s for s in CODES))
    buf = io.BytesIO()
    with (
        gzip.open(native / "panels.csv.gz", "rt", newline="") as f,
        gzip.GzipFile(
            fileobj=buf, mode="wb", mtime=0, compresslevel=3, filename=""
        ) as gz,
        io.TextIOWrapper(gz, newline="", encoding="utf-8") as w,
    ):
        reader = csv.DictReader(f)
        writer = csv.writer(w, lineterminator="\n")
        writer.writerow((*fields, "q", "g", *("b_" + s for s in CODES)))
        for row in reader:
            writer.writerow(row[k] for k in mapped)
    return hashlib.sha256(buf.getvalue()).hexdigest()


def commitments_and_costs(name, assessment, combined, *, clean=True):
    root = HERE / name
    fresh = name == "broadway_2019"
    nd = root / "native" if fresh else PRIOR / COHORTS[name][0]
    native = read(nd / "execution_receipt.json")
    work = read(nd / "work.json")["clocks"]
    cost = read(nd / "standalone_costs.json")
    first = read(root / "transform_receipt.json")
    incremental = read(root / "incremental_costs.json")
    parts = read(root / "transform_costs.json")
    n = sum(len(b.y) for b in assessment[WARM:])
    alln = sum(len(b.y) for b in assessment)
    check_values(
        first,
        status="passed",
        site=name,
        issues=96,
        arm_issues=384,
        protocol_lock_sha256=digest(HERE / "protocol_lock.json"),
        implementation_lock_sha256=digest(HERE / "transform_lock.json"),
        native_panel_sha256=digest(nd / "panels.csv.gz"),
        native_commitments_sha256=digest(nd / "commitments.jsonl.gz"),
        native_receipt_sha256=digest(nd / "execution_receipt.json"),
        projected_inputs_sha256=projection_hash(nd),
    )
    nf = check_file_map(nd, native["sha256"])
    check_file_map(root, first["sha256"])
    assert datetime.fromisoformat(native["finished_utc"]) <= datetime.fromisoformat(
        first["started_utc"]
    )
    assert cost["execution_receipt_sha256"] == digest(nd / "execution_receipt.json")
    check_values(
        parts,
        site=name,
        native_cost_sha256=digest(nd / "standalone_costs.json"),
        incremental_cost_sha256=digest(root / "incremental_costs.json"),
    )
    assert incremental["transform_receipt_sha256"] == digest(
        root / "transform_receipt.json"
    )
    iso = {
        "transform": isolation(
            read(root / "transform_boundary.json"),
            name,
            "transform_issue",
            {"issue_inputs.csv.gz"},
        ),
        "incremental": isolation(
            incremental["boundary"],
            name,
            "transform_price",
            {"issue_inputs.csv.gz", "expectations.json"},
        ),
    }
    if fresh:
        check_values(
            native,
            site=name,
            status="passed",
            native_lock_sha256=digest(HERE / "native_lock.json"),
            intended_warm_hours=alln - n,
            intended_scored_hours=n,
        )
        iso["native"] = isolation(
            read(nd / "boundary.json"), name, "issue", {"site_inputs/feedback.csv.gz"}
        )
        iso["native_price"] = isolation(
            cost["boundary"],
            name,
            "price",
            {"site_inputs/feedback.csv.gz", "expectations.json"},
        )
    checks = Counter()

    def trace(z):
        assert (
            0
            <= z["temporary_above_endpoints_bytes"]
            <= z["over_entry_bytes"]
            <= z["total_traced_bytes"]
        )

    def passes(z, expected):
        for col in ("passes_ns", "passes_cpu_ns"):
            assert len(z[col]) == 3
            for p in z[col]:
                assert set(p) - {"standalone"} == expected
                total = Counter()
                for label in expected:
                    total.update(p[label])
                assert total == p["standalone"] and all(
                    x > 0 for elem in p.values() for x in elem.values()
                )
                checks["standalone_component_pass_arithmetic"] += 1
        trace(z["trace"])

    ops = {
        "issue": ("cut_issue", "scored_issue"),
        "release": ("scored_release", "terminal_release"),
    }

    def per_hour(seq, section, stages):
        return statistics.median(
            sum(record.get(section, {}).get(k, 0) for k in stages) for record in seq
        ) / (1000 * n)

    for c in CLOCKS:
        live = work[c]
        assert set(cost["clocks"][c]) == set(prev.COMPETITORS)
        for a, z in cost["clocks"][c].items():
            comps = {"calendar"}
            if a in prev.ARMS:
                comps.add("bank")
            if a in prev.ARMS[:-1]:
                comps.add("residual")
            if a in live["native"]:
                comps.add("native")
            passes(z, comps)
            check_values(
                z,
                calendar_peak_numeric_bytes=live["calendars"].get(
                    a, live["calendars"]["base"]
                )["peak_numeric_bytes"],
                head_peak_numeric_bytes=live["shared_bank"]["bank"][
                    "peak_state_array_bytes"
                ]
                if a in prev.ARMS
                else live["native"].get(a, {}).get("peak_state_array_bytes", 0),
                residual_peak_numeric_bytes=live["arms"]
                .get(a, {})
                .get("peak_state_array_bytes", 0),
            )
            for comp, stages in z["medians"].items():
                assert all(
                    v == statistics.median(p[comp][s] for p in z["passes_ns"])
                    for s, v in stages.items()
                )
            for prefix, section in [
                ("median_scored", "standalone"),
                ("incremental", "residual"),
            ]:
                for op, ph in ops.items():
                    assert z[f"{prefix}_{op}_us_per_hour"] == per_hour(
                        z["passes_ns"], section, ph
                    )
            checks["native_complete_policy_and_clock_prices"] += 1
        underlying = cost["clocks"][c][GROW]
        for a in ARMS:
            inc = incremental["clocks"][c][a]
            for phase, nrows in [("warm", alln - n), ("scored", n)]:
                d = inc[phase]
                check_values(d, rows=nrows, issues=24)
                for typ, measure in [
                    ("wall_ns", "median_us_per_hour"),
                    ("cpu_ns", "median_cpu_us_per_hour"),
                ]:
                    assert (
                        len(d[typ]) == 3
                        and min(d[typ]) > 0
                        and math.isclose(
                            d[measure],
                            statistics.median(d[typ]) / (1000 * nrows),
                            rel_tol=3e-16,
                            abs_tol=0.0,
                        )
                    )
                assert d["peak_traced_bytes"] > 0
                checks["incremental_policy_phase_clock_prices"] += 1
            d = inc["scored"]
            z = parts["clocks"][c][a]
            check_values(
                z,
                incremental_us_per_hour=d["median_us_per_hour"],
                native_standalone_issue_us_per_hour=underlying[
                    "median_scored_issue_us_per_hour"
                ],
                component_sum_issue_us_per_hour=underlying[
                    "median_scored_issue_us_per_hour"
                ]
                + d["median_us_per_hour"],
                native_standalone_release_us_per_hour=underlying[
                    "median_scored_release_us_per_hour"
                ],
                incremental_peak_traced_bytes=d["peak_traced_bytes"],
                native_traced_peak_bytes=underlying["trace"]["total_traced_bytes"],
                peak_traced_sum_upper_estimate_bytes=d["peak_traced_bytes"]
                + underlying["trace"]["total_traced_bytes"],
                transform_state_between_issues_bytes=0,
                native_calendar_peak_numeric_bytes=underlying[
                    "calendar_peak_numeric_bytes"
                ],
                native_bank_peak_numeric_bytes=underlying["head_peak_numeric_bytes"],
                native_residual_peak_numeric_bytes=underlying[
                    "residual_peak_numeric_bytes"
                ],
            )
    if fresh:
        full = read(root / "full_standalone.json")
        iso["end_to_end"] = isolation(
            full["boundary"],
            name,
            "four_standalone_protection_prices",
            {"site_inputs/feedback.csv.gz", "expectations.json"},
        )
        check_file_map(root, full["original_sha256"])
        check_values(
            full,
            site=name,
            issued_rows_per_clock=alln,
            intended_scored_hours=n,
            math_thread_limit=1,
            native_lock_sha256=digest(HERE / "native_lock.json"),
            transform_lock_sha256=digest(HERE / "transform_lock.json"),
            shared_model_lock_sha256=digest(HERE.parent / "prototype/model_lock.json"),
            pricing_implementation_sha256=digest(HERE / "full_prices_lock.json"),
        )
        with gzip.open(root / "transform_issues.jsonl.gz", "rt") as f:
            original = {
                (r["clock"], r["arm"], r["block"]): r for r in map(json.loads, f)
            }
        for c in CLOCKS:
            live = work[c]
            base = live["calendars"]["base"]
            head = live["arms"][GROW]
            bank = live["shared_bank"]
            terminal = dict(
                calendars={"base": base}, native={}, arms={GROW: head}, shared_bank=bank
            )
            assert full["terminal_work"][c] == terminal
            for a in ARMS:
                z = full["clocks"][c][a]
                passes(z, {"calendar", "bank", "residual"})
                for k, col in [("cpu", "passes_cpu_ns"), ("wall", "passes_ns")]:
                    for op, ph in ops.items():
                        assert z[f"{k}_{op}_us_per_hour"] == per_hour(
                            z[col], "standalone", ph
                        )
                assert (
                    z["native_work_sha256"]
                    == hashlib.sha256(
                        json.dumps(
                            terminal, sort_keys=True, separators=(",", ":")
                        ).encode()
                    ).hexdigest()
                )
                peaks = z["numeric_peaks"]
                check_values(
                    peaks,
                    calendar=base["peak_numeric_bytes"],
                    residual=head["peak_state_array_bytes"],
                    residual_with_certificate=head["peak_state_with_certificate_bytes"],
                    bank=bank["bank"]["peak_state_array_bytes"],
                    transformed_retained_between_issues=0,
                )
                assert z["native_component_peak_sum_bytes"] == sum(
                    peaks[key] for key in ("calendar", "bank", "residual")
                )
                assert (
                    len(z["verified_issues"]) == 48
                    and z["verified_issued_rows"] == alln
                )
                signs = Counter()
                for t, r in enumerate(z["verified_issues"]):
                    src = original[c, a, t]
                    check_values(
                        r,
                        issue=t,
                        rows=src["N"],
                        work=src["work"],
                        order_sha256=src["order_sha256"],
                        protected_sha256=src["sha256"],
                    )
                    if t < WARM:
                        expected = dict(
                            direction_up=0, direction_down=0, unchanged=src["N"]
                        )
                    else:
                        scalars = combined["permanent", c][t][1]
                        d = scalars[a] - scalars["bank"]
                        expected = dict(
                            direction_up=int((d > 0).sum()),
                            direction_down=int((d < 0).sum()),
                            unchanged=int((d == 0).sum()),
                        )
                        signs.update(expected)
                    check_values(r, **expected)
                    checks["full_price_verified_forecasts"] += 1
                assert signs == z["scored_sign_counts"] and z[
                    "transform_peak_output_bytes"
                ] == max(
                    row["work"]["returned_array_bytes"] for row in z["verified_issues"]
                )
    result = dict(
        work=checks,
        isolation=iso,
        input_projection_sha256=first["projected_inputs_sha256"],
        native_artifact_hashes_checked=nf,
        transform_receipt_sha256=digest(root / "transform_receipt.json"),
        native_receipt_sha256=digest(nd / "execution_receipt.json"),
        results_sha256=digest(root / "results.json"),
    )
    if clean:
        rep = read(root / "reproduction.json")
        check_values(
            rep,
            site=name,
            status="passed",
            verified=True,
            original_transform_receipt_sha256=digest(root / "transform_receipt.json"),
            repriced_native_policy_clock_cases=36 if fresh else 0,
            repriced_live_wrapper_clock_cases=8 if fresh else 0,
        )
        files = set(first["sha256"]) | {
            "results.json",
            "score_groups.json.gz",
            "schedules.csv.gz",
            "schedule_ties.csv.gz",
            "bounds_witness.csv.gz",
            "same_set_budgets.csv.gz",
            "exposure.csv.gz",
            "issue_risk.csv.gz",
        }
        if fresh:
            files.update("native/" + f for f in native["deterministic"])
        assert set(rep["sha256"]) == files and rep[
            "byte_identical_files"
        ] == check_file_map(root, rep["sha256"])
        assert all(
            rec["incremental_us_per_hour"] > 0
            and rec["component_sum_issue_us_per_hour"] > 0
            for rows in rep["repriced_incremental"].values()
            for rec in rows.values()
        )
        result.update(
            clean_reproduction_sha256=digest(root / "reproduction.json"),
            byte_identical_files=len(files),
        )
    return result


def seals():
    locks = {}
    for file in (
        "protocol_lock.json",
        "native_lock.json",
        "transform_lock.json",
        "outcomes_lock.json",
        "full_prices_lock.json",
        "../prototype/model_lock.json",
        "source/source_lock.json",
        "source/implementation_lock.json",
    ):
        rec = read(HERE / file)
        n = check_file_map(
            HERE.parents[1] if file == "outcomes_lock.json" else ROOT, rec["sha256"]
        )
        if "original_input_sha256" in rec:
            n += check_file_map(ROOT, rec["original_input_sha256"])
        locks[file] = dict(sha256=digest(HERE / file), bound_inputs=n)
    raw = read(HERE / "source/broadway/source_receipt.json")
    chronology = [
        ("source/source_lock.json", "sealed_utc"),
        ("protocol_lock.json", "locked_utc"),
        ("source/broadway/source_receipt.json", "request_start_utc"),
        ("source/broadway/source_receipt.json", "preserved_utc"),
        ("source/implementation_lock.json", "published_utc"),
        ("native_lock.json", "locked_utc"),
        ("broadway_2019/native/execution_receipt.json", "started_utc"),
        ("broadway_2019/native/execution_receipt.json", "finished_utc"),
    ]
    instants = [
        datetime.fromisoformat(read(HERE / file)[field]) for file, field in chronology
    ]
    assert instants == sorted(instants)
    assert (
        digest(PRIOR / "execution_files.zip")
        == read(HERE / "native_lock.json")["r25_package_sha256"]
    )
    assert (
        digest(HERE / "source/broadway/feedback.csv.gz")
        == read(HERE / "native_lock.json")["feedback_sha256"]
    )
    assert (
        digest(HERE / "source/census.json")
        == read(HERE / "source/implementation_lock.json")["census_sha256"]
    )
    for site in COHORTS:
        r = read(HERE / site / "transform_receipt.json")
        assert datetime.fromisoformat(
            read(HERE / "transform_lock.json")["locked_utc"]
        ) < datetime.fromisoformat(r["started_utc"])
    census = read(HERE / "source/census.json")
    check_values(
        census,
        transfer_manifest_sha256=digest(HERE / "source/transfers.json"),
        source_verification_sha256=digest(HERE / "source/source_verification.json"),
        joint_protocol_sha256=digest(HERE / "protocol_lock.json"),
        source_lock_sha256=digest(HERE / "source/source_lock.json"),
    )
    n = 0
    for rec in read(HERE / "source/transfers.json").values():
        for f in [
            rec["raw_archive"],
            *rec["source"].values(),
            *rec["model_and_evaluation"].values(),
        ]:
            assert digest(ROOT / f["path"]) == f["sha256"]
            n += 1
    return dict(
        locks=locks,
        transfer_pin_checks=n,
        initial_target_request=raw["request_start_utc"],
        census_sha256=digest(HERE / "source/census.json"),
    )


def reported_bounds(name, site, assessment, combined):
    directory = HERE / name
    stats = Counter()
    blocks = assessment[WARM:]
    y = np.concatenate([b.y[:, 0] for b in blocks])
    stamps = [dt for b in blocks for dt in b.dates]
    months = np.asarray([s.isoformat()[:7] for s in stamps])
    held = np.asarray([day(site, dt) for dt in stamps])
    cache = {
        (clock, a): np.concatenate(
            [combined["permanent", clock][t][1][a] for t in range(WARM, 2 * WARM)]
        )
        for clock in CLOCKS
        for a in ALL_ARMS
    }
    groups = {
        p: np.ones(len(y), bool) if p == "all" else np.char.startswith(months, p)
        for p in ("all", *set(months), *{m[:4] for m in months})
    }
    groups = {
        (p, k): mask & sel
        for p, mask in groups.items()
        for k, sel in [
            ("all", np.ones(len(y), bool)),
            ("withheld", held),
            ("nonwithheld", ~held),
        ]
    }
    seen = set()
    with gzip.open(directory / "absolute_class_bounds.csv.gz", "rt") as f:
        for rec in csv.DictReader(f):
            c, p, a, k, label = (
                rec[x] for x in ("clock", "period", "arm", "sample", "label")
            )
            key = (c, p, a, k, label)
            assert key not in seen
            seen.add(key)
            mask = groups[p, k]
            busy = label == "busy"
            assert busy or label == "quiet"
            losses = -np.log(cache[c, a]) if busy else -np.log1p(-cache[c, a])
            known = mask & (y == int(busy))
            unknown = mask & (y < 0)
            sub = fsum(losses[known])
            extra = fsum(losses[unknown])
            number_fields(
                rec,
                dict(
                    observed_class_count=int(known.sum()),
                    unknown_A=int(unknown.sum()),
                    observed_class_nats=sub if np.any(known) else None,
                    additive_nats=sub,
                    lower_full_class_nats=sub,
                    upper_full_class_nats=sub + extra,
                ),
                2e-10,
            )
            stats["sharp_absolute_class_bounds"] += 1
    assert len(seen) == len(CLOCKS) * len(ALL_ARMS) * 2 * len(groups)
    budget_groups = defaultdict(list)
    with gzip.open(directory / "same_set_budgets.csv.gz", "rt") as f:
        for row in csv.DictReader(f):
            for period in ("all", row["month"][:4]):
                budget_groups[row["clock"], period, row["arm"], row["subset"]].append(
                    row
                )
    with gzip.open(directory / "budget_totals.csv.gz", "rt") as f:
        for row in csv.DictReader(f):
            records = budget_groups.pop(
                tuple(row[k] for k in ("clock", "period", "arm", "subset"))
            )
            assert len(records) == (24 if row["period"] == "all" else 12)
            sums = {
                k: sum(int(r[k]) for r in records)
                for k in ("n", "valid", "missing", "busy", "quiet")
            }
            sums.update(
                {
                    k: fsum(float(r[k]) for r in records)
                    for k in (
                        "observed_additive_excess_nats",
                        "compatible_min_excess_nats",
                        "compatible_max_excess_nats",
                        "all_labels_worst_nats",
                        "size_only_max_nats",
                        "e_times_n_nats",
                    )
                }
            )
            sums.update(
                empty_months=sum(r["n"] == "0" for r in records),
                nonempty_below_K_months=sum(
                    r["nonempty_below_K"] == "True" for r in records
                ),
                observed_excess_nats=sums["observed_additive_excess_nats"]
                if sums["valid"]
                else None,
            )
            number_fields(row, sums)
            stats["annual_and_full_subset_budget_totals"] += 1
    assert not budget_groups
    return stats


def verify_site(name):
    site, assess, fb, source, original, historical = source_and_controls(name)
    v.configure(site)
    combined, extra, issuance = transform_panels(name, site, assess, original)
    budgets = budget_tables(name, site, assess, combined, extra)
    scores = field_outcomes(name, site, HERE / name, assess, combined)
    return dict(
        source=source,
        native=historical,
        issuance=issuance,
        budgets=budgets,
        outcomes=scores,
        reported_bounds=reported_bounds(name, site, assess, combined),
        custody=commitments_and_costs(name, assess, combined),
    )


def verify():
    from concurrent.futures import ProcessPoolExecutor

    initial = seals()
    with ProcessPoolExecutor(max_workers=len(COHORTS)) as pool:
        sites = dict(zip(COHORTS, pool.map(verify_site, COHORTS), strict=True))
    root = read(HERE / "reproduction.json")
    assert root["verified"] and set(root["sites"]) == set(COHORTS)
    expected_exports = {
        "policy_scores.csv.gz",
        "paired_gains.csv.gz",
        "primary_by_period.csv",
        "shift_comparisons.csv.gz",
        "absolute_class_bounds.csv.gz",
        "budget_totals.csv.gz",
    }
    assert root["separately_rebuilt_exports"] == len(sites) * len(expected_exports)
    assert root["summarizer_sha256"] == digest(HERE / "summarize_replays.py") and root[
        "cohort_replay_sha256"
    ] == digest(HERE / "reproduce.py")
    for name, rec in sites.items():
        exports = root["sites"][name]["separately_rebuilt_exports"]
        assert set(exports) == expected_exports
        check_file_map(HERE / name, exports)
        check_values(
            root["sites"][name],
            receipt_sha256=rec["custody"]["clean_reproduction_sha256"],
            byte_identical_artifacts=rec["custody"]["byte_identical_files"],
        )
    assert root["byte_identical_artifacts"] == sum(
        r["custody"]["byte_identical_files"] for r in sites.values()
    )
    return dict(
        verified=True,
        verifier_sha256=digest(__file__),
        prior_independent_verifier_sha256=digest(PRIOR / "verify.py"),
        reproduction_sha256=digest(HERE / "reproduction.json"),
        numeric_tolerances=dict(
            emitted_marginal_and_weight="exact binary64",
            adjacent_common_root="exact rational product",
            identical_joint="bitwise",
            changed_joint="bitwise smaller-branch lift, also checked against direct four-state formula at rtol 8e-15 and atol 2e-16",
            emitted_harm="rtol 4e-14, atol 8e-16",
            subset_cash_totals_absolute_nats=3e-11,
            exposure_absolute_nats=5e-11,
            ranking_membership_and_attainable_states="exact",
        ),
        scope="Fresh labels and source transport, forecast-only projections, every protected original, transferred Round 25 forecast commitments, every cohort-specific score and schedule. Prices verify measured passes, phase medians, traced and array records, and separate clean-replay commitments.",
        fixtures=fixtures(),
        registration=initial,
        sites=sites,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--fixtures",
        action="store_true",
        help="Run exhaustive fabricated checks without opening study archives",
    )
    ap.add_argument(
        "--output",
        type=Path,
        help="Write JSON to this path. The default prints it to stdout.",
    )
    args = ap.parse_args()
    results = fixtures() if args.fixtures else verify()
    doc = json.dumps(results, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(doc)
    else:
        print(doc, end="")
