"""Independent two-site observation, original release, literal switch and utility verification."""

import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack
import csv
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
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
PREV = ROUND.parent / "round_22/evaluation/verify.py"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


assert (
    digest(PREV) == "d1614f0906d26f3e38251ec61dff4994d346770c68ada42f64c8c5d1ee764ad8"
)
spec = importlib.util.spec_from_file_location("r23_independent22", PREV)
v = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = v
spec.loader.exec_module(v)
r21 = v.r21
r19 = v.r19
r20 = v.r20
r12 = v.r12
sha, encoded, compact = v.sha, v.encoded, v.compact
check_values, subset, close, read = v.check_values, v.subset, v.close, v.read
CODES, GRID, BITS = v.CODES, v.GRID, v.BITS
ZERO = v.ZERO
WARM = SCORE = 24
CLOCKS = v.CLOCKS
SCENARIOS = ("permanent",)
ARMS = (
    "guarded",
    "unguarded",
    "bank",
    "root",
    "immediate",
    "base",
    "pooled",
    "month",
    "rolling",
)
MODES = ARMS[:-3]
fsum = math.fsum


@dataclass(frozen=True)
class Site:
    name: str
    resource: str
    start: int
    fields: tuple

    @property
    def peers(self):
        return self.fields[2:4]


SITES = {
    "fremont": Site(
        "fremont",
        "65db-xm6k",
        2013,
        ("date", "fremont_bridge", "fremont_bridge_sb", "fremont_bridge_nb"),
    ),
    "thomas": Site(
        "thomas",
        "t8i6-tipf",
        2022,
        (
            "time",
            "thomas_st_overpass",
            "pedestrian_northbound",
            "pedestrian_southbound",
            "bicyclist_northbound",
            "bicyclist_southbound",
        ),
    ),
}


def day(site, d):
    return (
        hashlib.sha256(
            f"R23-A|{site.resource}|{d.date().isoformat()}".encode()
        ).digest()[0]
        < 64
    )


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


def shared_histories(runs, hashes):
    out = {}
    for (scenario, c), r in runs.items():
        g, u = (r.paths[k] for k in ("guarded", "unguarded"))
        orig = {x["origin"]: x for x in u.reviews}
        first = next(
            (
                t
                for t in range(r.cut, len(r.months))
                if v.served(r, "guarded", t) != v.served(r, "unguarded", t)
            ),
            None,
        )
        for t in range(first if first is not None else len(r.months)):
            for k in ("arm_sha256", "arm_m_sha256"):
                assert (
                    hashes[scenario, c, t][k]["guarded"]
                    == hashes[scenario, c, t][k]["unguarded"]
                )
        same = []
        changed = []
        for z in g.reviews:
            t = z["origin"]
            y = orig.get(t)
            if y is None or (z["inc"], z["parent"], z["challenger"]) != (
                y["inc"],
                y["parent"],
                y["challenger"],
            ):
                continue
            assert (z["used"], z["sent"], z["closed"], z["terminal"]) == (
                y["used"],
                y["sent"],
                y["closed"],
                y["terminal"],
            )
            if z["rank"]["edit"] == "split":
                assert z["decisions"] == y["decisions"]
            same.append(t)
            if z["decision"] != y["decision"]:
                changed.append(t)
        out[c] = dict(
            common_closures=same,
            common_origins_with_different_disposition=changed,
            first_different_effective_tree=first,
        )
    return out


DESIGNS = ("a", "exclusive")
SIDE = ()


def configure(site):
    global SIDE
    SIDE = site.peers
    """The pinned R22 verification routines run against each site's declared vocabulary."""

    def mapped(note, **fields):
        def convert(z):
            return (
                {
                    (
                        "a_" + k[6:]
                        if k
                        in (
                            "north_known",
                            "north_busy",
                            "north_missing",
                            "north_updates",
                        )
                        else k
                    ): convert(val)
                    for k, val in z.items()
                }
                if isinstance(z, dict)
                else z
            )

        check_values(note, **convert(fields))

    v.check_values = mapped
    v.WARM = WARM
    v.SCORE = SCORE
    v.ARMS = ARMS
    v.MODES = MODES
    v.GATES = ("guarded", "unguarded", "root")
    v.HERE = HERE
    v.ROUND = ROUND
    v.ROOT = ROOT
    v.shared_histories = shared_histories
    v.DIRECTIONS = site.peers
    v.SIDE = site.peers
    v.audit_day = lambda d: day(site, d)


def replay(blocks, gap, cut=WARM):
    m, h = r21.calendars(blocks, gap)
    arrived = m[: cut - gap + 1]
    root = r21.fit(r21.Surface(arrived, "a", True), ZERO, "refit")
    paths = {
        a: v.Policy(a, root["winner"])
        for a in ("guarded", "unguarded", "root", "immediate")
    }
    predictions = []
    scalars = []
    bank = {}
    surfaces = {}
    candidates = {}
    for t, b in enumerate(m):
        if t - gap >= cut:
            for head in paths.values():
                head.release(m[t - gap], t, False)
        q = b.cal.copy()
        x = b.rates.copy()
        if t < cut:
            q.update(dict.fromkeys(MODES, b.q))
            x.update(dict.fromkeys(MODES, b.direct))
        else:
            surface = surfaces[t] = r21.Surface(m[t - gap - 3 : t - gap + 1], "a")
            cache = candidates[t] = {}
            for a, head in paths.items():
                q[a] = head.issue(t, b, surface, cache)
                x[a] = r21.direct_pr(b, head.current)
            q["bank"], bank[t], x["bank"] = r21.fixed_bank(b, surface)
        predictions.append(q)
        scalars.append(x)
    for t in range(len(m) - gap, len(m)):
        for head in paths.values():
            head.release(m[t], t + gap, True)
    return SimpleNamespace(
        months=m,
        history=arrived,
        calstate=h,
        forecasts=predictions,
        scalars=scalars,
        warm=root["winner"],
        root_rank=root,
        tree=root["winner"],
        greedy=[],
        paths=paths,
        bank=bank,
        cut=cut,
        gap=gap,
        surfaces=surfaces,
        candidates=candidates,
    )


def original_format(m, tr):
    """Round once in the archived binary64 odds representation, including exact base identity."""
    k = r19.routing(tr)
    a = m.direct.copy()
    mask = k != r19.ZERO
    product = a[mask] * np.exp(GRID[k[mask]])
    a[mask] = product / ((1.0 - a[mask]) + product)
    joint = m.aux.copy()
    change = a != joint[:, 1] + joint[:, 3]
    joint[change] = r21.lift(a[change], joint[change])
    return a[m.block.cells], joint[m.block.cells]


