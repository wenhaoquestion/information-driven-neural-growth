"""Independent reachable-domain, first-due forecast, source and shift verification for Round 25."""

import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack
import csv
import io
from urllib.parse import parse_qs, urlparse
from datetime import datetime, timedelta, timezone
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import statistics
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PREV = HERE.parents[1] / "round_24/evaluation/verify.py"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


assert (
    digest(PREV) == "126655390247070e4a910a2b3cf5f4d2c0968d6c3713270565115065faf26590"
)
spec = importlib.util.spec_from_file_location("r25_independent24", PREV)
p = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = p
spec.loader.exec_module(p)
v = p.v
r12, r19, r20 = v.r12, v.r19, v.r20
read, check_values, close, subset = v.read, v.check_values, v.close, v.subset
WARM = SCORE = 24
CLOCKS = v.CLOCKS
SCENARIOS = v.SCENARIOS
CODES = p.CODES
DESIGNS = p.DESIGNS
fsum = math.fsum
GATED = ("domain_direct", "direct", "domain_staged", "staged", "global")
FIXED = ("domain_fixed_pair", "fixed_pair", "band", "fixed_stump")
DOMAIN_ARMS = ("domain_direct", "domain_staged", "domain_fixed_pair", "band")
ARMS = (
    "domain_direct",
    "direct",
    "domain_staged",
    "staged",
    "domain_fixed_pair",
    "fixed_pair",
    "band",
    "fixed_stump",
    "global",
    "bank",
)
COMPETITORS = (
    *ARMS,
    "guarded",
    "unguarded",
    "root",
    "immediate",
    "base",
    "pooled",
    "month",
    "rolling",
)
SITES = {
    "broadway": v.Site(
        "broadway",
        "j4vh-b42a",
        2015,
        ("date", "broadway_cycle_track_north_of_e_union_st_total", "nb", "sb"),
    ),
    "fremont": v.SITES["fremont"],
}
binloss, U20, U10 = p.binloss, p.U20, p.U10
ZERO = p.ZERO
harray = p.harray
make_state = p.make_state


def day(site, stamp):
    salt = "R25-A" if site.name == "broadway" else "R23-A"
    return (
        hashlib.sha256(
            f"{salt}|{site.resource}|{stamp.date().isoformat()}".encode()
        ).digest()[0]
        < 64
    )


def calendar_domain():
    return np.array(
        [
            [*(int(h >= j) for j in range(1, 24)), *(int(kind == k) for k in range(3))]
            for h in range(24)
            for kind in range(3)
        ],
        np.int8,
    )


class Grammar:
    def __init__(self, rows, bands):
        rows = np.asarray(rows)
        if rows.ndim != 2 or not np.isin(rows, [0, 1]).all():
            raise ValueError("Expected complete physical binary rows")
        self.rows = np.ascontiguousarray(rows, dtype=np.int8)
        self.width = self.rows.shape[1]
        self.bitvals = np.uint64(1) << np.arange(self.width, dtype=np.uint64)
        self.allowed = set(self.rows.astype(np.uint64) @ self.bitvals)
        if len(self.allowed) != len(self.rows):
            raise ValueError("Duplicate physical vectors")
        self.axes = [
            (),
            *((j,) for j in range(self.width)),
            *itertools.combinations(range(self.width), 2),
        ]
        self.bands = tuple(bands)
        self.projections = {}
        self.partitions = {}
        for axis in self.axes:
            cells = p.assignments(self.rows, axis)
            reach = tuple(map(int, np.unique(cells)))
            self.projections[axis] = reach
            # Exact equivalence relation on physical vectors, independent of output-cell names.
            codes = {}
            self.partitions[axis] = tuple(
                codes.setdefault(int(cell), len(codes)) for cell in cells
            )

    def verify_rows(self, x):
        x = np.asarray(x)
        if (
            x.ndim != 2
            or x.shape[1] != self.width
            or not np.isin(x, [0, 1]).all()
            or any(b not in self.allowed for b in x.astype(np.uint64) @ self.bitvals)
        ):
            raise ValueError(
                "Calendar vector falls outside the declared complete domain"
            )

    def choices(self, arm, state):
        axis = state[0]
        if arm == "band":
            return list(self.bands)
        if arm in ("fixed_pair", "domain_fixed_pair"):
            return [k for k in self.axes if len(k) == 2]
        if arm == "fixed_stump":
            return [k for k in self.axes if len(k) == 1]
        if arm == "global" or len(axis) == 2:
            return []
        return [
            k
            for k in self.axes
            if set(axis) < set(k)
            and (len(k) == len(axis) + 1 or (arm.endswith("direct") and not axis))
        ]

    def eligibility(self, axis, counts, arm):
        required = (
            self.projections[axis]
            if arm in DOMAIN_ARMS
            else tuple(range(2 ** len(axis)))
        )
        minimum = 3 if len(axis) == 2 else 2 if len(axis) == 1 else 1
        return len(required) >= minimum and all(counts[i] >= 8 for i in required)

    def nominate(self, fits, state, arm):
        options = self.choices(arm, state)
        valid = [fits[k] for k in options if self.eligibility(k, fits[k].count, arm)]

        def key(z):
            k = z.state[0]
            return (
                z.nats,
                len(self.projections[k]) if arm in DOMAIN_ARMS else 2 ** len(k),
                k,
            )

        best = min(valid, key=key, default=None)
        result = dict(I=state, R=fits[state[0]].state)
        if best:
            result["T"] = best.state
            if arm.endswith("direct") and not state[0] and len(best.state[0]) == 2:
                for i, k in enumerate(best.state[0]):
                    result["S" + str(i)] = fits[(k,)].state
        return result, dict(
            scanned=len(options),
            eligible=len(valid),
            invalid=len(options) - len(valid),
            raw_partitions=len({self.partitions[k] for k in options}),
            eligible_partitions=len({self.partitions[z.state[0]] for z in valid}),
        )

    def catalogue(self):
        pairs = [k for k in self.axes if len(k) == 2]
        hist = Counter(map(lambda k: len(self.projections[k]), pairs))
        aliases = defaultdict(list)
        for pair in pairs:
            aliases[self.partitions[pair]].append(pair)
        return dict(
            physical_rows=len(self.rows),
            width=self.width,
            pair_count=len(pairs),
            reachable_cell_counts=dict(hist),
            band_pairs=len(self.bands),
            distinct_pair_partitions=len(aliases),
            alias_groups=[group for group in aliases.values() if len(group) > 1],
        )


PUBLIC = Grammar(calendar_domain(), itertools.combinations(range(23), 2))


def replay(blocks, gap, grammar=PUBLIC, cut=WARM):
    """Independently dispatch from one exact fit catalogue per opening."""
    for b in blocks:
        grammar.verify_rows(b.x)
    states = dict.fromkeys(ARMS, ZERO)
    forecasts = []
    openings = []
    closes = []
    trial = None
    for at in range(len(blocks) + gap):
        last = at - gap
        terminal = at >= len(blocks)
        if trial is not None and last in trial["pending"]:
            yy = blocks[last].y
            roles = trial["pending"][last]
            trial["used"].append(last)
            for a in GATED:
                for role, pred in roles[a].items():
                    trial["losses"][a][role].append(fsum(p.binloss(pred, yy)))
            full = len(trial["used"]) == 4
            if full or terminal and last == len(blocks) - 1:
                for a in GATED:
                    losses = {
                        role: fsum(values)
                        for role, values in trial["losses"][a].items()
                    }
                    chosen = p.decide(losses) if full else None
                    new = trial["roles"][a][chosen] if full else states[a]
                    closes.append(
                        dict(
                            arm=a,
                            origin=trial["origin"],
                            last=last,
                            terminal=terminal,
                            choice=chosen,
                            effective=at if full and not terminal else None,
                            n=sum(int(np.sum(blocks[t].y >= 0)) for t in trial["used"]),
                            used=tuple(trial["used"]),
                            scores=losses,
                            previous=states[a],
                            result=new,
                        )
                    )
                    if not terminal:
                        states[a] = new
                trial = None
        if terminal:
            continue
        if at >= cut and trial is None:
            hist = blocks[max(0, last - 3) : last + 1]
            assert len(hist) == 4
            fits = p.fit(hist)
            roles = {}
            sel = {}
            for a in ARMS[:-1]:
                roles[a], sel[a] = grammar.nominate(fits, states[a], a)
                if a in FIXED:
                    states[a] = roles[a].get("T", fits[()].state)
            trial = dict(
                origin=at,
                pending={},
                used=[],
                roles={a: roles[a] for a in GATED},
                losses={a: {k: [] for k in roles[a]} for a in GATED},
            )
            openings.append(
                dict(
                    t=at,
                    history=[h.index for h in hist],
                    fits=fits,
                    roles=roles,
                    selection=sel,
                )
            )
        b = blocks[at]
        stage = {}
        issued = {a: p.forecast(b, z) for a, z in states.items()}
        if trial and at < trial["origin"] + 4:
            stage = {
                a: {r: p.forecast(b, z) for r, z in rz.items()}
                for a, rz in trial["roles"].items()
            }
            trial["pending"][at] = {
                a: {r: v[0] for r, v in rz.items()} for a, rz in stage.items()
            }
        forecasts.append(
            dict(
                t=at,
                due=last,
                states=states.copy(),
                issued=issued,
                stage=stage,
                origin=trial["origin"] if trial else None,
            )
        )
    assert trial is None
    return forecasts, openings, closes


def fixtures():
    cat = PUBLIC.catalogue()
    assert (
        cat["reachable_cell_counts"] == {3: 256, 4: 69}
        and cat["distinct_pair_partitions"] == 323
        and cat["band_pairs"] == 253
    )
    assert cat["alias_groups"] == [[(23, 24), (23, 25), (24, 25)]]
    # 01 is unobservable under this grammar but physically possible under the larger grammar.
    three = np.array(
        [[0, 0, 0], [0, 0, 1], [1, 0, 0], [1, 0, 1], [1, 1, 0], [1, 1, 1]], np.int8
    )
    grammar = Grammar(three, [(0, 1)])
    four = Grammar(np.array(list(itertools.product(range(2), repeat=3))), [(0, 1)])
    rows = []
    for t in range(18):
        x = np.repeat(three, 20, axis=0)
        target = ((x[:, 0] == 1) & (x[:, 1] == 0)).astype(np.int8)
        b = np.full(len(x), 0.5 + (t % 3) * 0.01)
        q = np.c_[0.4 * (1 - b), 0.3 * b, 0.6 * (1 - b), 0.7 * b]
        rows.append(p.Block(t, x, b, q, target))
    f = p.fit(rows[:4])
    ax = (0, 1)
    assert (
        grammar.eligibility(ax, f[ax].count, "domain_direct") and f[ax].state[1][1] == 0
    )
    assert not grammar.eligibility(ax, f[ax].count, "direct") and not four.eligibility(
        ax, f[ax].count, "domain_direct"
    )
    assert grammar.nominate(f, ZERO, "domain_direct")[0]["T"][0] == ax
    for best in (0, 1, 7, 8):
        assert four.eligibility(ax, (30, best, 30, 30), "domain_direct") == (best >= 8)
    for gram, x in [(grammar, [[0, 1, 0]]), (PUBLIC, [[0] * 26])]:
        try:
            gram.verify_rows(x)
        except ValueError:
            pass
        else:
            raise AssertionError("An impossible complete vector was accepted")
    z, op, rev = replay(rows, 2, grammar, cut=6)
    assert (
        z[11]["states"]["domain_direct"][0] == ax
        and z[11]["states"]["direct"][0] != ax
        and z[6]["states"]["band"][0] == ax
    )
    assert all(
        len(r["used"]) <= 4 and not (r["terminal"] and r["effective"] is not None)
        for r in rev
    )
    return dict(
        grammar=cat,
        rare_physically_possible_fourth_cell_rejected_at=[0, 1, 7],
        rare_cell_supported_at=8,
        first_three_band_direct_service=11,
        first_immediate_band_issue=6,
        invalid_full_grammar_vectors_detected=2,
    )


sha = v.sha
r21 = v.r21
ROUND = HERE.parent


def supplied(site, assessed):
    result = []
    for t, b in enumerate(assessed):
        y = b.y.copy()
        if t >= WARM:
            y[:, 1] = -1
            y[[day(site, d) for d in b.dates], 0] = -1
        use = y[:, 0] >= 0
        cnt = np.bincount(b.cells[use].astype(np.int64) * 2 + y[use, 0], minlength=144)
        result.append(
            r21.Block(
                b.mid,
                b.dates,
                b.cells,
                y,
                r19.complete_counts(b.cells, y),
                cnt.reshape(72, 2),
            )
        )
    return result


def source(site):
    store = HERE / "source" / site.name
    receipt = read(store / "source_receipt.json")
    start = datetime(site.start, 1, 1)
    cut = datetime(site.start + 2, 1, 1)
    end = datetime(site.start + 4, 1, 1)
    pinned = receipt
    raw_file = ROOT / pinned["archive"] if pinned["status"] != "unavailable" else None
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
            assert d.tzinfo is None and start <= d < end
            h = d.replace(minute=0, second=0, microsecond=0)
            rawstamp.add(r[0])
            row_count += 1
            if d != h or r[0].partition(".")[2].strip("0"):
                subhour.add(h)
            else:
                data[h].add(tuple(r[1:]))
                seen[h] += 1
        assert row_count == pinned["source_records"] and row_count < 100000
        u = urlparse(receipt["query_url"])
        assert (
            u.hostname in ("cos-data.seattle.gov", "data.seattle.gov")
            and u.path == f"/resource/{site.resource}.csv"
        )
        assert parse_qs(u.query) == {
            "$select": [",".join(site.fields)],
            "$where": [
                f"date >= '{start:%Y-%m-%dT%H:%M:%S}' AND date < '{end:%Y-%m-%dT%H:%M:%S}'"
            ],
            "$order": ["date"],
            "$limit": ["100000"],
        }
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
    transport = Counter(
        raw_rows=row_count,
        distinct_timestamp_tokens=len(rawstamp),
        distinct_wall_hours=len(set(data) | subhour),
        unsupported_wall_hours=len(subhour),
        repeated_wall_hours=sum(seen[k] > 1 for k in set(data) - subhour),
        exact_duplicate_rows=sum(seen[k] - len(data[k]) for k in set(data) - subhour),
        conflicting_wall_hours=sum(len(data[k]) > 1 for k in set(data) - subhour),
    )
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
                if raw_file is None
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
                reason
                or (
                    "accepted"
                    if val is not None
                    else "invalid_channel"
                    if site.name in SITES
                    else "invalid_pedestrian_direction"
                )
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
            salt = "R25-A" if site.name == "broadway" else "R23-A"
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
    tr_keys = {
        "raw_rows": "raw_records",
        "repeated_wall_hours": "native_repeated_wall_hours",
        "exact_duplicate_rows": "exact_duplicate_native_rows",
        "conflicting_wall_hours": "conflicting_native_wall_hours",
    }
    if raw_file:
        assert coverage["transport"] == {
            tr_keys.get(k, k): x for k, x in transport.items()
        }
    nper = 0
    for kind, periods in coverage["periods"].items():
        for k, z in periods.items():
            assert z == {name: published[k][name] for name in z} and not (
                set(published[k]) - set(z)
            )
            nper += 1
    assert nper == len(published)
    census = read(HERE / "source/census.json")["sites"][site.name]
    assert (
        census["fields"] == list(site.fields)
        and census["transport"] == coverage["transport"]
    )
    for file, pin in census["files_sha256"].items():
        assert digest(store / file) == pin
    for kind, periods in census["period_values"].items():
        assert set(periods) == set(coverage["periods"][kind])
        for key, values in periods.items():
            assert values == [published[key][name] for name in census["columns"]]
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
    if site.name == "fremont":
        prior = v.HERE / "source/fremont"
        assert (
            not receipt["new_http_request"]
            and digest(prior / "source_receipt.json")
            == receipt["original_source_receipt_sha256"]
        )
        for f in (
            "coverage.json.gz",
            "feedback.csv.gz",
            "assessment.csv.gz",
            "day_mask.csv",
            "direction_runs.csv.gz",
        ):
            assert digest(prior / f) == digest(store / f)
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
            raw_sha256=pinned.get("raw_response_sha256"),
            warm=stats["warm"],
            target=stats["target"],
            transport=transport,
            held_dates=sum(held.values()),
            tape_sha256=digest(store / "feedback.csv.gz"),
            assessment_sha256=digest(store / "assessment.csv.gz"),
        ),
        stats,
        runs,
    )


plan, payoff, loss_a, datekeys, score_check, calibration = (
    v.plan,
    v.payoff,
    v.loss_a,
    v.datekeys,
    v.score_check,
    v.calibration,
)


def outcomes(site, directory, assessment, original):
    ARMS = COMPETITORS
    SIDE = site.peers
    R = read(directory / "results.json")
    check_values(
        R,
        site=site.name,
        resource_id=site.resource,
        field_ids=list(site.peers),
        census_sha256=digest(HERE / "source/census.json"),
    )
    check_values(
        R,
        arms=list(ARMS),
        original_panel_sha256=digest(directory / "panels.csv.gz"),
        protocol_sha256=digest(HERE / "OUTCOMES_PROTOCOL.md"),
    )
    for name in ("schedule.csv.gz", "schedule_ties.csv.gz", "bounds_witness.csv.gz"):
        assert R[name]["sha256"] == digest(directory / name)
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
                "schedule.csv.gz",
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
                                        scenario=s,
                                        clock=c,
                                        month=mo,
                                        issue_time=stamps[0],
                                        arm=a,
                                        design=design,
                                        rank=str(no),
                                        timestamp=stamps[i],
                                        direction=SIDE[d],
                                        tie_sha256=keys[i][d].hex(),
                                        **{
                                            peer: ""
                                            if b.y[i, j] < 0
                                            else str(b.y[i, j])
                                            for j, peer in enumerate(site.peers)
                                        },
                                        a_audit_date=str(int(hold[st + i])),
                                        feasible_states=labels[st + i],
                                        observed_hit=str(lo) if valid else "",
                                        identified_hit=str(lo) if lo == hi else "",
                                        hit_lower=str(lo),
                                        hit_upper=str(hi),
                                    ),
                                )
                                assert float(row["objective_p"]) == p[i]
                                stats["slots"] += 1
                    st += n
                ac = {k: np.concatenate(v) for k, v in allslots.items()}
                q = {a: np.vstack([path[t][0][a] for t in path]) for a in ARMS}
                m = {a: np.concatenate([path[t][1][a] for t in path]) for a in ARMS}
                stored[s, c] = (q, m, ac)
                loss = (loss_a(m["direct"]) - loss_a(m["domain_direct"]))[
                    :, [0, 1, 0, 1]
                ]
                joint = np.log(q["domain_direct"]) - np.log(q["direct"])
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
                            payoff(ac[k, "domain_direct"], k)
                            - payoff(ac[k, "direct"], k),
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
                        report["all"]["comparisons"]["domain_direct_vs_" + k]["a"][
                            "withheld"
                        ]
                    )
                    for k in ARMS[1:]
                }
        assert all(next(rr, None) is None for rr in (selections, ties, witness))
    price = read(directory / "schedule_costs.json")
    assert price["original_panel_sha256"] == R["original_panel_sha256"]
    for s in SCENARIOS:
        for c in CLOCKS:
            assert set(price["scenarios"][s][c]) == {
                "tie_keys",
                *(a + "/" + d for a in ARMS for d in DESIGNS),
            }
            for rec in price["scenarios"][s][c].values():
                assert (
                    rec["calls"] == SCORE
                    and len(rec["pass_ns"]) == 3
                    and min(rec["pass_ns"]) > 0
                    and statistics.median(rec["pass_ns"]) == rec["median_ns"]
                    and 0 <= rec["temporary_bytes"] <= rec["peak_above_entry"]
                )
                stats["schedule_prices"] += 1
    return dict(counts=stats, a_withheld_gains=prim)


assignments = p.assignments
gain_values = p.gain_values
compare_numeric_dict = p.compare_numeric_dict
stream_hash = p.stream_hash