def literal(run, order, k):
    """Start at deployment for every hybrid and carry the outstanding review through each switch."""
    prefix, continuation = order
    h = v.Policy(prefix, run.warm)
    shape = []
    release_choices = {}
    states = []
    for absolute, b in enumerate(run.months[run.cut :], run.cut):
        pos = absolute - run.cut + 1
        h.arm = prefix if pos <= k else continuation
        due = absolute - run.gap
        if due >= run.cut:
            h.release(run.months[due], absolute, False)
        if due in h.settled and h.settled[due]["stop"]:
            v0 = h.stages[due]
            release_choices[pos] = dict(
                role=v.ROLE[v0["decision"]],
                origin=v0["origin"],
                edit=v0["rank"]["edit"],
            )
        h.issue(absolute, b, run.surfaces[absolute], run.candidates[absolute])
        shape.append(h.current)
        pending = h.active
        outstanding = tuple(
            (
                stage,
                h.stages[stage]["origin"],
                h.stages[stage]["inc"],
                h.stages[stage]["parent"],
                h.stages[stage]["challenger"],
            )
            for stage in range(max(run.cut, absolute - run.gap + 1), absolute + 1)
            if stage in h.stages
        )
        review = (
            None
            if pending is None
            else (
                pending["origin"],
                pending["inc"],
                pending["parent"],
                pending["challenger"],
                tuple(pending["sent"]),
                tuple(pending["used"]),
                pending["information"],
                pending["gain"],
                pending.get("increment"),
                pending.get("parent_gain"),
            )
        )
        states.append((h.current, review, outstanding))
    for t in range(len(run.months) - run.gap, len(run.months)):
        h.release(run.months[t], t + run.gap, True)
    return shape, release_choices, states


def all_switches(site, run, assessment):
    cut = run.cut
    n = len(run.months) - cut

    @lru_cache(None)
    def price(j, tree):
        b = assessment[cut + j]
        m = run.months[cut + j]
        p, q = original_format(m, tree)
        y = b.y[:, 0]
        choose = np.asarray([day(site, d) for d in b.dates], bool)
        ok = y >= 0

        def binary(selection):
            return [
                fsum(-np.log1p(-p[selection & (y == 0)])),
                fsum(-np.log(p[selection & (y == 1)])),
            ]

        return dict(
            loss=binary(choose),
            all=binary(ok),
            n=int((ok & choose).sum()),
            class_n=[int(((y == z) & choose).sum()) for z in (0, 1)],
            direct=sha(encoded(p)),
            joint=sha(encoded(q)),
            bytes=encoded(p),
            joint_bytes=encoded(q),
        )

    summary = {}
    arrays = {}
    for prefix, other in [("guarded", "unguarded"), ("unguarded", "guarded")]:
        paths = []
        work = Counter()
        rows = []
        for k in range(n + 1):
            trees, choices, states = literal(run, (prefix, other), k)
            metrics = [price(j, tr) for j, tr in enumerate(trees)]
            paths.append(
                SimpleNamespace(
                    trees=trees, choices=choices, states=states, metrics=metrics
                )
            )
            work["literal_issued_blocks"] += n
            work["literal_path_months"] += 1
        for j in range(n):
            tr0 = v.served(run, other, cut + j)
            tr1 = v.served(run, prefix, cut + j)
            assert paths[0].trees[j] == tr0 and paths[-1].trees[j] == tr1
        sign = 1 if prefix == "guarded" else -1

        def dif(a, b, k):
            return (np.asarray(a[k]) - np.asarray(b[k])) * sign

        for t, (a, b) in enumerate(zip(paths, paths[1:])):
            assert a.states[:t] == b.states[:t]
            same = a.states[t] == b.states[t]
            if same:
                assert a.states[t:] == b.states[t:] and a.trees[t:] == b.trees[t:]
            diff = np.asarray(
                [dif(x, y, "loss") for x, y in zip(a.metrics, b.metrics, strict=True)]
            )
            allv = np.asarray(
                [dif(x, y, "all") for x, y in zip(a.metrics, b.metrics, strict=True)]
            )
            assert np.all(diff[:t] == 0) and np.all(allv[:t] == 0)
            pchange = [
                cut + j
                for j in range(t, n)
                if a.metrics[j]["direct"] != b.metrics[j]["direct"]
            ]
            assert not (same and pchange)
            rows.append(
                dict(
                    position=t + 1,
                    effective_block=cut + t,
                    state_equal=same,
                    previous=a.choices.get(t + 1),
                    next=b.choices.get(t + 1),
                    changed_blocks=pchange,
                    horizon=diff.sum(axis=1).tolist(),
                    classes=diff.tolist(),
                    all_classes=allv.tolist(),
                    first3=math.fsum(diff[t : t + 3].ravel()),
                    later=math.fsum(diff[t + 3 :].ravel()),
                    full=math.fsum(diff[t:].ravel()),
                    low=fsum(diff[:, 0]),
                    high=fsum(diff[:, 1]),
                )
            )
        endpoint = np.asarray(
            [
                dif(x, y, "loss")
                for x, y in zip(paths[0].metrics, paths[-1].metrics, strict=True)
            ]
        )
        cs = np.sum([z["classes"] for z in rows], axis=0)
        np.testing.assert_allclose(cs, endpoint, rtol=0, atol=5e-11)
        summary[prefix] = dict(
            work=dict(work),
            branching_issues=[
                z["effective_block"] for z in rows if not z["state_equal"]
            ],
            changed_forecast_switches=[
                z["effective_block"] for z in rows if z["changed_blocks"]
            ],
            first3=fsum(z["first3"] for z in rows),
            later=fsum(z["later"] for z in rows),
            endpoint=float(np.sum(endpoint)),
            class_endpoint=endpoint.sum(axis=0).tolist(),
            rows=rows,
        )
        arrays[prefix] = paths
    close(summary["guarded"]["endpoint"], summary["unguarded"]["endpoint"], 2e-9)
    return summary, arrays