def inspect_events(site, feedback, blocks, panel, native_runs):
    stat = Counter()
    history = {}
    evidence = {}
    all_meta = {}
    with ExitStack() as stack:
        iss = (
            json.loads(s)
            for s in stack.enter_context(
                gzip.open(HERE / site.name / "issues.jsonl.gz", "rt")
            )
        )
        commits = (
            json.loads(s)
            for s in stack.enter_context(
                gzip.open(HERE / site.name / "commitments.jsonl.gz", "rt")
            )
        )
        bases = csv.DictReader(
            stack.enter_context(gzip.open(HERE / site.name / "bases.csv.gz", "rt"))
        )
        shadows = csv.DictReader(
            stack.enter_context(
                gzip.open(HERE / site.name / "confirmations.csv.gz", "rt")
            )
        )
        for c, gap in CLOCKS.items():
            bs = blocks[c]
            rows, ops, decisions = replay(bs, gap)
            opens = {j["t"]: j for j in ops}
            done = {(r["arm"], r["last"]): r for r in decisions}
            cum = {}
            review_log = []
            scheduled = list(
                itertools.chain.from_iterable(
                    ([("release", t - gap)] if t >= gap else []) + [("issue", t)]
                    for t in range(len(bs))
                )
            ) + [("terminal", t) for t in range(len(bs) - gap, len(bs))]
            for kind, t in scheduled:
                rec = next(iss)
                com = next(commits)
                is_issue = kind == "issue"
                b = bs[t]
                a = feedback[t]
                nr = rows[t]
                known = b.y >= 0
                zero = b.y == 0
                busy = b.y == 1
                full = (a.y >= 0).all(axis=1)
                count = lambda y: int(y.sum())
                check_values(
                    rec, block=t, clock=c, kind="issue" if is_issue else "release"
                )
                check_values(
                    com,
                    block=t,
                    clock=c,
                    kind="issue" if is_issue else "release",
                    rows=len(b.y),
                )
                if is_issue:
                    check_values(
                        rec,
                        month=v.r12.name(a.mid),
                        phase="warm" if t < WARM else "scored",
                    )
                    q, m = panel[c][t]
                    assert set(com["sha256"]) == set(COMPETITORS)
                    for a0 in COMPETITORS:
                        assert com["sha256"][a0] == stream_hash(q[a0], m[a0])
                        stat["original_forecast_commitments"] += 1
                    assert com["features_sha256"] == harray(b.x, "i1")
                    raw = list(itertools.islice(bases, len(a.y)))
                    assert len(raw) == len(a.y)
                    assert all(
                        (x["clock"], x["scenario"], x["block"], x["timestamp"])
                        == (c, "permanent", str(t), stamp.isoformat())
                        for x, stamp in zip(raw, a.dates, strict=True)
                    )
                    aux = np.array([[float(x["q" + k]) for k in CODES] for x in raw])
                    base_m = np.fromiter((float(x["m"]) for x in raw), float)
                    assert np.array_equal(base_m, m["base"]) and com[
                        "original_m_sha256"
                    ] == harray(base_m)
                    assert com["original_q_sha256"] == harray(aux)
                    np.testing.assert_allclose(
                        aux, native_runs[c].months[t].aux[a.cells], rtol=0, atol=3e-15
                    )
                    assert np.array_equal(
                        np.array([float(x["b"]) for x in raw]), m["bank"]
                    )
                    assert np.array_equal(
                        np.array(
                            [[float(x["p_bank_" + k]) for k in CODES] for x in raw]
                        ),
                        q["bank"],
                    )
                    _, checks = v.v.issue_meta(
                        native_runs[c], {"arms": rec["native"]}, t
                    )
                    stat.update(checks)
                    assert set(rec["audit_openings"]) == (
                        {"direct", "staged", "fixed_pair"} if t in opens else set()
                    )
                    for orig_arm, note in rec["audit_openings"].items():
                        certified = "domain_" + orig_arm
                        op = opens[t]
                        prior = op["roles"][orig_arm]["I"]
                        rz, sel = PUBLIC.nominate(op["fits"], prior, certified)
                        comparison = dict(
                            op, roles={certified: rz}, selection={certified: sel}
                        )
                        rankings(note["ranking"], certified, comparison, bs, stat)
                        assert make_state(
                            note["ranking"]["comparison"]["four_cell_state"]
                        ) == op["roles"][orig_arm].get("T")
                        stat["detached_audit_work_fields"] += detached_work(
                            note["work"],
                            certified,
                            op["fits"],
                            rz,
                            [bs[j] for j in op["history"]],
                        )
                        stat["same_incumbent_counterfactual_rankings"] += 1
                    for arm in ARMS:
                        q, p = panel[c][t]
                        ex, exq = nr["issued"][arm]
                        np.testing.assert_allclose(p[arm], ex, rtol=0, atol=5e-14)
                        np.testing.assert_allclose(q[arm], exq, rtol=0, atol=5e-14)
                        assert com["sha256"][arm] == stream_hash(q[arm], p[arm])
                        axis, levels = nr["states"][arm]
                        zero_offset = np.asarray(levels)[assignments(b.x, axis)] == 0
                        assert np.array_equal(
                            p[arm][zero_offset], p["bank"][zero_offset]
                        )
                        stat["exact_zero_offset_marginals"] += int(zero_offset.sum())
                        unchanged = p[arm] == p["bank"]
                        assert np.array_equal(q[arm][unchanged], q["bank"][unchanged])
                        stat["served_marginal_joint_pairs"] += len(b.y)
                        if arm == "bank":
                            continue
                        meta = rec["arms"][arm]
                        assert make_state(meta["state"]) == nr["states"][arm]
                        roles = nr["stage"].get(arm)
                        orig = nr["origin"] if roles else None
                        check_values(
                            meta,
                            review_origin=orig,
                            shadow_index=t - orig + 1 if roles else None,
                            pending_review_block=nr["origin"] if arm in GATED else None,
                        )
                        role_states = (
                            opens[orig]["roles"][arm]
                            if roles
                            else {"I": nr["states"][arm]}
                        )
                        assert {
                            k: make_state(val) for k, val in meta["role_states"].items()
                        } == role_states
                        if t in opens:
                            rankings(meta["ranking"], arm, opens[t], bs, stat)
                        else:
                            assert meta["ranking"] is None
                        for role_name, pr in (roles or {}).items():
                            values = []
                            for stamp in a.dates:
                                row = next(shadows)
                                assert [
                                    row[z]
                                    for z in (
                                        "clock",
                                        "block",
                                        "timestamp",
                                        "arm",
                                        "review_origin",
                                        "role",
                                    )
                                ] == [
                                    c,
                                    str(t),
                                    stamp.isoformat(),
                                    arm,
                                    str(orig),
                                    role_name,
                                ]
                                values.append(float(row["m"]))
                            np.testing.assert_allclose(
                                values, pr[0], rtol=0, atol=5e-14
                            )
                            if role_name == "I":
                                assert np.array_equal(values, p[arm])
                            stat["prospective_marginals"] += len(values)
                else:
                    term = kind == "terminal"
                    check_values(
                        com,
                        terminal=term,
                        feedback_sha256=harray(a.y, "i1"),
                        known_A=count(known),
                        known_B=count(a.y[:, 1] >= 0),
                    )
                    check_values(rec, terminal=term)
                    stat.update(
                        v.v.release_meta(
                            native_runs[c],
                            t,
                            term,
                            rec["native"] | {"bank": rec["bank"]["bank"]},
                        )
                    )
                    for arm, meta in rec["arms"].items():
                        check_values(
                            meta,
                            block_id=t,
                            row_count=len(b.y),
                            known_a_count=count(known),
                            a_zero_count=count(zero),
                            a_one_count=count(busy),
                            complete_count=count(full),
                            terminal=term,
                            feedback_sha256=harray(b.y, "i1"),
                        )
                        scalar, q = nr["issued"][arm]
                        l0, l1 = binloss(scalar, b.y)
                        joint = fsum(-np.log(q[full, a.y[full, 0] + 2 * a.y[full, 1]]))
                        sub = fsum(binloss(scalar[full], b.y[full]))
                        compare_numeric_dict(
                            meta["served_scores"],
                            dict(
                                a_zero_loss=l0,
                                a_one_loss=l1,
                                a_loss=l0 + l1,
                                complete_a_loss=sub,
                                complete_joint_loss=joint,
                            ),
                        )
                        progress = meta["progress"]
                        review = meta["review"]
                        roles = nr["stage"].get(arm)
                        if roles is None:
                            assert progress is None and review is None
                            continue
                        orig = nr["origin"]
                        stage = t - orig + 1
                        loss = {k: fsum(binloss(p, b.y)) for k, (p, q) in roles.items()}
                        temp = cum.setdefault((orig, arm), {k: [] for k in roles})
                        for k, val in loss.items():
                            temp[k].append(val)
                        tot = {k: fsum(vals) for k, vals in temp.items()}
                        dl = gain_values(tot)
                        yy = np.concatenate([j.y for j in bs[orig : t + 1]])
                        nvals = dict(
                            cumulative_known_a=count(yy >= 0),
                            cumulative_a_zero=count(yy == 0),
                            cumulative_a_one=count(yy == 1),
                        )
                        check_values(
                            progress,
                            origin=orig,
                            block_id=t,
                            shadow_index=stage,
                            panels_used=stage,
                            terminal=term,
                            **nvals,
                        )
                        roles_expected = opens[orig]["roles"][arm]
                        assert {
                            k: make_state(z) for k, z in progress["role_states"].items()
                        } == roles_expected
                        compare_numeric_dict(progress["role_losses"], loss)
                        compare_numeric_dict(progress["gains"], gain_values(loss))
                        compare_numeric_dict(progress["cumulative_role_losses"], tot)
                        compare_numeric_dict(progress["cumulative_gains"], dl)
                        stat["released_confirmation_stages"] += 1
                        d = done.get((arm, t))
                        if not d:
                            assert review is None
                            continue
                        selected = d["choice"]
                        installed = (
                            d["effective"] is not None
                            and selected in ("R", "T")
                            and d["previous"] != d["result"]
                        )
                        check_values(
                            review,
                            origin=orig,
                            block_id=t,
                            issued_issue_ids=list(d["used"]),
                            panels_used=stage,
                            terminal=term,
                            decision_role=selected or "censored",
                            reason="four_releases"
                            if stage == 4
                            else "terminal_censored",
                            installed=installed,
                            installed_role=selected if installed else None,
                            effective_issue_id=d["effective"] if installed else None,
                            **nvals,
                        )
                        assert {
                            k: make_state(z) for k, z in review["role_states"].items()
                        } == roles_expected
                        assert make_state(review["post_state"]) == (
                            d["result"] if installed else d["previous"]
                        )
                        veto = [
                            k
                            for k in ("ti", "tr", "ts0", "ts1")
                            if stage == 4
                            and dl[k] is not None
                            and dl[k] < (U20 if k == "ti" else U10)
                        ]
                        check_values(
                            review, vetoes=veto, qualified=bool(selected in ("T", "R"))
                        )
                        compare_numeric_dict(review["role_losses"], tot)
                        compare_numeric_dict(review["gains"], dl)
                        stat["closures"] += 1
                        review_log.append(
                            dict(
                                origin=orig,
                                arm=arm,
                                role=selected,
                                installed=installed,
                                terminal=term,
                                known=count(yy >= 0),
                            )
                        )
            stat["openings"] += len(opens)
            history[c] = [o["t"] for o in ops]
            evidence[c] = review_log
            all_meta[c] = (rows, ops, decisions)
        assert (
            next(iss, None)
            is next(commits, None)
            is next(shadows, None)
            is next(bases, None)
            is None
        )
    return dict(counts=stat, openings=history, reviews=evidence), all_meta


def certificate():
    stored = read(HERE / "domain_certificate.json")
    cat = PUBLIC.catalogue()
    assert {bytes(z) for z in stored["states"]} == {
        row.tobytes() for row in PUBLIC.rows
    } and len(stored["states"]) == len(PUBLIC.rows)
    first = {}
    for row, axes in zip(
        stored["pairs"], itertools.combinations(range(26), 2), strict=True
    ):
        alias = first.setdefault(PUBLIC.partitions[axes], axes)
        check_values(
            row,
            pair=list(axes),
            reachable=list(PUBLIC.projections[axes]),
            partition_representative=list(alias),
            ordered_hour_band=axes in PUBLIC.bands,
        )
    check_values(
        stored,
        width=26,
        raw_pairs=325,
        band_pairs=253,
        unique_pair_partitions=len(first),
        projection_counts={"2": 0, "3": 256, "4": 69},
    )
    return cat | dict(sha256=digest(HERE / "domain_certificate.json"))


def original_models(site, feedback):
    v.configure(site)
    d = HERE / site.name
    with gzip.open(d / "panels.csv.gz", "rt") as f:
        pan = p.echo_rows(site, feedback, f)
    native = {}
    blocks = {}
    stats = Counter()
    peak = 0.0
    combined = {}
    for c, gap in CLOCKS.items():
        r = native[c] = v.replay(feedback, gap)
        blocks[c] = []
        observed = {}
        for t, m in enumerate(r.months):
            q, b = pan[c][t]
            a = feedback[t]
            cells = a.cells
            assert set(q) == set(b) == set(COMPETITORS)
            for k in v.ARMS:
                err = max(
                    np.max(np.abs(q[k] - r.forecasts[t][k][cells])),
                    np.max(np.abs(b[k] - r.scalars[t][k][cells])),
                )
                assert err < 3e-12, (site.name, c, t, k, err)
                peak = max(peak, float(err))
                stats["independent_native_forecast_pairs"] += len(a.y)
            x = PUBLIC.rows[cells]
            PUBLIC.verify_rows(x)
            blocks[c].append(p.Block(t, x, b["bank"], q["bank"], a.y[:, 0]))
            if t >= WARM:
                observed[t] = q, b
        combined["permanent", c] = observed
    if site.name == "fremont":
        for old, arms in [(v.HERE, v.ARMS), (p.HERE, p.ARMS)]:
            with gzip.open(old / site.name / "panels.csv.gz", "rt") as f:
                prior = p.echo_rows(site, feedback, f)
            for c in CLOCKS:
                for t in range(48):
                    q, m = pan[c][t]
                    other, ob = prior[c][t]
                    for a in arms:
                        assert np.array_equal(q[a], other[a]) and np.array_equal(
                            m[a], ob[a]
                        )
                        stats[
                            "original_transfer_" + old.parent.name + "_forecast_pairs"
                        ] += len(m[a])
    return (
        pan,
        combined,
        blocks,
        native,
        dict(counts=stats, maximum_independent_native_abs_difference=peak),
    )


def rankings(rec, arm, op, blocks, stats):
    if arm not in DOMAIN_ARMS:
        p.rankings(rec, arm, op, blocks, stats)
        return
    fits = op["fits"]
    roles = op["roles"][arm]
    t = op["t"]
    hist = [blocks[i] for i in op["history"]]
    yy = np.concatenate([b.y for b in hist])
    axes = PUBLIC.choices(arm, roles["I"])
    counts = op["selection"][arm]
    check_values(
        rec,
        block_id=t,
        history_block_ids=op["history"],
        history_rows=len(yy),
        known_a_count=int((yy >= 0).sum()),
        a_zero_count=int((yy == 0).sum()),
        a_one_count=int((yy == 1).sum()),
        attempted_candidates=len(axes),
        eligible_candidates=counts["eligible"],
        ineligible_candidates=counts["invalid"],
        distinct_partitions=counts["raw_partitions"],
        eligible_distinct_partitions=counts["eligible_partitions"],
    )
    lookup = {}

    def fit_entry(z, k, forced=False):
        fit = fits[k]
        reach = PUBLIC.projections[k]
        ok = forced or PUBLIC.eligibility(k, fit.count, arm)
        check_values(
            z,
            features=list(k),
            cell_counts=list(fit.count),
            eligible=ok,
            reachable_cells=list(reach),
            reachable_mask=sum(1 << i for i in reach),
            reachable_leaves=len(reach),
        )
        canonical = PUBLIC.partitions[k]
        pid = z["partition_id"]
        assert lookup.setdefault(canonical, pid) == pid
        if ok:
            assert make_state(z["state"]) == fit.state
            nonneutral = sum(fit.state[1][i] != 0 for i in reach)
            assert z["nonneutral_leaves"] == nonneutral and all(
                fit.state[1][i] == 0 for i in range(2 ** len(k)) if i not in reach
            )
            penalty = fsum(fit.state[1][i] ** 2 / 2 for i in reach)
            compare_numeric_dict(
                z,
                dict(objective=fit.nats, data_loss=fit.nats - penalty, penalty=penalty),
            )
        else:
            assert all(
                z[x] is None
                for x in (
                    "state",
                    "data_loss",
                    "penalty",
                    "objective",
                    "nonneutral_leaves",
                )
            )

    assert [tuple(x["features"]) for x in rec["candidates"]] == axes
    for z, k in zip(rec["candidates"], axes, strict=True):
        fit_entry(z, k)
        stats["candidate_rows"] += 1
        if len(PUBLIC.projections[k]) == 4:
            stats["all_four_candidate_fit_checks"] += 1
    assert len(set(lookup.values())) == len(lookup)
    fixed = arm in FIXED
    best = roles.get("T")
    expect_refit = (
        None if fixed and best is not None else fits[() if fixed else roles["I"][0]]
    )
    if expect_refit is None:
        assert rec["refit_state"] is rec["refit"] is None
    else:
        fit_entry(rec["refit"], expect_refit.state[0], True)
        assert make_state(rec["refit_state"]) == expect_refit.state
    assert (
        make_state(rec["incumbent_state"]) == roles["I"]
        and make_state(rec["challenger_state"]) == best
    )
    assert make_state(rec["selected_state"]) == (
        best or fits[()].state if fixed else roles["I"]
    )
    assert set(rec["nested"]) == {name for name in ("S0", "S1") if name in roles}
    for name, z in rec["nested"].items():
        fit_entry(z, roles[name][0], True)
        stats["nested_fits"] += 1
    full = [fits[k] for k in axes if fits[k].eligible]
    best4 = min(full, key=lambda z: (z.nats, len(z.state[0]), z.state[0]), default=None)
    comparison = rec["comparison"]
    assert make_state(comparison["four_cell_state"]) == (best4.state if best4 else None)
    assert make_state(comparison["domain_state"]) == best
    compare_numeric_dict(
        comparison,
        dict(
            four_cell_objective=best4.nats if best4 else None,
            domain_objective=fits[best[0]].nats if best else None,
        ),
    )
    stats["same_history_different_nominee"] += int(
        (best4.state if best4 else None) != best
    )