def source(site):
    store = HERE / "source" / site.name
    previous = ROUND.parent / "round_17/evaluation/source"
    receipt = read(store / "source_receipt.json")
    start = datetime(site.start, 1, 1)
    cut = datetime(site.start + 2, 1, 1)
    end = datetime(site.start + 4, 1, 1)
    if site.name == "thomas":
        pinned = read(previous / "source_receipt.json")
        raw_file = previous / "thomas_st_2022_2025.csv.gz"
    else:
        pinned = receipt
        raw_file = (
            ROOT / pinned["archive"] if pinned["status"] != "unavailable" else None
        )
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
        if site.name == "fremont":
            u = urlparse(receipt["query_url"])
            assert (
                u.hostname in ("cos-data.seattle.gov", "data.seattle.gov")
                and u.path == "/resource/65db-xm6k.csv"
            )
            assert parse_qs(u.query) == {
                "$select": [",".join(site.fields)],
                "$where": [
                    "date >= '2013-01-01T00:00:00' AND date < '2017-01-01T00:00:00'"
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
                    if site.name == "fremont"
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
    assert len(mo) == 48 and len(held) == 731
    with (store / "day_mask.csv").open(newline="") as f:
        rd = csv.reader(f)
        assert next(rd) == ["date", "sha256", "first_byte", "A_held_out"]
        for (date, bit), row in zip(held.items(), rd, strict=True):
            h = sha(f"R23-A|{site.resource}|{date}".encode())
            assert row == [date, h, str(int(h[:2], 16)), str(int(bit))]
    coverage = json.loads(gzip.decompress((store / "coverage.json.gz").read_bytes()))
    census = read(store.parent / "census.json")["sites"][site.name]
    tokens = census["columns"]
    for name, value in census["files_sha256"].items():
        assert digest(store / name) == value
    check_values(
        census,
        resource=site.resource,
        ordered_native_fields=list(site.fields),
        target_dates=len(held),
        audit_days=sum(held.values()),
        raw_sha256=pinned.get("raw_response_sha256"),
    )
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
        assert (
            coverage["transport"]
            == census["transport"]
            == {tr_keys.get(k, k): x for k, x in transport.items()}
        )
    nper = 0
    for kind, periods in coverage["periods"].items():
        assert list(sorted(periods)) == list(sorted(census["period_values"][kind]))
        for k, z in periods.items():
            actual = {name: published[k][name] for name in tokens}
            assert (
                z == actual
                and [actual[name] for name in tokens]
                == census["period_values"][kind][k]
            )
            assert not (set(published[k]) - set(tokens))
            nper += 1
    assert nper == len(published)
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
    if site.name == "thomas":
        assert (
            (ROOT / receipt["archive"]).resolve() == raw_file.resolve()
            and receipt["retrieval_this_round"] is False
            and receipt["raw_response_sha256"] == pinned["raw_response_sha256"]
        )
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


def calibration(rec, p, y, eligible):
    known = eligible & (y >= 0)
    P = p[known]
    Y = y[known]
    N = len(P)

    def stats(q, b):
        n = len(q)
        total = fsum(q)
        busy = int(b.sum())
        error = fsum((q - b) ** 2)
        return dict(
            n=n,
            busy=busy,
            expected_busy=total,
            event_rate=v.rate(busy, n),
            mean_forecast=v.rate(total, n),
            signed_calibration_error=v.rate(total - busy, n),
            brier_numerator=error,
            brier=v.rate(error, n),
        )

    check_values(rec, **stats(P, Y))
    ece = []
    for j, off in enumerate(rec["bins"]):
        m = (P >= j / 10) & (P < (j + 1) / 10)
        r = stats(P[m], Y[m])
        numerator = abs(r["expected_busy"] - r["busy"])
        z = numerator / N if N else 0.0
        check_values(
            off, **r, index=j, lower=j / 10, upper=(j + 1) / 10, ece_contribution=z
        )
        ece.append(z)
    assert len(ece) == 10
    check_values(rec, ece=fsum(ece) if N else None)


def fixtures():
    rng = np.random.default_rng(220925)
    blocks = []
    assess = []
    cells = np.arange(72, dtype=int)
    site = SITES["fremont"]
    start = datetime(2013, 1, 1, tzinfo=r12.SEATTLE)
    for t in range(30):
        n = 20 * np.ones(72, int)
        chance = (
            0.08
            + (0.45 if t < 8 else 0.3) * BITS[:, 23]
            + (0.05 if t < 8 else 0.35) * BITS[:, 14]
        )
        positive = rng.binomial(n, chance)
        a = np.column_stack((n - positive, positive))
        ys = []
        for i in cells:
            first = np.arange(n[i]) < positive[i]
            second = np.zeros(n[i], np.int8) if t < 8 else np.full(n[i], -1, np.int8)
            ys.extend(np.column_stack((first, second)))
        y = np.asarray(ys, np.int8)
        latent = y.copy()
        if t in (17, 18):
            y[:] = -1
            a.fill(0)
        cell = np.repeat(cells, n)
        dates = tuple(start + timedelta(hours=t * 1440 + j) for j in range(len(cell)))
        blocks.append(
            r21.Block(2010 * 12 + t, dates, cell, y, r19.complete_counts(cell, y), a)
        )
        assess.append(r21.Assessment(2010 * 12 + t, dates, cell, latent, latent == 0))
    r = replay(blocks, 2, 8)
    z, paths = all_switches(site, r, assess)
    for order, name in [("guarded", "unguarded"), ("unguarded", "guarded")]:
        assert (
            z[order]["work"]["literal_path_months"] == 23
            and len(z[order]["rows"]) == 22
        )
        for prefix, p in enumerate(paths[order]):
            assert p.trees[:prefix] == paths[order][-1].trees[:prefix]
            assert p.states[:prefix] == paths[order][-1].states[:prefix]
            assert paths[order][0].trees == paths[name][-1].trees
        assert z[order]["first3"] > 0 and z[order]["endpoint"] < 0
    return {
        k: {key: item for key, item in t.items() if key != "rows"} for k, t in z.items()
    }


def datekeys(fields, stamps):
    return [
        [
            hashlib.sha256(f"BGT-R15-allocation-v1|{dt}|{side}".encode()).digest()
            for side in fields
        ]
        for dt in stamps
    ]


def plan(design, q, m, stamps, key):
    a = design == "a"
    n = len(m)
    d = (
        np.zeros(n, np.int8)
        if a
        else np.asarray(
            [
                int(p[2] > p[1] or p[2] == p[1] and h[1] < h[0])
                for p, h in zip(q, key, strict=True)
            ],
            np.int8,
        )
    )
    z = m if a else q[np.arange(n), 1 + d]
    order = sorted(range(n), key=lambda i: (-z[i], key[i][d[i]], stamps[i], SIDE[d[i]]))
    ix = np.asarray(order[: n // 10], int)
    slots = np.full(n, -1, np.int8)
    slots[ix] = d[ix]
    boundary = z[ix[-1]] if len(ix) else None
    n_tie = int((z[ix] == boundary).sum()) if len(ix) else 0
    return (
        slots,
        ix,
        z,
        dict(
            ranked_hours=n,
            budget=len(ix),
            within_hour_direction_ties=0 if a else int((q[:, 1] == q[:, 2]).sum()),
            boundary_tied_selected=n_tie,
            boundary_tied_unselected=int((z == boundary).sum()) - n_tie
            if len(ix)
            else 0,
        ),
    )


def payoff(slots, design):
    if design == "exclusive":
        return r19.payoff(slots, False)
    return (slots[:, None] == 0) * np.array([0, 1, 0, 1], int)[None, :]


def loss_a(m):
    return np.column_stack((-np.log1p(-m), -np.log(m)))


def rate(x, n):
    return x / n if n else None


def a_check(rec, loss, y, select):
    known = y >= 0
    used = known & select
    i = np.flatnonzero(used)
    v = fsum(loss[i, y[i]])
    n = len(i)
    un = select & ~known
    lo = v + fsum(loss[un].min(axis=1))
    hi = v + fsum(loss[un].max(axis=1))
    check_values(
        rec,
        intended=int(select.sum()),
        valid=n,
        missing=int(un.sum()),
        observed_nats=v if n else None,
        additive_nats=v,
        nats_per_valid=rate(v, n),
        lower_nats=lo,
        upper_nats=hi,
    )
    for j, k in enumerate(("quiet", "busy")):
        mask = select & (y == j)
        num = int(mask.sum())
        x = fsum(loss[mask, j])
        check_values(
            rec["by_class"][k],
            n=num,
            nats=x if num else None,
            additive_nats=x,
            nats_per_valid=rate(x, num),
        )


def score_check(rec, q, m, slots, y, hold, ref=None):
    paired = ref is not None
    full = (y >= 0).all(axis=1)
    target = y[:, 0]
    state = y[:, 0] + 2 * y[:, 1]
    f = r19.possible(y)
    n = len(target)
    if paired:
        qq, mm, other = ref
        L = loss_a(mm) - loss_a(m)
        J = np.log(q) - np.log(qq)
        check_values(
            rec,
            changed_a=int((m != mm).sum()),
            materially_changed_a=int((abs(m - mm) > 1e-12).sum()),
            changed_joint=int((q != qq).any(axis=1).sum()),
        )
    else:
        L = loss_a(m)
        J = -np.log(q)
    for tag, select in [
        ("all", np.ones(n, bool)),
        ("withheld", hold),
        ("nonwithheld", ~hold),
    ]:
        a_check(rec["a"][tag], L, target, select)
    ix = np.flatnonzero(full)
    value = fsum(J[ix, state[ix]])
    lo, hi, _, _ = r19.sharp(J, f)
    check_values(
        rec["joint"],
        complete=len(ix),
        observed_nats=value if len(ix) else None,
        additive_nats=value,
        nats_per_complete=rate(value, len(ix)),
        lower_nats=lo,
        upper_nats=hi,
    )
    for design in DESIGNS:
        a = slots[design]
        p = payoff(a, design)
        known = (target >= 0) if design == "a" else full
        z = np.maximum(target, 0) if design == "a" else state
        out = rec["schedules"][design]
        valid_a = (a >= 0) & known
        if paired:
            b = other[design]
            left = a >= 0
            right = b >= 0
            delta = p - payoff(b, design)
            low = np.where(f, delta, 2).min(axis=1)
            high = np.where(f, delta, -2).max(axis=1)
            ix = np.flatnonzero((left | right) & known)
            g = int(delta[ix, z[ix]].sum())
            cats = {
                "same_slot": left & (a == b),
                "opposite_shared_hour": left & right & (a != b),
                "first_only_hour": left & ~right,
                "second_only_hour": right & ~left,
            }
            check_values(
                out,
                shared_slot=int(cats["same_slot"].sum()),
                opposite_on_shared=int(cats["opposite_shared_hour"].sum()),
                shared_hour=int((left & right).sum()),
                first_only_hours=int(cats["first_only_hour"].sum()),
                second_only_hours=int(cats["second_only_hour"].sum()),
                observed_valid_selected_union=len(ix),
                has_observed_valid_selected_union=bool(len(ix)),
                additive_observed_hit_gain=g,
                observed_hit_gain=g if len(ix) else None,
                lower=int(low.sum()),
                upper=int(high.sum()),
            )
            for key, mask in cats.items():
                iv = np.flatnonzero(mask & known)
                check_values(
                    out["parts"][key],
                    hours=int(mask.sum()),
                    complete=len(iv),
                    observed_sum=int(delta[iv, z[iv]].sum()),
                    lower=int(low[mask].sum()),
                    upper=int(high[mask].sum()),
                )
            for j, d in enumerate(SIDE):
                l = a == j
                r = b == j
                delt = payoff(np.where(l, a, -1), design) - payoff(
                    np.where(r, b, -1), design
                )
                lo, hi, *_ = r19.sharp(delt, f)
                iv = np.flatnonzero((l | r) & known)
                g = int(delt[iv, z[iv]].sum())
                check_values(
                    out["by_direction"][d],
                    shared=int((l & r).sum()),
                    first_only=int((l & ~r).sum()),
                    second_only=int((r & ~l).sum()),
                    observed_targets=len(iv),
                    observed_hits_gain=g if len(iv) else None,
                    additive_observed_gain=g,
                    lower=lo,
                    upper=hi,
                )
        else:
            low = np.where(f, p, 2).min(axis=1)
            high = np.where(f, p, -2).max(axis=1)
            for order, zz in [
                (None, out["all"]),
                *[(d, out["by_direction"][name]) for d, name in enumerate(SIDE)],
            ]:
                selected = a >= 0 if order is None else a == order
                iv = np.flatnonzero(selected & valid_a)
                j = np.flatnonzero(selected)
                g = int(p[iv, z[iv]].sum())
                ex = m[j] if design == "a" else q[j, 1 + a[j]]
                check_values(
                    zz,
                    shifts=len(j),
                    valid_shifts=len(iv),
                    partial_or_unknown=len(j) - len(iv),
                    observed_hits=g if len(iv) else None,
                    additive_observed_hits=g,
                    hit_rate=rate(g, len(iv)),
                    identified_hits=int(low[j].sum()),
                    identified_zero=int((high[j] == 0).sum()),
                    possible_hits=int(high[j].sum()),
                    unresolved=int((low[j] != high[j]).sum()),
                    expected_hits=fsum(ex),
                )


def outcomes(site, directory, assessment, blocks, original):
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
                loss = (loss_a(m["unguarded"]) - loss_a(m["guarded"]))[:, [0, 1, 0, 1]]
                joint = np.log(q["guarded"]) - np.log(q["unguarded"])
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
                            payoff(ac[k, "guarded"], k) - payoff(ac[k, "unguarded"], k),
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
                        stats["within_view_pairs"] += 1
                prim[s][c] = {
                    k: dict(
                        report["all"]["comparisons"]["guarded_vs_" + k]["a"]["withheld"]
                    )
                    for k in (
                        "unguarded",
                        "root",
                        "bank",
                    )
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


def tiny_digest(tag, j, *arrays):
    h = hashlib.sha256(tag.encode() + b"\0" + j.to_bytes(4, "little", signed=True))
    for value in arrays:
        h.update(value)
    return h.hexdigest()


def path_sha(hashes):
    return sha(b"".join(bytes.fromhex(x) for x in hashes))


def diagnostic_gain(m):
    z, o = m["loss"]
    z2, o2 = m["all"]
    return dict(
        held_zero=z, held_one=o, held=z + o, all_zero=z2, all_one=o2, all=z2 + o2
    )


def native_search(run, prefix, k, expect):
    # Byte-verification is supplementary to the independently fitted trees and forecasts.
    src = ROUND.parent / "round_22/prototype/gate_head.py"
    assert (
        digest(src)
        == read(ROUND.parent / "round_22/prototype/model_lock.json")["sha256"][
            str(src.relative_to(ROOT))
        ]
    )
    if "r23_byte_engine" not in sys.modules:
        spec = importlib.util.spec_from_file_location("r23_byte_engine", src)
        native = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = native
        spec.loader.exec_module(native)
    native = sys.modules["r23_byte_engine"]
    h = native.GateHead(26, prefix, run.gap, run.cut)
    other = "unguarded" if prefix == "guarded" else "guarded"
    hashes = []
    for t, b in enumerate(run.months):
        if t >= run.cut:
            h._engine.policy = prefix if t - run.cut + 1 <= k else other
        if t >= run.gap:
            h.release(t - run.gap, run.months[t - run.gap].block.y)
        cells = b.block.cells
        p = h.issue(t, b.aux[cells], BITS[cells], m=b.direct[cells])
        if t >= run.cut:
            j = t - run.cut
            assert r19.treeval(p.tree) == expect.trees[j]
            assert (
                sha(encoded(p.a_probabilities)) == expect.metrics[j]["direct"]
                and sha(encoded(p.probabilities)) == expect.metrics[j]["joint"]
            )
            rank = json.dumps(
                p.ranking,
                sort_keys=True,
                separators=(",", ":"),
                default=lambda x: x.item(),
            ).encode()
            hashes.append(tiny_digest("search", t, rank))
    for t in range(len(run.months) - run.gap, len(run.months)):
        h.release(t, run.months[t].block.y, terminal=True)
    return hashes


def compact_engine(result, run, assessment, site, original=None):
    summaries, paths = all_switches(site, run, assessment)
    proof = Counter()
    n = len(run.months) - run.cut
    seen_native = {}
    total_changed = total_visits = 0
    tags = list(diagnostic_gain(paths["guarded"][0].metrics[0]))

    def signature(path):
        return [
            tiny_digest(
                "forecast",
                j + run.cut,
                np.asarray(
                    np.frombuffer(z["joint_bytes"], dtype=">f8"), dtype="<f8"
                ).tobytes(),
                np.asarray(
                    np.frombuffer(z["bytes"], dtype=">f8"), dtype="<f8"
                ).tobytes(),
            )
            for j, z in enumerate(path.metrics)
        ]

    for actor in ("guarded", "unguarded"):
        p = paths[actor][-1]
        ids = range(run.cut, run.cut + n)
        native = result["native"][actor]
        hs = signature(p)
        assert (
            hs == native["issue_hashes"]
            and list(ids) == native["issue_ids"]
            and [r19.treeval(t) for t in native["trees"]] == p.trees
        )
        if original is not None:
            for j, t in enumerate(ids):
                eq, em = original[t]
                assert (
                    sha(encoded(eq[actor])) == p.metrics[j]["joint"]
                    and sha(encoded(em[actor])) == p.metrics[j]["direct"]
                )
                proof["native_forecasts_authenticated_to_original"] += 1
        sr = native_search(run, actor, n, p)
        proof["literal_native_search_replays"] += 1
        assert (
            sr == native["search_hashes"]
            and path_sha(sr) == native["search_sha256"]
            and path_sha(hs) == native["path_sha256"]
        )
        seen_native[actor] = sr
        for metric in tags:
            np.testing.assert_allclose(
                native["metrics"][metric],
                [diagnostic_gain(m)[metric] for m in p.metrics],
                rtol=0,
                atol=2e-9,
            )
    for actor, other, label in [
        ("guarded", "unguarded", "G_prefix"),
        ("unguarded", "guarded", "U_prefix"),
    ]:
        group = result["orders"][label]
        ps = paths[actor]
        ss = summaries[actor]
        prev = seen_native[other]
        check_values(
            group,
            prefix_rule=actor,
            continuation_rule=other,
            baseline_sha256=path_sha(signature(ps[0])),
            baseline_search_sha256=path_sha(prev),
        )
        total_metrics = Counter()
        for j, (event, row) in enumerate(
            zip(group["switches"], ss["rows"], strict=True)
        ):
            t = run.cut + j
            changed = not row["state_equal"]
            after = ps[j + 1]
            before = ps[j]
            H = signature(after)
            nleft = n - j
            if changed:
                sr = native_search(run, actor, j + 1, after)
                proof["literal_native_search_replays"] += 1
            else:
                sr = prev
            sign = 1 if actor == "guarded" else -1
            delta = {
                k: np.array(
                    [
                        (diagnostic_gain(x)[k] - diagnostic_gain(y)[k]) * sign
                        for x, y in zip(
                            before.metrics[j:], after.metrics[j:], strict=True
                        )
                    ]
                )
                for k in tags
            }
            check_values(
                event,
                issue_id=t,
                k=j + 1,
                changed=changed,
                hybrid_sha256=path_sha(H),
                hybrid_search_sha256=path_sha(sr),
            )
            assert (event["g_state_sha256"] != event["u_state_sha256"]) == changed
            g, u = (after, before) if actor == "guarded" else (before, after)
            for role, p in [("g", g), ("u", u)]:
                assert r19.treeval(event[role + "_tree"]) == (
                    ZERO if j == 0 else p.trees[j]
                ), (actor, t, role, event[role + "_tree"], p.trees[j])
                check_values(
                    event, **{role + "_role": p.choices.get(j + 1, {}).get("role")}
                )
            if changed:
                assert (
                    event["suffix_issue_hashes"] == H[j:]
                    and event["suffix_search_hashes"] == sr[j:]
                    and [r19.treeval(t) for t in event["suffix_trees"]]
                    == after.trees[j:]
                )
                for k in tags:
                    np.testing.assert_allclose(
                        event["metric_delta"][k], delta[k], atol=2e-9, rtol=0
                    )
                total_changed += 1
                total_visits += nleft
            else:
                assert (
                    event["suffix_issue_hashes"]
                    == event["suffix_search_hashes"]
                    == event["suffix_trees"]
                    == []
                    and all(not any(x) for x in delta.values())
                    and all(not vals for vals in event["metric_delta"].values())
                )
            for k in tags:
                total_metrics[k] += fsum(delta[k])
            row["changed_search_blocks"] = [
                run.cut + i for i in range(j, n) if prev[i] != sr[i]
            ]
            row["changed_tree_blocks"] = [
                run.cut + i for i in range(j, n) if before.trees[i] != after.trees[i]
            ]
            row["original_full_gain"] = float(fsum(delta["held"]))
            prev = sr
            proof["full_literal_hybrid_paths"] += 1
        assert prev == seen_native[actor]
        check_values(
            group["metric_sum"], **{k: total_metrics[k] for k in group["metric_sum"]}
        )
    work = result["work"]
    poss = n * (n + 1)
    check_values(
        work,
        native_warm_issues=2 * run.cut,
        native_scored_issues=2 * n,
        native_terminal_releases=2 * run.gap,
        native_ordinary_releases=2 * (len(run.months) - run.gap),
        alternative_ordinary_releases=2 * n,
        post_release_state_comparisons=2 * n,
        learning_digests=6 * n,
        changed_switches=total_changed,
        equal_switches=2 * n - total_changed,
        possible_suffix_issues=poss,
        suffix_issues=total_visits,
        skipped_suffix_issues=poss - total_visits,
        head_clones=2 * n + total_changed,
        suffix_ordinary_releases=total_visits - total_changed,
        suffix_terminal_releases=run.gap * total_changed,
    )
    assert (
        work["cloned_numeric_payload_bytes"] > 0
        and work["peak_live_head_numeric_bytes"] > 0
        and (work["peak_saved_head_numeric_bytes"] > 0) == bool(total_changed)
    )
    proof.update(
        literal_issues=(n + 1) * n * 2,
        distinct_switches=total_changed,
        realized_repo_suffix_visits=total_visits,
        skipped_equal_visits=poss - total_visits,
    )
    return summaries, proof


def csv_compare(row, **fields):
    for k, val in fields.items():
        if isinstance(val, (float, np.floating)):
            close(float(row[k]), val, 2e-8)
        else:
            assert row[k] == ("" if val is None else str(val)), (k, row[k], val)


def switch_outputs(site, c, run, assessment, original):
    directory = HERE / site.name / "switches" / c
    native = json.loads(gzip.decompress((directory / "paths.json.gz").read_bytes()))
    meta = read(directory / "summary.json")
    groups, proof = compact_engine(native, run, assessment, site, original)
    aggregate = {}
    for name, val in meta["sha256"].items():
        assert digest(directory / name) == val
    check_values(
        meta,
        site=site.name,
        clock=c,
        work=native["work"],
        terminal_future_exposure=0,
        lock_sha256=digest(HERE / "switch_lock.json"),
    )
    ids = list(range(run.cut, len(run.months)))
    census = []
    for t in ids:
        b = assessment[t]
        labels = b.y[:, 0]
        held = np.asarray([day(site, dt) for dt in b.dates])
        census.append(
            {
                tag + suffix: int((sel & (labels == k)).sum())
                for tag, sel in [("held_", held), ("all_", labels >= 0)]
                for suffix, k in [("zero", 0), ("one", 1)]
            }
        )
    check_values(
        meta["measurement_counts"], **{k: sum(x[k] for x in census) for k in census[0]}
    )
    records = {a: v0 for a, v0 in native["native"].items()}
    assert meta["terminal_releases"] == {
        a: v0["terminal_releases"] for a, v0 in records.items()
    } and meta["native_hashes"] == {a: v0["path_sha256"] for a, v0 in records.items()}
    with (
        (directory / "horizons.csv").open(newline="") as hf,
        (directory / "switches.csv").open(newline="") as sf,
    ):
        h, s = csv.DictReader(hf), csv.DictReader(sf)
        for a, order in [("guarded", "G_prefix"), ("unguarded", "U_prefix")]:
            group = groups[a]
            sw = native["orders"][order]["switches"]
            r = meta["orders"][order]
            early = Counter()
            later = Counter()
            reverse = 0
            for j, (ex, rec) in enumerate(zip(group["rows"], sw, strict=True)):
                t = run.cut + j
                row = next(s)
                cl = np.array(ex["classes"])
                allcl = np.array(ex["all_classes"])
                changed = not ex["state_equal"]
                delta = {
                    "held": cl.sum(axis=1),
                    "all": allcl.sum(axis=1),
                    "held_zero": cl[:, 0],
                    "held_one": cl[:, 1],
                    "all_zero": allcl[:, 0],
                    "all_one": allcl[:, 1],
                }
                csv_compare(
                    row,
                    order=order,
                    switch=t,
                    month=r12.name(run.months[t].block.mid),
                    remaining=len(ids) - j,
                    changed=changed,
                    hybrid_sha256=rec["hybrid_sha256"],
                    g_role=rec["g_role"],
                    u_role=rec["u_role"],
                    actual_suffix_visits=(len(ids) - j) * int(changed),
                )
                rv = (rec["release"] or {}).get("review") or {}
                csv_compare(
                    row,
                    review_origin=rv.get("origin"),
                    edit=rv.get("edit"),
                    reason=rv.get("reason"),
                )
                for name, ls in [
                    ("forecast", ex["changed_blocks"]),
                    ("search", ex["changed_search_blocks"]),
                    ("tree", ex["changed_tree_blocks"]),
                ]:
                    csv_compare(
                        row,
                        **{
                            name + "_changes": len(ls),
                            "first_" + name + "_change": ls[0] if ls else None,
                            "first_later_" + name + "_change": next(
                                (u for u in ls if u >= t + 3), None
                            ),
                        },
                    )
                for k, val in delta.items():
                    ne = fsum(val[j : j + 3])
                    la = fsum(val[j + 3 :])
                    early[k] += ne
                    later[k] += la
                    csv_compare(
                        row,
                        **{"first3_" + k: ne, "later_" + k: la, "total_" + k: ne + la},
                    )
                reversal = (
                    ex["first3"] * ex["full"] < 0
                    and min(abs(ex["first3"]), abs(ex["full"])) > 1e-10
                )
                csv_compare(row, held_sign_reversal=reversal)
                reverse += int(reversal)
                for l in range(j, len(ids)):
                    u = run.cut + l
                    hr = next(h)
                    csv_compare(
                        hr,
                        order=order,
                        switch=t,
                        target=u,
                        horizon=l - j + 1,
                        **census[l],
                        forecast_changed=u in ex["changed_blocks"],
                        search_changed=u in ex["changed_search_blocks"],
                        tree_changed=u in ex["changed_tree_blocks"],
                        **{k + "_gain": val[l] for k, val in delta.items()},
                    )
                    proof["verified_horizon_rows"] += 1
            check_values(
                r,
                switch_count=len(ids),
                sign_reversals=reverse,
                changed_switches=len(group["branching_issues"]),
                changed_forecast_visits=sum(
                    len(x["changed_blocks"]) for x in group["rows"]
                ),
                changed_search_visits=sum(
                    len(x["changed_search_blocks"]) for x in group["rows"]
                ),
            )
            for k, ex in r["metrics"].items():
                g = fsum(records["guarded"]["metrics"][k])
                u = fsum(records["unguarded"]["metrics"][k])
                check_values(
                    ex,
                    first3=early[k],
                    later=later[k],
                    sum=early[k] + later[k],
                    endpoint=u - g,
                    guarded_loss=g,
                    unguarded_loss=u,
                )
            aggregate[order] = dict(
                changed=group["branching_issues"],
                first3=early["held"],
                later=later["held"],
                held_gain=group["endpoint"]
                if sum(x["held_zero"] + x["held_one"] for x in census)
                else None,
                class_gain=group["class_endpoint"],
            )
        assert next(h, None) is next(s, None) is None
    price = read(directory / "runtime.json")
    assert (
        price["process_peak_rss_bytes"] > 0
        and price["full_case_cpu_seconds"] > 0
        and price["full_case_elapsed_seconds"] >= price["engine"]["wall_seconds"] > 0
    )
    return dict(
        checks=proof,
        measurements=meta["measurement_counts"],
        orders=aggregate,
        summary_sha256=digest(directory / "summary.json"),
        runtime_sha256=digest(directory / "runtime.json"),
    )


def custody():
    files = [
        "protocol_lock.json",
        "source/source_lock.json",
        "source/source_path_lock.json",
        "source/implementation_lock.json",
        "implementation_lock.json",
        "switch_lock.json",
        "service_analysis_lock.json",
    ]
    pins = {}
    for k in files:
        src = HERE / k
        doc = read(src)
        pins[k] = digest(src)
        base = src.parent if k == "source/source_path_lock.json" else ROOT
        for dep, val in doc["sha256"].items():
            assert digest(base / dep) == val, (k, dep)
    assert (
        pins["switch_lock.json"]
        == "189273070e7ac763ceea42217fc6286f123d5236765ff12330b017e356bd748e"
    )
    reg = read(HERE / "protocol_lock.json")
    sl = read(HERE / "source/source_lock.json")
    cal = read(HERE / "source/census.json")
    ck = read(HERE / "source/implementation_lock.json")
    receipt = read(HERE / "source/fremont/source_receipt.json")
    impl = read(HERE / "implementation_lock.json")
    check_values(
        ck,
        census_sha256=digest(HERE / "source/census.json"),
        source_lock_sha256=pins["source/source_lock.json"],
    )
    check_values(
        cal,
        protocol_sha256=pins["protocol_lock.json"],
        source_lock_sha256=pins["source/source_lock.json"],
    )
    assert (
        receipt["authorization"]
        and digest(HERE / "source/fremont/http_headers.txt")
        == receipt["response_header_sha256"]
    )
    times = [
        sl["sealed_utc"],
        reg["locked_utc"],
        receipt["request_start_utc"],
        receipt["preserved_utc"],
        cal["published_utc"],
        ck["sealed_utc"],
        impl["locked_utc"],
    ]
    stamps = list(map(datetime.fromisoformat, times))
    assert sorted(stamps) == stamps
    assert digest(HERE / "execution_files.zip") == impl["package_sha256"]
    with ZipFile(HERE / "execution_files.zip") as archive:
        assert set(impl["runtime_modules"]) <= set(archive.namelist())
        for k in archive.namelist():
            assert sha(archive.read(k)) == impl["sha256"][k]
    return pins


def site_receipts(directory, site, fp):
    rec = read(directory / "execution_receipt.json")
    check_values(
        rec,
        status="passed",
        site=site.name,
        identical_passes=3,
        implementation_lock_sha256=digest(HERE / "implementation_lock.json"),
        protocol_lock_sha256=digest(HERE / "protocol_lock.json"),
        forecast_fingerprints=fp,
    )
    assert datetime.fromisoformat(rec["started_utc"]) > datetime.fromisoformat(
        read(HERE / "implementation_lock.json")["locked_utc"]
    )
    for name, h in rec["sha256"].items():
        assert digest(directory / name) == h
    e = rec["scenario_receipts"]["permanent"]
    check_values(
        e,
        feedback_sha256=digest(HERE / "source" / site.name / "feedback.csv.gz"),
        identical_passes=3,
        forecast_fingerprints=fp["permanent"],
    )
    proofs = {}
    for k in (
        "native_reproduction.json",
        "attribution_reproduction.json",
        "reproduction.json",
    ):
        doc = read(directory / k)
        assert doc["verified"] and doc["site"] == site.name
        for part in doc["parts"]:
            assert part["verified"] and part["site"] == site.name
            for f, h in part["sha256"].items():
                assert digest(directory / f) == h, (k, f)
        proofs[k] = dict(
            sha256=digest(directory / k),
            artifacts=sum(len(part["sha256"]) for part in doc["parts"]),
        )
    return dict(
        execution_receipt_sha256=digest(directory / "execution_receipt.json"),
        results_sha256=digest(directory / "results.json"),
        prices_sha256=digest(directory / "standalone_costs.json"),
        reproduction=proofs,
    )


def audit_mechanism(site, directory, assessment, runs):
    doc = read(directory / "mechanism.json")
    for file, pin in doc["source_sha256"].items():
        assert digest(HERE / "source" / site.name / file) == pin
    aux = {"issued_shadow_prices.csv", "switch_opportunities.csv"}
    other = {k: n for k, n in doc["output_rows"].items() if k not in aux}
    mapped = doc | dict(
        scenarios={"permanent": doc["clocks"]}, feedback_sha256={}, output_rows=other
    )
    old = v.read
    try:
        v.read = lambda p: mapped if p == directory / "mechanism.json" else old(p)
        legacy = v.mechanism(directory, runs)
    finally:
        v.read = old
    counts = Counter()

    def rowtree(row, k):
        return r19.treeval(json.loads(row[k])) if row[k] else None

    with (directory / "switch_opportunities.csv").open(newline="") as f:
        rows = csv.DictReader(f)
        for c, gap in CLOCKS.items():
            run = runs["permanent", c]
            n = len(run.months)
            by_arm = Counter()
            for t, terminal in itertools.chain(
                ((j, False) for j in range(WARM, n)),
                ((j, True) for j in range(n - gap, n)),
            ):
                due = t if terminal else t - gap
                for arm in ("guarded", "unguarded"):
                    row = next(rows)
                    h = run.paths[arm]
                    csv_compare(
                        row,
                        site=site.name,
                        clock=c,
                        native_prefix=arm,
                        kind="terminal" if terminal else "issue",
                        issue=t,
                        due=due,
                        month=r12.name(run.months[t].block.mid),
                        pending_carried_by_native=None
                        if terminal
                        else h.steps[t - WARM]["active"],
                    )
                    stop = h.settled.get(due, {}).get("stop")
                    if not stop:
                        csv_compare(
                            row,
                            origin=None,
                            native_decision=None,
                            different_role=False,
                            different_tree=False,
                            future_issue_opportunity=False,
                            native_installed=False,
                        )
                    else:
                        rv = h.stages[due]
                        roles = {
                            k: "censored"
                            if stop == "terminal_censored"
                            else v.ROLE[rv["decisions"][k]]
                            for k in ("guarded", "unguarded")
                        }
                        trees = {
                            "I": rv["inc"],
                            "censored": rv["inc"],
                            "T": rv["challenger"],
                            "P": rv["parent"],
                        }
                        g, u = roles.values()
                        diverged = trees[g] != trees[u]
                        opportunity = bool(diverged and not terminal)
                        csv_compare(
                            row,
                            origin=rv["origin"],
                            origin_month=r12.name(run.months[rv["origin"]].block.mid),
                            edit=rv["rank"]["edit"],
                            whole_close=stop,
                            native_decision=roles[arm],
                            guarded_choice=g,
                            unguarded_choice=u,
                            different_role=g != u,
                            different_tree=diverged,
                            future_issue_opportunity=opportunity,
                            native_installed=rv["effective"] is not None,
                        )
                        assert all(
                            rowtree(row, k) == tr
                            for k, tr in [
                                ("old_tree", rv["inc"]),
                                ("nominee_tree", rv["challenger"]),
                                ("parent_tree", rv["parent"]),
                                ("g_tree", trees[g]),
                                ("u_tree", trees[u]),
                            ]
                        )
                        by_arm[arm] += opportunity
                    counts["switch_opportunities.csv"] += 1
            check_values(
                doc["switch_opportunities"][c],
                **{a: by_arm[a] for a in ("guarded", "unguarded")},
            )
        assert next(rows, None) is None
    seen = set()
    expected = set()
    for (_, c), run in runs.items():
        for arm, h in run.paths.items():
            expected.update(
                (c, arm, "issued_shadow", t, h.steps[t - WARM]["index"], tag)
                for t in h.stages
                for tag in ("released", "withheld", "all")
            )
            expected.update(
                (c, arm, "first_service", t, i, tag)
                for t in range(WARM, len(run.months))
                for i in range(len(v.services(run, arm, t)))
                for tag in ("released", "withheld", "all")
            )
    with (directory / "issued_shadow_prices.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            c, arm, kind, sample = [row[k] for k in ("clock", "arm", "kind", "sample")]
            t = int(row["block"])
            i = int(row["index"])
            key = c, arm, kind, t, i, sample
            assert key not in seen
            seen.add(key)
            run = runs["permanent", c]
            m = run.months[t]
            h = run.paths[arm]
            b = assessment[t]
            y = b.y[:, 0]
            held = np.array([day(site, stamp) for stamp in b.dates])
            selection = {
                "released": ~held,
                "withheld": held,
                "all": np.ones(len(y), bool),
            }[sample]
            if kind == "issued_shadow":
                rv = h.stages[t]
                origin = rv["origin"]
                inc, tree, parent, served = (
                    rv["inc"],
                    rv["challenger"],
                    rv["parent"],
                    None,
                )
                src = "prospective"
                role = None
            else:
                origin, src, role, rank = v.services(run, arm, t)[i]
                inc, tree, parent, served = (
                    rank["inc"],
                    rank["winner"],
                    rank["parent"],
                    v.served(run, arm, t),
                )

            def losses(tr):
                if tr is None:
                    return None
                pr = r21.direct_pr(m, tr)[b.cells]
                return np.array(
                    [
                        fsum(-np.log1p(-pr[selection & (y == 0)])),
                        fsum(-np.log(pr[selection & (y == 1)])),
                    ]
                )

            old, chall, par, actual = map(losses, (inc, tree, parent, served))
            known = int(np.sum(selection & (y >= 0)))

            def total(x):
                return fsum(x) if x is not None and known else None

            def diff(a, b):
                return fsum(a - b) if a is not None and b is not None else None

            csv_compare(
                row,
                site=site.name,
                origin=origin,
                source=src,
                decision_role=role,
                month=r12.name(m.block.mid),
                intended=int(selection.sum()),
                known=known,
                quiet=int(np.sum(selection & (y == 0))),
                busy=int(np.sum(selection & (y == 1))),
                incumbent_loss=total(old),
                nominee_loss=total(chall),
                parent_loss=total(par),
                served_loss=total(actual),
                gain_ti=diff(old, chall),
                gain_tp=diff(par, chall),
                gain_pi=diff(old, par),
                served_vs_incumbent=diff(old, actual),
                ti_quiet=old[0] - chall[0],
                ti_busy=old[1] - chall[1],
            )
            counts["issued_shadow_prices.csv"] += 1
    assert seen == expected and all(doc["output_rows"][k] == counts[k] for k in aux)
    reconciliation = read(directory / "service_reconciliation.json")
    for f, pin in reconciliation["sha256"].items():
        assert digest(directory / f) == pin
    for c, z in reconciliation["clocks"].items():
        assert z["ordinary_decisions_verified"] == 2 * SCORE
    return legacy | dict(
        additional_verified_rows=dict(counts),
        supplementary_reconciliation_sha256=digest(
            directory / "service_reconciliation.json"
        ),
    )


def verify_site(site):
    configure(site)
    directory = HERE / site.name
    b, src, _, _ = source(site)
    fb = supplied(site, b)
    paths = {("permanent", c): replay(fb, gap) for c, gap in CLOCKS.items()}
    streams = {"permanent": fb}
    original, hashes, forecasts = v.originals(directory, streams, paths)
    fp, decisions = v.ledgers(directory, streams, paths, hashes)
    scores = outcomes(site, directory, b, streams, original)
    switches = {
        c: switch_outputs(site, c, paths["permanent", c], b, original["permanent", c])
        for c in CLOCKS
    }
    forecasts["counts"]["original_joint_and_A_pairs"] = forecasts["counts"].pop(
        "original_joint_and_north_pairs"
    )
    work = v.costs(
        read(directory / "work.json")["scenarios"]["permanent"],
        fb,
        {c: paths["permanent", c] for c in CLOCKS},
    )
    artifacts = site_receipts(directory, site, fp)
    return dict(
        source=src,
        forecasts=forecasts,
        original_commitments=fp,
        decisions=decisions,
        scores=scores,
        switches=switches,
        work=work,
        pricing_and_isolation=v.resource_receipts(directory, streams),
        native_service=audit_mechanism(site, directory, b, paths),
        custody=artifacts,
    )


def verify():
    pins = custody()
    synthetic = fixtures()
    sites = {}
    for name, site in SITES.items():
        sites[name] = verify_site(site)
    repro = read(HERE / "reproduction.json")
    for name, site in SITES.items():
        directory = HERE / name
        summary = read(directory / "reproduction.json")
        check_values(
            summary,
            count=45,
            preserved_standalone_costs_sha256=digest(
                directory / "standalone_costs.json"
            ),
        )
        assert all(
            digest(directory / k) == val
            for k, val in summary["source_subreceipts_sha256"].items()
        )
        check_values(
            repro["sites"][name],
            byte_identical_files=45,
            summary_sha256=digest(directory / "reproduction.json"),
            checked_original_prices=18,
            repeat_price_passes_each=4,
        )
        assert all(
            set(summary["repeat_runtime_measurements"][c]) == set(ARMS) for c in CLOCKS
        )
    check_values(repro, verified=True, byte_identical_artifacts=90)
    return dict(
        status="passed",
        verifier_sha256=digest(Path(__file__)),
        independent_predecessor_sha256=digest(PREV),
        locks=pins,
        sites=sites,
        verified_distinct_reproduced_files=90,
        reproduction_sha256=digest(HERE / "reproduction.json"),
        fabricated_switch_fixture=synthetic,
        scope="The independent cell-based replay fits every issued learner and every literal switch continuation. The registered R22 implementation separately confirms byte-level search serialization on each non-equivalent branch. Timing and allocator peaks are original-worker measurements with checked call counts, arithmetic and repeat receipts.",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fixtures-only",
        action="store_true",
        help="run the fabricated switch fixture only",
    )
    parser.add_argument(
        "--output", type=Path, help="save the deterministic JSON verification receipt"
    )
    args = parser.parse_args()
    report = fixtures() if args.fixtures_only else verify()
    payload = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(payload)
    else:
        print(payload, end="")