def account(arm, blocks, feedback, details, gap):
    records, opportunities, closures = details
    opens = {z["t"]: z for z in opportunities}
    closed = {d["last"]: d for d in closures if d["arm"] == arm}
    warm, score = Counter(), Counter()
    pending = {}
    history = {}
    peaks = Counter()
    scratch = 0
    all_roles = {}
    width = blocks[0].x.shape[1]

    def sample_peaks():
        hi = sum(history.values())
        pn = sum(x for n, x in pending.values())
        for k, val in {
            "peak_pending_rows": sum(n for n, x in pending.values()),
            "peak_pending_payload_bytes": pn,
            "peak_history_bytes": hi,
            "peak_state_array_bytes": hi + pn,
        }.items():
            peaks[k] = max(peaks[k], val)

    def release(t, terminal):
        w = warm if t < WARM else score
        b = blocks[t]
        m = records[t]
        n = len(b.y)
        kn = int((b.y >= 0).sum())
        full = int(np.all(feedback[t].y >= 0, axis=1).sum())
        w.update(
            release_blocks=1,
            released_rows=n,
            terminal_releases=int(terminal),
            known_a_rows=kn,
            a_zero_rows=int((b.y == 0).sum()),
            a_one_rows=int((b.y == 1).sum()),
            complete_rows=full,
            served_a_score_rows=kn,
            served_complete_a_score_rows=full,
            served_joint_score_rows=full,
        )
        roles = m["stage"].get(arm)
        represented = all_roles[t][1]
        if roles:
            w["distinct_shadow_score_rows"] += kn * (len(represented) - 1)
            w["used_review_blocks"] += 1
            w["review_loss_slots"] += kn * len(roles)
        if t in closed:
            d = closed[t]
            complete = len(d["used"]) == 4
            choice = d["choice"]
            g = gain_values(d["scores"])
            w["completed_reviews"] += int(complete)
            w["terminal_censored"] += int(not complete)
            w["terminal_qualified_uninstalled"] += int(
                terminal and choice in ("T", "R")
            )
            if complete:
                for k in ("ti", "tr", "ts0", "ts1"):
                    w[k + "_vetoes"] += int(
                        g[k] is not None and g[k] < (U20 if k == "ti" else U10)
                    )
            if not terminal:
                for k, role in [
                    ("structural_installs", "T"),
                    ("refit_installs", "R"),
                    ("retained_decisions", "I"),
                ]:
                    w[k] += int(choice == role)
        del pending[t]
        if len(history) == 4:
            del history[min(history)]
            w["history_blocks_evicted"] += 1
        history[t] = n * (width + 9)
        w["history_bytes_written"] += history[t]
        w["history_blocks_added"] += 1
        sample_peaks()

    for t, (block, rec) in enumerate(zip(blocks, records, strict=True)):
        if t >= gap:
            release(t - gap, False)
        w = warm if t < WARM else score
        n = len(block.y)
        if arm in DOMAIN_ARMS:
            w.update(
                certificate_validated_rows=n,
                certificate_validated_values=n * width,
                certificate_packed_bytes=n * ((width + 7) // 8),
            )
        state = rec["states"][arm]
        if t in opens:
            op = opens[t]
            role = op["roles"][arm]
            axis = role["I"][0]
            fits = op["fits"]
            hist = op["history"]
            assert list(history) == hist
            H = sum(len(blocks[i].y) for i in hist)
            known = sum(int((blocks[i].y >= 0).sum()) for i in hist)
            w.update(
                openings=1,
                rankings=1,
                history_blocks_read=len(hist),
                history_rows_read=H,
                history_bytes_read=H * (width + 9),
                historical_grid_rows=known,
                history_known_a_rows=known,
                historical_grid_values=known * 11,
            )
            if arm in GATED:
                w["review_blocks_opened"] += 1
            else:
                w["immediate_selections"] += 1
                w["immediate_global_fallbacks"] += int("T" not in role)
            axes = PUBLIC.choices(arm, role["I"])
            certified = arm in DOMAIN_ARMS
            charged = set(axes)
            eligible = {k for k in axes if PUBLIC.eligibility(k, fits[k].count, arm)}
            leaves = lambda k: len(PUBLIC.projections[k]) if certified else 2 ** len(k)
            w.update(
                structural_candidates=len(axes),
                eligible_candidates=len(eligible),
                ineligible_candidates=len(axes) - len(eligible),
                candidate_cells=sum(leaves(k) for k in axes),
            )
            if certified:
                unique = len({PUBLIC.partitions[k] for k in eligible})
                w.update(
                    nominal_candidate_cells=sum(2 ** len(k) for k in axes),
                    reachable_candidate_cells=sum(leaves(k) for k in axes),
                    raw_partition_attempts=len(axes),
                    distinct_partitions=len({PUBLIC.partitions[k] for k in axes}),
                    eligible_distinct_partitions=unique,
                    duplicate_eligible_raw_fits=len(eligible) - unique,
                )
            if arm in GATED or not eligible:
                k = axis if arm in GATED else ()
                charged.add(k)
                eligible.add(k)
            w["support_rows"] += known * sum(map(len, charged))
            w["reused_fits"] += sum(k in role for k in ("S0", "S1"))
            scratch = max(scratch, known * (width + 8 + 1 + 4 * 11 * 8 + 8))
            for k in eligible:
                num = leaves(k)
                w[("global_fits", "stump_fits", "pair_fits")[len(k)]] += 1
                w.update(
                    grouped_loss_row_offsets=known * 11,
                    scored_leaf_offset_options=11 * num,
                    exact_leaf_score_rows=fits[k].exact_rows,
                    candidate_objective_rows=known,
                    penalty_terms=num,
                )
                nominal = 2 ** len(k)
                grouped = known * (width + 11 * 8 + 8 + 8 + 8 + 17) + num * (
                    8 + 2 * 11 * 8
                )
                if certified and num < nominal:
                    grouped = (
                        known * (width + 11 * 8 + 8 + 3 * 8 + 17)
                        + nominal * (8 + 8)
                        + num * (2 * 11 * 8)
                    )
                scratch = max(scratch, grouped)
        if rec["stage"].get(arm):
            roles = opens[rec["origin"]]["roles"][arm]
            w.update(review_stage_issues=1, review_stage_rows=n)
        else:
            roles = {"I": state}
            if arm in GATED and rec["origin"] is not None:
                w["pending_wait_issues"] += 1
        reps = set()
        served_nonzero = 0
        nonzero = 0
        for st in set(roles.values()):
            a, z = st
            offset = np.asarray(z)[assignments(block.x, a)]
            nn = int(np.sum(offset != 0))
            key = st if nn else "bank"
            reps.add(key)
            if st == state:
                served_nonzero = nn
            # Original native lift compares the supplied joint A marginal with its rounded correction.
            if nn:
                num = block.b * np.exp(offset)
                pr = np.where(offset != 0, num / (1.0 - block.b + num), block.b)
                nonzero += 1
            else:
                pr = block.b
            w.update(
                routed_feature_tests=n * len(a),
                distinct_a_forecast_rows=n,
                nonzero_tilt_rows=nn,
                unique_role_states_issued=1,
                joint_lift_rows=n,
                joint_changed_rows=int(
                    np.sum(pr != block.joint[:, 1] + block.joint[:, 3])
                ),
            )
        w.update(
            assessor_only_joint_bytes_emitted=n * 32 * (len(set(roles.values())) - 1),
            unique_a_arrays_emitted=len(reps),
            a_array_bytes_emitted=n * 8 * len(reps),
            unique_joint_arrays_emitted=len(set(roles.values())),
            joint_array_bytes_emitted=n * 32 * len(set(roles.values())),
        )
        all_roles[t] = (roles, reps)
        nbytes = n * (8 + width + 32 + 8 * nonzero)
        pending[t] = (n, nbytes)
        sample_peaks()
        w.update(
            issue_blocks=1,
            issued_rows=n,
            bank_probability_rows_read=n,
            reference_joint_values_read=4 * n,
            validated_features=n * width,
            role_reference_rows=n * len(roles),
            shadow_role_rows=n * (len(roles) - 1),
            served_nonzero_offset_rows=served_nonzero,
            pending_payload_bytes_written=nbytes,
        )
    for t in range(len(blocks) - gap, len(blocks)):
        release(t, True)
    return (
        warm,
        score,
        dict(peaks)
        | dict(
            history_bytes=sum(history.values()),
            history_block_ids=list(history),
            pending_payload_bytes=0,
            pending_blocks=[],
            pending_review_block=None,
            terminal=True,
            state_array_bytes=sum(history.values()),
            peak_group_workspace_bytes=scratch,
        ),
    )


def historical_costs(work, blocks, runs, raw_tables):
    """Reprice all three work phases including live buffers, score workspace and calendar queues."""
    # Apply the independently instrumented R22 tree, fixed-bank and auxiliary-calendar accounting.
    legacy = v.v
    allocation_plan, counts, served = (
        legacy.allocation_plan,
        legacy.counts,
        legacy.served,
    )
    services, stop_reason = legacy.services, legacy.stop_reason
    FACTORIAL, CAL = legacy.FACTORIAL, legacy.CAL
    check_values = legacy.check_values
    MODES = ("guarded", "unguarded", "root", "immediate", "bank")
    n = [len(b.dates) for b in blocks]
    end = len(n)
    calendar = CAL
    E = len(r19.BANK)
    inspections = Counter()

    def verify_cal(name, snap, pending, issued, released):
        fixed = 72 * 4 * 8 * 5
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
            computed_group_state_entries=288 * issued,
            product_case_values=0,
            releases=released,
            released_hours=rows,
            complete_updates=valid,
            discordant_updates=d,
            unavailable_pairs=rows - valid,
        )
        check_values(
            snap["auxiliary"],
            mode="base",
            work=exp,
            pending_origins=list(pending),
            pending_bytes=pn,
            current_numeric_bytes=fixed + pn,
            fixed_state_bytes=fixed,
            peak_numeric_bytes=fixed + peak,
            arrived_complete_pairs=valid,
        )

        group = {"base": 5, "pooled": 1, "month": 13, "rolling": 0}[name]
        rolling = name == "rolling"
        bytes_at = (
            lambda i, r: fixed
            + 1152 * group
            + sum(n[r:i])
            + 8 * (i - r) * (name == "month")
            + 24 * min(4, r) * rolling
        )
        history = [(0, 0)] + [(j, max(0, j - gap)) for j in range(1, issued + 1)]
        history += [(i, min(i, max(0, i - gap + 1))) for i in range(issued)] + [
            (issued, released)
        ]
        known = sum(int(b.a.sum()) for b in blocks[:released])
        busy = sum(int(b.a[:, 1].sum()) for b in blocks[:released])
        w = dict(
            issued_blocks=issued,
            issued_hours=total,
            lifted_joint_values=4 * total,
            releases=released,
            arrived_hours=rows,
            north_updates=known,
            north_busy=busy,
            north_missing=rows - known,
        )
        if rolling:
            w["rolling_blocks_read"] = sum(
                min(4, max(0, j - gap + 1)) for j in range(issued)
            )
        else:
            w.update(
                pooled_cell_estimates=72 * issued,
                grouped_cell_estimates=72 * issued * (group > 1),
            )
        window = (
            [
                [j, int(blocks[j].a.sum()), int(blocks[j].a[:, 1].sum())]
                for j in range(max(0, released - 4), released)
            ]
            if rolling
            else []
        )
        check_values(
            snap,
            mode=name,
            work=w,
            pending_origins=list(pending),
            current_numeric_bytes=bytes_at(issued, released),
            peak_numeric_bytes=max(bytes_at(i, r) for i, r in history),
            rolling_window=window,
        )

    for c, gap in CLOCKS.items():
        run = runs[c]
        steps = work["clocks"][c]
        for label, i, u in [("after_terminal", end, end)]:
            for a in calendar:
                verify_cal(a, steps[label]["calendars"][a], range(u, i), i, u)
                inspections["calendar_snapshots"] += 1
        for a in MODES:
            model = run.paths.get(a)
            bank = a == "bank"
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
                ar = sum(68 * n[j] for j in archive)
                hi = sum(68 * n[j] for j in hist)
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
                if key != "after_terminal":
                    return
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
                w.update(history_blocks_appended=1, history_bytes_written=68 * n[j])

            def rank(r, w, prepare, discount):
                nonlocal scratch
                e = r["known_a"]
                w.update(
                    eligible_a_splits=r["eligible_a"],
                    eligible_legacy_splits=r["eligible_legacy"],
                    legal_split_locations=r["legal"],
                    blocked_by_legacy_locations=r["eligible_a"] - r["eligible_legacy"],
                    ineligible_split_candidates=121 * r["blocked"],
                    diagnostic_support_predicate_rows=r["diagnostic_support_rows"],
                )
                if prepare:
                    w["score_offset_rows"] += 11 * e
                    w["fit_a_rows"] += e
                    scratch = max(scratch, e * (213 + 8 * discount))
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
                z = counts(run.months[j])
                e = z["known_a"]
                plan = allocation_plan(run, a, j)
                scored = {0}
                use = a in ("guarded", "unguarded", "guarded_no_fallback")
                bucket = "operating" if use else "audit"
                w.update(
                    known_a_rows=e,
                    a_only_rows=z["a_only"],
                    b_only_rows=z["b_only"],
                    neither_rows=z["neither"],
                    a_zero_rows=int(blocks[j].a[:, 0].sum()),
                    a_one_rows=int(blocks[j].a[:, 1].sum()),
                    feedback_digest_bytes=2 * n[j],
                )
                w.update(
                    release_blocks=1,
                    released_rows=n[j],
                    complete_rows=co,
                    discordant_rows=di,
                    terminal_releases=int(tail),
                )
                if model and j in model.stages:
                    ex = model.settled[j]
                    rev = model.stages[j]
                    if ex["applied"]:
                        scored.add(plan.shadow)
                        if plan.parent is not None:
                            w[bucket + "_parent_loss_rows"] += e
                            w[bucket + "_parent_new_loss_rows"] += e * (
                                plan.parent not in scored
                            )
                            scored.add(plan.parent)
                            w.update(
                                split_stages_priced=1,
                                incremental_gain_subtractions=1,
                                parent_gain_subtractions=1,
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
                            matched = a in FACTORIAL
                            if plan.parent is not None:
                                reason = stop_reason(
                                    "guarded",
                                    "split",
                                    rev["gain"],
                                    rev["information"],
                                    len(rev["used"]),
                                    tail,
                                    len(rev["used"]) == len(rev["sent"]),
                                )
                                if reason in ("upper", "lower", "horizon"):
                                    w.update(
                                        matched_split_closures=1,
                                        operating_dispositions=int(matched),
                                        assessor_dispositions=4 - int(matched),
                                    )
                                else:
                                    w["unmatched_original_closures"] += int(not matched)
                                if ex["stop"] != "terminal_censored":
                                    act = rev["decision"]
                                    w.update(
                                        split_installs=int(
                                            not tail and act == "nominee"
                                        ),
                                        parent_installs=int(
                                            not tail and act == "parent"
                                        ),
                                        retained_split_reviews=int(
                                            not tail and act == "keep"
                                        ),
                                        terminal_split_choices=int(
                                            tail and act == "nominee"
                                        ),
                                        terminal_parent_choices=int(
                                            tail and act == "parent"
                                        ),
                                    )
                            w.update(
                                confirmations=1,
                                installs=int(rev["effective"] is not None),
                                terminal_qualified_uninstalled=int(
                                    tail and rev["decision"] != "keep"
                                ),
                            )
                    else:
                        w.update(discarded_shadow_panels=1, discarded_shadow_rows=n[j])
                initial = len(scored)
                for refs in plan.service:
                    scored.update(refs)
                distinct = len(scored)
                w.update(
                    matched_service_loss_slots=3 * e * len(plan.service),
                    matched_service_extra_loss_rows=e * (distinct - initial),
                )
                w["service_comparison_loss_rows"] += 2 * e * len(plan.service)
                w.update(
                    original_a_score_rows=distinct * e + co,
                    original_joint_score_rows=co,
                    service_known_a_comparison_rows=2 * e * len(services(run, a, j)),
                )
                if bank:
                    di = e
                    w["bank_a_score_rows"] += e
                    if len(bank_ids) == 4:
                        bank_ids.pop(0)
                        w["bank_scores_evicted"] += 1
                    bank_ids.append(j)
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
                        warm_archive_bytes=n[j] * 68,
                    )
                elif model:
                    append(j, w)
                peak()

            def lift_work(tr, w, j):
                ix = blocks[j].cells
                q, m0, bank_scalar = raw_tables[c][j]
                if a == "bank":
                    out = bank_scalar
                else:
                    kk = r19.routing(tr)[ix]
                    out = m0.copy()
                    nz = kk != r19.ZERO
                    s0 = out[nz] * np.exp(v.GRID[kk[nz]])
                    out[nz] = s0 / ((1.0 - out[nz]) + s0)
                ident = int((out == q[:, 1] + q[:, 3]).sum())
                w.update(
                    joint_lift_rows=n[j],
                    joint_identity_rows=ident,
                    joint_conditional_ratios=4 * (n[j] - ident),
                    direct_probability_construction_rows=n[j]
                    * (a != "bank" or j < WARM),
                )

            def route(tr, w, j, actual=False):
                nr = n[j]
                cells = blocks[j].cells
                tests = sum(
                    len(path) * int(mask[cells].sum())
                    for leaf_, path, mask, _ in r19.regions(tr)
                    if r19.isleaf(leaf_)
                )
                w.update(routed_forecast_rows=nr, routed_predicate_tests=tests)
                lift_work(tr, w, j)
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
                    ab = 68 * sum(n[j] for j in archive)
                    if is_raw_warm and not bank:
                        w.update(
                            cut_reread_blocks=len(archive),
                            cut_reread_rows=ab // 68,
                            cut_reread_bytes=ab,
                            warm_fit_builds=1,
                        )
                        rank(run.root_rank, w, True, True)
                        if a in ("warm_tree", "topology"):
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
                    direct_input_rows=num,
                )
                actual = t >= WARM and is_raw_warm and not bank
                step = model.steps[t - WARM] if model and t >= WARM else None
                extra = 0
                if step:
                    r = step["rank"]
                    if r:
                        hrows = sum(n[i] for i in hist)
                        w.update(
                            history_reread_blocks=len(hist),
                            history_reread_rows=hrows,
                            history_reread_bytes=68 * hrows,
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
                    plan = allocation_plan(run, a, t)
                    extra = len(plan.objects) - 1
                    for tree in plan.objects[1:]:
                        route(tree, w, t)
                    if plan.shadow is not None:
                        w.update(shadow_panels=1, shadow_rows=num)
                    if plan.parent is not None:
                        side = (
                            "operating"
                            if a in ("guarded", "unguarded", "guarded_no_fallback")
                            else "audit"
                        )
                        w[side + "_parent_issue_rows"] += num
                        w[side + "_parent_new_forecast_rows"] += num * int(
                            plan.parent != 0
                        )
                        w[side + "_parent_forecast_bytes"] += (
                            40 * num * int(plan.parent != 0)
                        )
                    w.update(
                        service_comparisons=len(plan.service),
                        matched_service_rows=len(plan.service) * num,
                        matched_service_extra_forecast_rows=plan.extra_service * num,
                        matched_service_extra_forecast_bytes=plan.extra_service
                        * 40
                        * num,
                        retained_service_panels=sum(
                            src == "retained" for _, src, _, _ in plan.records
                        ),
                    )
                if not actual:
                    lift_work(served(run, a, t), w, t)
                if bank and t >= WARM:
                    w["bank_a_offset_probability_rows"] += 11 * num
                    w.update(
                        bank_weight_reads=E * len(bank_ids),
                        bank_weights_normalized=E,
                        bank_expert_rows_issued=num * E,
                        bank_row_offset_probabilities=num * 11,
                        bank_probability_contraction_cells=num * 26 * 11,
                    )
                    scratch = max(
                        scratch, num * (2 * 11 + 26) * 8 + (26 * 121 + 2 * 26 * 11) * 8
                    )
                raw = is_raw_warm if t < WARM else bool(model or bank)
                pending[t] = num * (66 * raw + 40 * (extra + 1))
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


def resources(site, fb, blocks, details, native, prices=True):
    d = HERE / site.name
    work = read(d / "work.json")["clocks"]
    prices_doc = read(d / "standalone_costs.json") if prices else {}
    stats = Counter()
    controls = {
        c: {
            "after_terminal": {
                "calendars": work[c]["calendars"],
                "arms": work[c]["native"] | {"bank": work[c]["shared_bank"]["bank"]},
            }
        }
        for c in CLOCKS
    }
    raw_tables = {}
    with gzip.open(d / "bases.csv.gz", "rt") as f:
        tab = csv.DictReader(f)
        for c in CLOCKS:
            raw_tables[c] = []
            for block in fb:
                rows = list(itertools.islice(tab, len(block.y)))
                raw_tables[c].append(
                    (
                        np.array([[float(z["q" + k]) for k in CODES] for z in rows]),
                        np.array([float(z["m"]) for z in rows]),
                        np.array([float(z["b"]) for z in rows]),
                    )
                )
    stats.update(historical_costs({"clocks": controls}, fb, native, raw_tables))
    hrs = sum(len(x.y) for x in fb[WARM:])
    for c, gap in CLOCKS.items():
        live = work[c]
        assert live["shared_bank"]["calendar"] == live["calendars"]["base"]
        if site.name == "fremont":
            arch = read(v.HERE / "fremont/work.json")["scenarios"]["permanent"][
                "clocks"
            ][c]["after_terminal"]
            previous = read(p.HERE / "fremont/work.json")["clocks"][c]
            assert arch["calendars"] == live["calendars"]
            for a, z in controls[c]["after_terminal"]["arms"].items():
                assert z == arch["arms"][a]
            for a, z in previous["arms"].items():
                assert live["arms"][a] == z
        for arm in COMPETITORS:
            if arm in ARMS[:-1]:
                rec = live["arms"][arm]
                warm, scored, env = account(arm, blocks[c], fb, details[c], gap)
                check_values(rec, **env)
                assert make_state(rec["state"]) == details[c][0][-1]["states"][arm]
                assert rec["peak_returned_ranking_metadata_bytes"] > 0
                for key, expected in [("warm", warm), ("scored", scored)]:
                    for k, num in rec[key].items():
                        assert num == expected[k], (
                            site.name,
                            c,
                            arm,
                            key,
                            k,
                            num,
                            expected[k],
                        )
                        stats["independent_residual_work_fields"] += 1
                    assert all(k in rec[key] or n == 0 for k, n in expected.items())
                if arm in DOMAIN_ARMS:
                    axes = PUBLIC.axes
                    check_values(
                        rec,
                        domain_sha256=sha(
                            b"26|72|"
                            + b"".join(
                                sorted(
                                    int(code).to_bytes(4, "little")
                                    for code in PUBLIC.allowed
                                )
                            )
                        ),
                        domain_errors=0,
                        last_domain_error=None,
                        certificate_array_bytes=PUBLIC.rows.nbytes,
                        peak_validation_workspace_estimate_bytes=max(
                            len(b.y) * (4 + 26 * 3) + 4 for b in fb
                        ),
                        peak_catalog_build_workspace_estimate_bytes=len(PUBLIC.rows)
                        * (24 + len(set(PUBLIC.partitions.values())) + 1),
                        peak_state_with_certificate_bytes=rec["peak_state_array_bytes"]
                        + PUBLIC.rows.nbytes
                        + rec["catalog_metadata_bytes"]
                        + rec["certificate_lookup_metadata_bytes"],
                    )
                    check_values(
                        rec["catalog_work"],
                        catalog_entries=len(axes),
                        distinct_catalog_partitions=len(
                            set(PUBLIC.partitions.values())
                        ),
                        certificate_rows=72,
                        certificate_values=72 * 26,
                        partition_row_codes=72 * len(axes),
                        projection_feature_values=sum(len(ax) * 72 for ax in axes),
                    )
                    assert rec["band_pairs"] == (
                        list(map(list, PUBLIC.bands)) if arm == "band" else []
                    )
                    full = 0
                    for op in details[c][1]:
                        candidates = PUBLIC.choices(arm, op["roles"][arm]["I"])
                        full += sum(op["fits"][k].eligible for k in candidates)
                    check_values(
                        rec["diagnostic_work"],
                        openings=len(details[c][1]),
                        eligible_rows_filtered=scored["eligible_candidates"],
                        four_cell_nominees_ranked=full,
                    )
            if not prices:
                continue
            price = prices_doc["clocks"][c][arm]
            check_values(
                price,
                calendar_peak_numeric_bytes=live["calendars"][
                    arm if arm in live["calendars"] else "base"
                ]["peak_numeric_bytes"],
                head_peak_numeric_bytes=(
                    live["shared_bank"]["bank"]["peak_state_array_bytes"]
                    if arm in ARMS
                    else live["native"][arm]["peak_state_array_bytes"]
                    if arm in live["native"]
                    else 0
                ),
                residual_peak_numeric_bytes=live["arms"]
                .get(arm, {})
                .get("peak_state_array_bytes", 0),
            )
            for field in ("passes_ns", "passes_cpu_ns"):
                assert len(price[field]) == 3
                for passed in price[field]:
                    parts = set(passed) - {"standalone"}
                    assert parts == (
                        {"calendar"}
                        | ({"bank"} if arm in ARMS else set())
                        | ({"residual"} if arm in ARMS[:-1] else set())
                        | ({"native"} if arm in live["native"] else set())
                    )
                    summed = Counter()
                    for name in parts:
                        summed.update(passed[name])
                    assert summed == passed["standalone"] and all(
                        x > 0 for comp in passed.values() for x in comp.values()
                    )
                    stats["price_pass_component_arithmetic"] += 1
            for comp, stages in price["medians"].items():
                for k, val in stages.items():
                    assert val == statistics.median(
                        z[comp][k] for z in price["passes_ns"]
                    )
            for prefix, bucket in [
                ("median_scored", "standalone"),
                ("incremental", "residual"),
            ]:
                for op, phases in [
                    ("issue", ["cut_issue", "scored_issue"]),
                    ("release", ["scored_release", "terminal_release"]),
                ]:
                    samples = [
                        sum(z.get(bucket, {}).get(ph, 0) for ph in phases)
                        for z in price["passes_ns"]
                    ]
                    assert price[
                        prefix + "_" + op + "_us_per_hour"
                    ] == statistics.median(samples) / (hrs * 1000)
            tr = price["trace"]
            assert (
                0
                <= tr["temporary_above_endpoints_bytes"]
                <= tr["over_entry_bytes"]
                <= tr["total_traced_bytes"]
            )
            stats["standalone_arms"] += 1
    if not prices:
        return dict(counts=stats)
    for action, z in [
        ("issue", read(d / "boundary.json")),
        ("price", prices_doc["boundary"]),
    ]:
        check_values(
            z,
            scenario=site.name,
            action=action,
            isolated_interpreter=True,
            unexpected_denials=[],
        )
        extras = {
            "site_inputs/feedback.csv.gz",
        } | ({"expectations.json"} if action == "price" else set())
        assert (
            set(z["allowed_project_inputs"])
            == set(read(HERE / "implementation_lock.json")["runtime_modules"]) | extras
        )
        assert extras <= set(z["opened_project_inputs"]) <= set(
            z["allowed_project_inputs"]
        ) and set(z["denied_data_probes"]) == {
            "assessment.csv.gz",
            "counter_raw.csv.gz",
            "day_mask.csv",
            "historical_outcomes.json",
            "alternate_scenario_feedback.csv.gz",
        }
    return dict(
        counts=stats,
        delayed_direct_comparison={
            a: dict(
                verified_counters={
                    k: work["delayed"]["arms"][a]["scored"][k]
                    for k in (
                        "structural_candidates",
                        "eligible_candidates",
                        "scored_leaf_offset_options",
                        "structural_installs",
                    )
                },
                measured_issue_us_per_hour=prices_doc["clocks"]["delayed"][a][
                    "median_scored_issue_us_per_hour"
                ],
                measured_release_us_per_hour=prices_doc["clocks"]["delayed"][a][
                    "median_scored_release_us_per_hour"
                ],
            )
            for a in ("domain_direct", "direct")
        },
        fremont_work_matches_archive=site.name == "fremont",
        native_cost_sha256=digest(d / "standalone_costs.json"),
        schedule_cost_sha256=digest(d / "schedule_costs.json"),
    )


def service(site, assess, blocks, all_meta):
    """Check each dated real service interval, including its class-wise forward contribution."""
    d = HERE / site.name
    rec = read(d / "mechanism.json")
    totals = Counter()
    facts = {}
    for k, pin in (rec["source_sha256"] | rec["output_sha256"]).items():
        assert digest(d / k) == pin
    with (d / "state_service.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            c, arm = row["clock"], row["arm"]
            records = all_meta[c][0]
            a, b = int(row["first_issue"]), int(row["last_issue"]) + 1
            new = records[a]["states"][arm]
            old = records[a - 1]["states"][arm]
            assert (
                make_state(json.loads(row["from_state"])) == old
                and make_state(json.loads(row["served_state"])) == new
            )
            assert all(records[t]["states"][arm] == new for t in range(a, b)) and (
                b == len(records) or records[b]["states"][arm] != new
            )
            for scope, ids in [
                ("first", [a]),
                ("service", range(a, b)),
                ("suffix", range(a, len(records))),
            ]:
                for sample in ("held", "released", "all"):
                    z, o = [], []
                    n = 0
                    for t in ids:
                        hour = blocks[c][t]
                        source = assess[t]
                        y = (
                            source.y[:, 0]
                            if sample == "all"
                            else hour.y
                            if sample == "released"
                            else np.where(
                                [day(site, stamp) for stamp in source.dates],
                                source.y[:, 0],
                                -1,
                            )
                        )
                        l0, l1 = binloss(p.forecast(hour, old)[0], y)
                        r0, r1 = binloss(p.forecast(hour, new)[0], y)
                        n += int((y >= 0).sum())
                        z.append(l0 - r0)
                        o.append(l1 - r1)
                    label = scope + "_" + sample + "_"
                    v.csv_compare(
                        row,
                        **{
                            label + "n": n,
                            label + "quiet": fsum(z),
                            label + "busy": fsum(o),
                            label + "gain": fsum(z) + fsum(o),
                        },
                    )
                    if scope == "suffix":
                        facts.setdefault((c, arm, sample), []).append(fsum(z) + fsum(o))
            totals["state_service.csv"] += 1
    with (d / "review_stages.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            c, arm = row["clock"], row["arm"]
            t = int(row["block"])
            s = int(row["origin"])
            origin = all_meta[c][0][t]
            assert origin["origin"] == s and origin["stage"][arm]
            source = assess[t]
            for prefix, y in [
                (
                    "held_gain_",
                    np.where(
                        [day(site, stamp) for stamp in source.dates], source.y[:, 0], -1
                    ),
                ),
                ("gain_", blocks[c][t].y),
            ]:
                loss = {
                    r: fsum(binloss(p, y)) for r, (p, q) in origin["stage"][arm].items()
                }
                v.csv_compare(
                    row, **{prefix + k: val for k, val in gain_values(loss).items()}
                )
            totals["review_stages.csv"] += 1
    for c, details in all_meta.items():
        records, ops, closures = details
        for arm in ARMS[:-1]:
            r = rec["clocks"][c][arm]
            check_values(
                r,
                verified_openings=len(ops),
                fresh_stages=sum(arm in z["stage"] for z in records),
                closures=sum(z["arm"] == arm for z in closures),
            )
            for sample, gain in r["native_vs_bank_gain"].items():
                close(gain, fsum(facts[c, arm, sample]), 2e-8)
    for k, val in totals.items():
        assert val == rec["rows"][k]
    return dict(
        sha256=digest(d / "mechanism.json"), independently_priced_rows=dict(totals)
    )


def counterfactuals(site, assessment, blocks, details, panel):
    """Rebuild both nominees on each actual incumbent's four-block history and price its original prospective outcomes."""
    d = HERE / site.name
    stats = Counter()
    with (d / "nominee_displacement.csv").open(newline="") as f:
        reader = csv.DictReader(f)
        seen = set()
        for row in reader:
            c, arm, t = row["clock"], row["arm"], int(row["origin"])
            assert (c, arm, t) not in seen
            seen.add((c, arm, t))
            rec, ops, decisions = details[c]
            op = next(z for z in ops if z["t"] == t)
            roles = op["roles"][arm]
            fits = op["fits"]
            prior = roles["I"]
            domain = arm if arm in DOMAIN_ARMS else "domain_" + arm
            nominal = domain.removeprefix("domain_")
            extended = PUBLIC.nominate(fits, prior, domain)[0]
            original = PUBLIC.nominate(fits, prior, nominal)[0]
            if arm == "band":
                original = {"I": prior}
            x0, x1 = original.get("T"), extended.get("T")
            b = blocks[c][t]
            v.csv_compare(
                row,
                site=site.name,
                source="within_native_domain_ranking"
                if arm in DOMAIN_ARMS
                else "detached_on_original_history",
                changes_nominee=x0 != x1,
                domain_regions=len(PUBLIC.projections[x1[0]]) if x1 else None,
                is_new_three_region=bool(
                    x1 and len(x1[0]) == 2 and len(PUBLIC.projections[x1[0]]) == 3
                ),
            )
            for name, u in [("prior_four_nominee", x0), ("domain_nominee", x1)]:
                assert make_state(json.loads(row[name]) if row[name] else None) == u
            if x0 and x1:
                u0 = p.forecast(b, x0)[0]
                u1 = p.forecast(b, x1)[0]
                selections = (
                    np.asarray(x0[1])[assignments(b.x, x0[0])]
                    != np.asarray(x1[1])[assignments(b.x, x1[0])]
                )
                v.csv_compare(
                    row,
                    different_on_opening_grid=int(selections.sum()),
                    entire_grid_max_forecast_difference=float(np.max(np.abs(u0 - u1))),
                )
            if arm in GATED:
                dec = next(z for z in decisions if z["origin"] == t and z["arm"] == arm)
                picks = []
                post = []
                for tag, rk in [("prior", original), ("domain", extended)]:
                    losses = {
                        k: fsum(
                            fsum(
                                binloss(p.forecast(blocks[c][j], st)[0], blocks[c][j].y)
                            )
                            for j in dec["used"]
                        )
                        for k, st in rk.items()
                    }
                    dlt = gain_values(losses)
                    role = p.decide(losses) if len(dec["used"]) == 4 else "censored"
                    fields = {
                        tag + "_confirmation_gain_" + key: val
                        for key, val in dlt.items()
                    }
                    v.csv_compare(row, **fields, **{tag + "_confirmation_choice": role})
                    picks.append(role)
                    post.append(rk.get(role, rk["I"]))
                installed = (
                    dec["effective"] is not None and dec["previous"] != dec["result"]
                )
                v.csv_compare(
                    row,
                    changes_role_on_same_history=picks[0] != picks[1],
                    changes_selected_state_on_same_history=post[0] != post[1],
                    actually_installed=installed,
                    terminal=dec["terminal"],
                )
                stats["paired_fresh_evidence_counterfactuals"] += 1
            else:
                assert (
                    not row["prior_confirmation_choice"]
                    and not row["domain_confirmation_choice"]
                )
            stats["displacement_rows"] += 1
    expected = {
        (c, a, z["t"])
        for c, (_, ops, _) in details.items()
        for z in ops
        for a in (
            "direct",
            "staged",
            "fixed_pair",
            "domain_direct",
            "domain_staged",
            "domain_fixed_pair",
            "band",
        )
    }
    assert seen == expected
    with (d / "matched_paths.csv").open(newline="") as f:
        seen = set()
        for row in csv.DictReader(f):
            c, t, orig, ext = (
                row["clock"],
                int(row["block"]),
                row["original"],
                row["extended"],
            )
            key = c, t, orig, ext
            assert key not in seen
            seen.add(key)
            step = details[c][0][t]
            s0 = step["states"][orig]
            s1 = step["states"][ext]
            m = panel[c][t][1]
            b = assessment[t]
            assert (
                make_state(json.loads(row["original_state"])) == s0
                and make_state(json.loads(row["domain_state"])) == s1
            )
            y = np.where([day(site, stamp) for stamp in b.dates], b.y[:, 0], -1)
            delta = np.array(binloss(m[orig], y)) - np.array(binloss(m[ext], y))
            different = m[orig] != m[ext]
            v.csv_compare(
                row,
                same_served_state=s0 == s1,
                different_issued_hours=int(different.sum()),
                different_held_known=int((different & (y >= 0)).sum()),
                domain_reachable=len(PUBLIC.projections[s1[0]]),
                domain_nonneutral=sum(x != 0 for x in s1[1]),
                held_gain_original_minus_extended=float(delta.sum()),
                held_quiet_gain=float(delta[0]),
                held_busy_gain=float(delta[1]),
            )
            stats["served_monthly_matched_paths"] += 1
        assert seen == {
            (c, t, z, "domain_" + z)
            for c in CLOCKS
            for t in range(WARM, 48)
            for z in ("direct", "staged", "fixed_pair")
        }
    return stats


def detached_work(note, arm, fits, roles, hist):
    options = PUBLIC.choices(arm, roles["I"])
    valid = {z for z in options if PUBLIC.eligibility(z, fits[z].count, arm)}
    used = set(valid)
    if arm in GATED or not valid:
        used.add(roles["I"][0] if arm in GATED else ())
    allaxes = used.union(options)
    leaves = lambda k: len(PUBLIC.projections[k])
    h = sum(len(z.y) for z in hist)
    k = sum(int((z.y >= 0).sum()) for z in hist)
    unique = len({PUBLIC.partitions[z] for z in valid})
    full = {z for z in valid if fits[z].eligible}
    cells = sum(leaves(z) for z in used)
    tmp = k * (26 + 8 + 1 + 4 * 11 * 8 + 8)
    for z in used:
        reachable = leaves(z)
        nominal = 2 ** len(z)
        narrow = reachable < nominal
        scratch = (
            k * (26 + 11 * 8 + 8 + (24 if narrow else 16) + 17)
            + nominal * (16 if narrow else 8)
            + reachable * 2 * 11 * 8
        )
        tmp = max(tmp, scratch)
    w = Counter(
        openings=1,
        rankings=1,
        comparison_openings=1,
        history_blocks_read=len(hist),
        history_bytes_read=h * 35,
        history_rows_read=h,
        history_known_a_rows=k,
        historical_grid_rows=k,
        historical_grid_values=k * 11,
        audit_certificate_validated_rows=h,
        audit_certificate_validated_values=h * 26,
        audit_certificate_packed_bytes=h * 4,
        structural_candidates=len(options),
        eligible_candidates=len(valid),
        ineligible_candidates=len(options) - len(valid),
        raw_partition_attempts=len(options),
        distinct_partitions=len({PUBLIC.partitions[z] for z in options}),
        eligible_distinct_partitions=unique,
        duplicate_eligible_raw_fits=len(valid) - unique,
        nominal_candidate_cells=sum(2 ** len(z) for z in options),
        reachable_candidate_cells=sum(leaves(z) for z in options),
        candidate_cells=sum(leaves(z) for z in options),
        support_rows=k * sum(map(len, allaxes)),
        reused_fits=sum(z in roles for z in ("S0", "S1")),
        global_fits=sum(len(z) == 0 for z in used),
        stump_fits=sum(len(z) == 1 for z in used),
        pair_fits=sum(len(z) == 2 for z in used),
        candidate_objective_rows=k * len(used),
        grouped_loss_row_offsets=k * 11 * len(used),
        exact_leaf_score_rows=sum(fits[z].exact_rows for z in used),
        penalty_terms=cells,
        scored_leaf_offset_options=cells * 11,
        comparison_four_cell_nominees_ranked=len(full),
        comparison_eligible_rows_filtered=len(valid),
        peak_group_workspace_bytes=tmp,
    )
    assert note.get("returned_metadata_bytes", 0) > 0
    assert all(
        (key == "returned_metadata_bytes" or w[key] == val) for key, val in note.items()
    ), (
        arm,
        {
            k: (v, w[k])
            for k, v in note.items()
            if k != "returned_metadata_bytes" and v != w[k]
        },
    )
    assert all(not val or key in note for key, val in w.items())
    return len(note) - 1


def custody():
    from zipfile import ZipFile

    locks = {}
    for n in (
        "protocol_lock.json",
        "source/source_lock.json",
        "source/capture_implementation.json",
        "source/implementation_lock.json",
        "implementation_lock.json",
        "service_analysis_lock.json",
    ):
        doc = read(HERE / n)
        locks[n] = digest(HERE / n)
        for field, files in doc.items():
            if field == "sha256" or field.endswith("_sha256"):
                if isinstance(files, dict):
                    for member, pin in files.items():
                        target = (
                            ROOT / member
                            if member.startswith("research/")
                            else HERE / Path(n).parent / member
                        )
                        assert digest(target) == pin, (n, member)
    assert (
        locks["implementation_lock.json"]
        == "718dbfceef1e2fba7413b65ac4e479e6aa9b00c2cdb547e0f0ea71c11baa2e5d"
    )
    assert (
        locks["source/implementation_lock.json"]
        == "43efeb118fe8a0e3bf394092085de622e3564b1b6d169aea88c7cc00e21380b0"
    )
    lock = read(HERE / "implementation_lock.json")
    pack = HERE / "execution_files.zip"
    assert digest(pack) == lock["package_sha256"]
    with ZipFile(pack) as z:
        members = set(z.namelist())
        pins = set(lock["sha256"])
        assert set(lock["runtime_modules"]) <= members <= pins
        separately_bound = {
            v.HERE / "fremont/panels.csv.gz",
            p.HERE / "fremont/panels.csv.gz",
            HERE / "source/census.json",
            HERE.parent / "prototype/shared_model.zip",
        }
        separately_bound.update(
            HERE / "source" / name / fn
            for name in SITES
            for fn in ("feedback.csv.gz", "assessment.csv.gz", "day_mask.csv")
        )
        assert pins - members == {
            str(path.relative_to(ROOT)) for path in separately_bound
        }
        for k in z.namelist():
            assert sha(z.read(k)) == lock["sha256"][k]
    chain = [
        read(HERE / "protocol_lock.json")["locked_utc"],
        read(HERE / "source/capture_implementation.json")["sealed_utc"],
        read(HERE / "source/broadway/source_receipt.json")["preserved_utc"],
        read(HERE / "source/census.json")["published_utc"],
        read(HERE / "source/implementation_lock.json")["sealed_utc"],
        lock["locked_utc"],
    ]
    assert chain == sorted(chain)
    for site in SITES:
        assert chain[-1] < read(HERE / site / "execution_receipt.json")["started_utc"]
    assert read(PREV.parent / "verification.json")["verifier_sha256"] == digest(PREV)
    return locks


def masking_canary(site, assessed, feedback):
    """Invert every known, deliberately hidden scored bit and regenerate the complete release tape."""
    from dataclasses import replace

    changed = []
    flips = Counter()
    for t, b in enumerate(assessed):
        y = b.y.copy()
        if t >= WARM:
            keep_a = np.array([day(site, z) for z in b.dates]) & (y[:, 0] >= 0)
            keep_b = y[:, 1] >= 0
            y[keep_a, 0] = 1 - y[keep_a, 0]
            y[keep_b, 1] = 1 - y[keep_b, 1]
            flips["hidden_A"] += int(keep_a.sum())
            flips["hidden_B"] += int(keep_b.sum())
        changed.append(replace(b, y=y))
    alternate = supplied(site, changed)
    for a, b in zip(feedback, alternate, strict=True):
        assert (
            a.dates == b.dates
            and np.array_equal(a.y, b.y)
            and np.array_equal(a.counts, b.counts)
            and np.array_equal(a.a, b.a)
        )
    assert min(flips.values()) > 0
    return dict(
        flipped_original_assessment_bits=flips,
        identical_monthly_release_arrays=len(alternate),
    )


def verify_site(name):
    site = SITES[name]
    d = HERE / name
    v.configure(site)
    assess, source_proof, *_ = source(site)
    feedback = supplied(site, assess)
    panels, combined, blocks, native, models = original_models(site, feedback)
    events, details = inspect_events(site, feedback, blocks, panels, native)
    scores = outcomes(site, d, assess, combined)
    mechanisms = service(site, assess, blocks, details)
    mechanisms["matched"] = counterfactuals(site, assess, blocks, details, panels)
    costs = resources(site, feedback, blocks, details, native)
    receipt = read(d / "execution_receipt.json")
    check_values(
        receipt,
        status="passed",
        site=name,
        protocol_lock_sha256=digest(HERE / "protocol_lock.json"),
        implementation_lock_sha256=digest(HERE / "implementation_lock.json"),
        intended_warm_hours=sum(len(b.y) for b in feedback[:WARM]),
        intended_scored_hours=sum(len(b.y) for b in feedback[WARM:]),
    )
    for fn, val in receipt["sha256"].items():
        assert digest(d / fn) == val
    return dict(
        site=name,
        source=source_proof,
        input_separation=masking_canary(site, assess, feedback),
        original_models=models,
        events=events,
        scores=scores,
        mechanism=mechanisms,
        work=costs,
        execution_receipt_sha256=digest(d / "execution_receipt.json"),
        results_sha256=digest(d / "results.json"),
    )


def verify():
    from concurrent.futures import ProcessPoolExecutor

    pins = custody()
    with ProcessPoolExecutor(max_workers=len(SITES)) as pool:
        sites = {z["site"]: z for z in pool.map(verify_site, SITES)}
    for name, z in sites.items():
        d = HERE / name
        rec = read(d / "reproduction.json")
        check_values(
            rec,
            status="passed",
            verified=True,
            site=name,
            original_receipt_sha256=z["execution_receipt_sha256"],
            byte_identical_files=len(rec["sha256"]),
        )
        for fn, val in rec["sha256"].items():
            assert digest(d / fn) == val
        assert (
            read(d / "standalone_costs.json")["execution_receipt_sha256"]
            == z["execution_receipt_sha256"]
        )
        for c in CLOCKS:
            assert set(rec["repriced"][c]) == set(COMPETITORS)
            assert all(
                r["median_scored_issue_us_per_hour"] > 0
                and r["median_scored_release_us_per_hour"] > 0
                for r in rec["repriced"][c].values()
            )
        z["reproduction"] = dict(
            sha256=digest(d / "reproduction.json"), files=len(rec["sha256"])
        )
    aggregate = read(HERE / "reproduction.json")
    assert set(aggregate["sites"]) == set(SITES) and aggregate["verified"]
    for name, site in sites.items():
        assert site["reproduction"]["sha256"] in aggregate["sites"][name].values()
    assert (
        sum(s["reproduction"]["files"] for s in sites.values())
        == aggregate["byte_identical_artifacts"]
    )
    return dict(
        status="passed",
        reproduction_sha256=digest(HERE / "reproduction.json"),
        verifier_sha256=digest(Path(__file__)),
        prior_verifier_sha256=digest(PREV),
        locks=pins,
        physical_certificate=certificate(),
        fixtures=fixtures(),
        sites=sites,
        scope="The source, eligibility, original forecasts, joint lifts, clocks, live and detached nominees, counterfactual gains, service, scores, missing completions and work counters were independently reconstructed. Original wall/CPU clocks, Python object metadata and allocator readings are measured natively. Their pricing boundaries, arithmetic and retained receipts were checked.",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fixtures-only",
        action="store_true",
        help="Verify only the fabricated rare-region grammar and release paths.",
    )
    parser.add_argument(
        "--output", type=Path, help="Write the deterministic verification JSON."
    )
    args = parser.parse_args()
    payload = (
        json.dumps(
            fixtures() if args.fixtures_only else verify(),
            ensure_ascii=False,
            allow_nan=False,
            indent=2,
        )
        + "\n"
    )
    if args.output:
        args.output.write_text(payload)
    else:
        print(payload, end="")
