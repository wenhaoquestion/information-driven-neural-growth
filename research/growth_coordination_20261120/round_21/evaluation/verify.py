"""Independent direct-west likelihood, support, first-release and issued-decision replay."""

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
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from urllib.parse import parse_qs, urlparse
from zipfile import ZipFile
import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
ROOT = HERE.parents[3]
PREV = ROUND.parent / "round_20/evaluation/verify.py"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


assert (
    digest(PREV) == "02feed52b11bbf85a6ad31c897c911d188a88803abfda81d6a7b33d178b65f6e"
)
spec = importlib.util.spec_from_file_location("r21_independent20", PREV)
r20 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r20
spec.loader.exec_module(r20)
r19 = r20.r19
r12 = r19.r12
read, check_values, close, subset = r19.read, r19.check_values, r19.close, r19.subset
compact, encoded, sha = r20.compact, r20.encoded, r20.sha
BITS, GRID, CODES = r19.BITS, r19.GRID, r19.CODES
SCENARIOS = ("permanent", "natural")
CLOCKS = r19.CLOCKS
WARM = 48
SCORE = 48
ARMS = (
    "a_support",
    "legacy",
    "root",
    "bank",
    "immediate",
    "warm_root",
    "warm_tree",
    "topology",
    "base",
    "pooled",
    "month",
    "rolling",
)
MODES = ARMS[:9]
GATES = ("a_support", "legacy", "root", "topology")
CAL = ("base", "pooled", "month", "rolling")
fsum = math.fsum
ZERO = r19.leaf(r19.ZERO)


def audit_day(d):
    return (
        hashlib.sha256(("R21-west-audit|" + d.date().isoformat()).encode()).digest()[0]
        < 64
    )


def allowed(d, scenario, scored):
    return (not audit_day(d), scenario == "natural") if scored else (True, True)


def feedback(y, dates, scenario, scored):
    mask = np.array([allowed(d, scenario, scored) for d in dates])
    return np.where(mask, y, -1).astype(np.int8), mask


@dataclass
class Block:
    mid: int
    dates: tuple
    cells: np.ndarray
    y: np.ndarray
    counts: np.ndarray
    a: np.ndarray


def supplied(assessed, scenario, cut):
    out = []
    for t, b in enumerate(assessed):
        y, _ = feedback(b.y, b.dates, scenario, t >= cut)
        valid = y[:, 0] >= 0
        a = np.bincount(
            b.cells[valid].astype(np.int64) * 2 + y[valid, 0], minlength=144
        ).reshape(72, 2)
        out.append(
            Block(b.mid, b.dates, b.cells, y, r19.complete_counts(b.cells, y), a)
        )
    return out


def lift(m, q):
    m = np.broadcast_to(m, (len(q),))
    tiny = 1 - m
    even = q[:, 0] + q[:, 2]
    odd = q[:, 1] + q[:, 3]
    return np.stack(
        (
            tiny * (q[:, 0] / even),
            m * (q[:, 1] / odd),
            tiny * (q[:, 2] / even),
            m * (q[:, 3] / odd),
        ),
        axis=1,
    )


def shift(m, offset):
    """Stable odds tilt expressed with a positive odds multiplier."""
    return m / (m + (1 - m) * np.exp(-np.asarray(offset)))


def calendars(blocks, gap):
    raw, history = r19.calendars(blocks, gap)
    pooled = np.zeros((72, 2), np.int64)
    seasons = np.zeros((4, 72, 2), np.int64)
    annual = np.zeros((12, 72, 2), np.int64)
    recent = []
    for t, (m, b, h) in enumerate(zip(raw, blocks, history, strict=True)):
        if t >= gap:
            old = blocks[t - gap]
            pooled += old.a
            annual[old.mid % 12] += old.a
            seasons[(old.mid % 12) // 3] += old.a
            recent.append(old.a.sum(axis=0))
            if len(recent) > 4:
                recent.pop(0)
        rate = (pooled[:, 1] + 1.0) / (pooled.sum(axis=1) + 2.0)
        month = b.mid % 12

        def shrunk(counts):
            return (counts[:, 1] + 32 * rate) / (counts.sum(axis=1) + 32)

        roll = np.sum(recent, axis=0) if recent else np.zeros(2, np.int64)
        m.a = b.a
        m.block = b
        m.aux = m.q
        m.direct = shrunk(seasons[month // 3])
        m.rates = dict(
            base=m.direct,
            pooled=rate,
            month=shrunk(annual[month]),
            rolling=np.full(72, (roll[1] + 1.0) / (roll.sum() + 2.0)),
        )
        m.q = lift(m.direct, m.aux)
        m.cal = {k: lift(p, m.aux) for k, p in m.rates.items()}
        h["direct"] = {
            k: sha(encoded(v, ">i8"))
            for k, v in [("pooled", pooled), ("quarter", seasons), ("month", annual)]
        }
        h["rolling_counts"] = roll.tolist()
        h["known_a"] = int(pooled.sum())
    return raw, history


def loss_cells(m, offset):
    z = shift(m.direct, offset)
    return -m.a[:, 0] * np.log1p(-z) - m.a[:, 1] * np.log(z)


class Surface(r19.Surface):
    def __init__(self, months, rule, discount=False):
        self.rule = rule
        self.months = months
        self.criterion = "a"
        self._fit = {}
        self.loss = np.zeros((72, 11))
        self.allcells = np.zeros(72, int)
        self.disc = np.zeros(72, int)
        self.valid = 0
        for j, m in enumerate(months):
            w = 2 ** (-(len(months) - 1 - j) / 4) if discount else 1.0
            self.loss += w * np.column_stack([loss_cells(m, k) for k in GRID])
            self.allcells += m.a.sum(axis=1)
            self.disc += m.counts[:, 1:3].sum(axis=1)
            self.valid += int(m.counts.sum())
        self.support = self.disc if rule == "legacy" else self.allcells


def fit(obj, current, mode):
    r = r19.history_rank(obj, current, mode)
    r["known_a"] = int(obj.allcells.sum())
    r["support_rows"] = int(obj.support.sum())
    r["discordant"] = int(obj.disc.sum())
    aok = leg = legal = diagnostic = 0
    if mode in ("grow", "greedy"):
        for tr, path, mask, used in r19.regions(current):
            if not r19.isleaf(tr) or len(path) >= 2:
                continue
            for j in range(26):
                if j in used:
                    continue
                high = mask & (BITS[:, j] != 0)
                low = mask & ~high
                legal += 1
                diagnostic += int(
                    (obj.allcells if obj.rule == "legacy" else obj.disc)[mask].sum()
                )
                aok += bool(obj.allcells[low].sum() and obj.allcells[high].sum())
                leg += bool(obj.disc[low].sum() and obj.disc[high].sum())
    r.update(
        diagnostic_support_rows=diagnostic,
        eligible_a=aok,
        eligible_legacy=leg,
        legal=legal,
    )
    return r


def direct_pr(m, tr):
    idx = r19.routing(tr)
    return np.where(idx == r19.ZERO, m.direct, shift(m.direct, GRID[idx]))


def pr(m, tree):
    return lift(direct_pr(m, tree), m.aux)


class Policy:
    def __init__(self, name, initial):
        self.arm = name
        self.rule = "legacy" if name == "legacy" else "a"
        self.mode = "refit" if name in ("root", "topology") else "grow"
        self.current = initial
        self.steps = []
        self.reviews = []
        self.installs = []
        self.active = None
        self.stages = {}
        self.settled = {}

    def issue(self, t, m, obj, cache):
        active = self.active
        rank = None
        start = self.current
        shadow = None
        if active is None:
            key = self.rule, self.mode, self.current
            if key not in cache:
                cache[key] = fit(obj, self.current, self.mode)
            rank = cache[key]
            if rank["strict"]:
                if self.arm == "immediate":
                    self.current = rank["winner"]
                    self.installs.append((t, t, start, self.current))
                else:
                    active = dict(
                        origin=t,
                        inc=start,
                        challenger=rank["winner"],
                        parent=rank["parent"],
                        rank=rank,
                        sent=[],
                        used=[],
                        closed=None,
                        terminal=False,
                        effective=None,
                        gain=0.0,
                        information=0,
                    )
                    self.reviews.append(active)
                    self.active = active
        if active and len(active["sent"]) < 4:
            active["sent"].append(t)
            self.stages[t] = active
            shadow = active["challenger"]
        self.steps.append(
            dict(
                t=t,
                initial=start,
                served=self.current,
                rank=rank,
                shadow=shadow,
                index=len(active["sent"]) if shadow else None,
                active=active["origin"] if active else None,
            )
        )
        return pr(m, self.current)

    def release(self, m, when, terminal):
        t = m.t
        rev = self.stages.get(t)
        if rev is None:
            return
        old = fsum(loss_cells(m, GRID[r19.routing(rev["inc"])]))
        new = fsum(loss_cells(m, GRID[r19.routing(rev["challenger"])]))
        used = self.active is rev
        stop = None
        gain = old - new
        if used:
            rev["used"].append(t)
            rev["gain"] += gain
            rev["information"] += int(m.a.sum())
            if rev["information"] and rev["gain"] >= math.log(10):
                stop = "upper"
            elif rev["information"] and rev["gain"] <= -math.log(10):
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
        self.settled[t] = dict(
            t=t,
            origin=rev["origin"],
            applied=used,
            stop=stop,
            old=old,
            new=new,
            gain=gain,
            total=rev["gain"],
            terminal=terminal,
        )


def fixed_bank(m, obj):
    order = [r19.ZERO, *[k for k in range(len(GRID)) if k != r19.ZERO]]
    pieces = [obj.loss.sum(axis=0)[order]]
    off = ~np.eye(len(GRID), dtype=bool)
    for j in range(26):
        a = obj.loss[BITS[:, j] == 0].sum(axis=0)
        b = obj.loss[BITS[:, j] != 0].sum(axis=0)
        pieces.append((a[:, None] + b[None, :])[off])
    scores = np.concatenate(pieces)
    logs = -scores
    logs[1:] -= math.log(len(scores) - 1)
    post = np.exp(logs - logs.max())
    post /= post.sum()
    probs = np.column_stack([shift(m.direct, g) for g in GRID])
    p = probs[:, order] @ post[: len(order)]
    for j, w in enumerate(post[11:].reshape(26, 110)):
        table = np.zeros((11, 11))
        table[off] = w
        p += np.where(BITS[:, j], probs @ table.sum(axis=0), probs @ table.sum(axis=1))
    return lift(p, m.aux), post, p


def replay(blocks, gap, cut=WARM):
    months, has = calendars(blocks, gap)
    arrived = months[: cut - gap + 1]
    warm = Surface(arrived, "a", True)
    root = fit(warm, ZERO, "refit")
    tree = root["winner"]
    greedy = []
    for _ in range(3):
        r = fit(warm, tree, "greedy")
        greedy.append(r)
        if not r["strict"]:
            break
        tree = r["winner"]
    paths = {
        a: Policy(a, tree if a == "topology" else root["winner"])
        for a in (*GATES, "immediate")
    }
    out = []
    mout = []
    banks = {}
    for t, m in enumerate(months):
        if t - gap >= cut:
            for h in paths.values():
                h.release(months[t - gap], t, False)
        values = m.cal.copy()
        scalar = m.rates.copy()
        if t < cut:
            values.update({a: m.q for a in MODES})
            scalar.update({a: m.direct for a in MODES})
        else:
            latest = months[t - gap - 3 : t - gap + 1]
            surfs = {k: Surface(latest, k) for k in ("a", "legacy")}
            cache = {}
            for a, h in paths.items():
                values[a] = h.issue(t, m, surfs[h.rule], cache)
                scalar[a] = direct_pr(m, h.current)
            values["warm_root"] = pr(m, root["winner"])
            values["warm_tree"] = pr(m, tree)
            values["bank"], banks[t], scalar["bank"] = fixed_bank(m, surfs["a"])
            scalar["warm_root"] = direct_pr(m, root["winner"])
            scalar["warm_tree"] = direct_pr(m, tree)
        out.append(values)
        mout.append(scalar)
    for u in range(len(months) - gap, len(months)):
        for h in paths.values():
            h.release(months[u], u + gap, True)
    return SimpleNamespace(
        months=months,
        history=arrived,
        calstate=has,
        forecasts=out,
        scalars=mout,
        warm=root["winner"],
        root_rank=root,
        tree=tree,
        greedy=greedy,
        paths=paths,
        bank=banks,
        cut=cut,
    )


def fixtures():
    rng = np.random.default_rng(785221)
    q = rng.uniform(0.002, 9, (72, 4))
    q /= q.sum(axis=1, keepdims=True)
    m = rng.uniform(0.001, 0.999, 72)
    base = lift(m, q)
    assert np.allclose(base[:, 1] + base[:, 3], m, atol=2e-16)
    for k in GRID:
        tilted = shift(m, k)
        p = lift(tilted, q)
        np.testing.assert_allclose(p.sum(axis=1), 1.0, rtol=0, atol=4e-16)
        want = np.array(
            [np.log1p(-tilted) - np.log1p(-m), np.log(tilted) - np.log(m)]
        ).T
        np.testing.assert_allclose(
            np.log(p / base), want[:, [0, 1, 0, 1]], atol=4e-14, rtol=0
        )
    counts = np.zeros((72, 2), int)
    week = BITS[:, 23]
    counts[:, 0] = np.where(week, 3, 20)
    counts[:, 1] = np.where(week, 22, 2)
    block = SimpleNamespace(
        t=0, direct=np.full(72, 0.5), a=counts, counts=np.zeros((72, 4), int)
    )
    a = fit(Surface([block], "a"), ZERO, "grow")
    b = fit(Surface([block], "legacy"), ZERO, "grow")
    assert (
        a["edit"] == "split"
        and a["eligible"] == 26
        and b["eligible"] == 0
        and b["blocked"] == 26
    )
    return dict(
        checked_immutable_conditionals=72 * 11 * 4,
        eligible_a_only_split_predicates=a["eligible"],
        eligible_legacy_split_predicates=b["eligible"],
    )


FIELDS = (
    "date",
    "mts_trl_west_of_i_90_bridge_total",
    "pedestrian_westbound",
    "pedestrian_east",
    "bike_west",
    "bike_east",
)
DIRECTIONS = ("west", "east")


@dataclass
class Assessment:
    mid: int
    dates: tuple
    cells: np.ndarray
    y: np.ndarray
    zero: np.ndarray
    reasons: tuple | None = None


def source():
    folder = HERE / "source"
    receipt = read(folder / "source_receipt.json")
    cov = read(folder / "coverage.json")
    group = defaultdict(set)
    seen = Counter()
    mixed = set()
    tokens = set()
    rows = 0
    available = receipt["status"] != "unavailable"
    if available:
        zipper = folder / receipt["preserved_file"]
        raw = gzip.decompress(zipper.read_bytes())
        assert (
            digest(zipper) == receipt["gzip_sha256"]
            and sha(raw) == receipt["raw_response_sha256"]
            and len(raw) == receipt["raw_response_bytes"]
        )
        u = urlparse(receipt["query_url"])
        assert (
            u.hostname in ("data.seattle.gov", "cos-data.seattle.gov")
            and u.path == "/resource/u38e-ybnc.csv"
        )
        assert parse_qs(u.query) == {
            "$select": [",".join(FIELDS)],
            "$where": [
                "date >= '2014-01-01T00:00:00' AND date < '2022-01-01T00:00:00'"
            ],
            "$order": ["date"],
            "$limit": ["100000"],
        }
        tab = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
        assert tuple(next(tab)) == FIELDS
        for row in tab:
            assert len(row) == 6
            d = datetime.fromisoformat(row[0])
            assert d.tzinfo is None and datetime(2014, 1, 1) <= d < datetime(2022, 1, 1)
            rows += 1
            tokens.add(row[0])
            w = d.replace(minute=0, second=0, microsecond=0)
            if w != d or row[0].partition(".")[2].strip("0"):
                mixed.add(w)
            else:
                group[w].add(tuple(row[1:]))
                seen[w] += 1
        assert rows == receipt["source_records"] and rows < 100000
    choices = defaultdict(list)
    clock_utc = lambda y: datetime(y, 1, 1, tzinfo=r12.SEATTLE).astimezone(timezone.utc)
    start = clock_utc(2014)
    end = clock_utc(2022)
    hour = timedelta(hours=1)
    for i in range((end - start) // hour):
        dt = (start + hour * i).astimezone(r12.SEATTLE)
        choices[dt.replace(tzinfo=None)].append(dt)
    allmonths = defaultdict(list)
    period = defaultdict(Counter)
    stat = defaultdict(Counter)
    runs = defaultdict(list)
    dates = {}

    def stats(bits):
        return ("neither", "east_only", "west_only", "both")[
            2 * int(bits[0] >= 0) + int(bits[1] >= 0)
        ]

    with ExitStack() as stack:
        fn = (
            "assessment.csv.gz",
            "feedback_permanent.csv.gz",
            "feedback_natural.csv.gz",
        )
        streams = [
            csv.reader(stack.enter_context(gzip.open(folder / n, "rt", newline="")))
            for n in fn
        ]
        hdr = ["timestamp", "west", "east"]
        assert next(streams[0]) == hdr + [
            "west_reason",
            "east_reason",
            "west_count",
            "east_count",
        ]
        assert next(streams[1]) == next(streams[2]) == hdr
        for wall, lst in sorted(choices.items()):
            if len(lst) != 1:
                continue
            d = lst[0]
            ts = d.isoformat()
            mo = ts[:7]
            phase = "target" if wall.year >= 2018 else "warm"
            targ = phase == "target"
            data = group.get(wall)
            why = (
                "source_unavailable"
                if not available
                else "unsupported_resolution"
                if wall in mixed
                else "absent"
                if not data
                else "conflict"
                if len(data) > 1
                else None
            )
            counts = None if why else [r12.integer(tok) for tok in next(iter(data))]
            if counts and None not in counts and counts[0] != sum(counts[1:]):
                why = "combined_mismatch"
            values = [None if why else counts[j] for j in (1, 2)]
            y = [-1 if v is None else int(v >= 25) for v in values]
            reasons = [
                why or ("accepted" if v is not None else "invalid_pedestrian_direction")
                for v in values
            ]
            cv = lambda u: "" if u is None or u == -1 else str(u)
            assert next(streams[0]) == [ts, *map(cv, y), *reasons, *map(cv, values)]
            mids = r12.month_id(wall.year, wall.month)
            cell = 3 * d.hour + max(0, d.weekday() - 4)
            masks = {}
            for z, s in enumerate(SCENARIOS, 1):
                mask = allowed(d, s, targ)
                fb = [v if ok else -1 for v, ok in zip(y, mask, strict=True)]
                masks[s] = fb
                assert next(streams[z]) == [ts, *map(cv, fb)]
            allmonths[mids].append((d, cell, y, [v == 0 for v in values], reasons))
            pc = Counter(intended=1)
            pc["source_" + stats(y)] += 1
            if counts:
                pc[
                    "incomplete_five"
                    if None in counts
                    else "complete_five_mismatch"
                    if why
                    else "complete_five_agree"
                ] += 1
            if min(y) >= 0:
                pc["source_state_" + "".join(map(str, y))] += 1
            audit = targ and audit_day(d)
            pc["west_audit_slots"] += int(audit)
            if audit and y[0] >= 0:
                pc["west_audit_positive" if y[0] else "west_audit_negative"] += 1
                pc["west_audit_recorded_zero"] += values[0] == 0
            for j, side in enumerate(DIRECTIONS):
                pc[side + "_reason_" + reasons[j]] += 1
                pc[side + "_native_known"] += values[j] is not None
                pc[side + "_native_busy"] += y[j] == 1
                pc[side + "_recorded_zero"] += values[j] == 0
                for kind, positive in [
                    ("recorded_zero", values[j] == 0),
                    ("native_missing", values[j] is None),
                ]:
                    if positive:
                        runs[phase, side, kind].append(d)
                for sc, v in masks.items():
                    pc[sc + "_" + side + "_withheld_known"] += y[j] >= 0 and v[j] < 0
                    pc[sc + "_" + side + "_visible_zero"] += (
                        v[j] >= 0 and values[j] == 0
                    )
            for sc, v in masks.items():
                pc[sc + "_" + stats(v)] += 1
                if min(v) >= 0:
                    pc[sc + "_discordant"] += v[0] != v[1]
            for k in (phase, mo, str(wall.year)):
                period[k].update(pc)
            if targ:
                dates[ts[:10]] = (
                    sha(("R21-west-audit|" + ts[:10]).encode()),
                    audit_day(d),
                )
            for key in (phase, mo, str(d.year)):
                z = stat[key]
                z["intended"] += 1
                z["complete"] += int(min(y) >= 0)
                z["west_known"] += int(y[0] >= 0)
                z["east_known"] += int(y[1] >= 0)
                z["west_busy"] += int(y[0] == 1)
                z["east_busy"] += int(y[1] == 1)
                for j, side in enumerate(DIRECTIONS):
                    z[side + "_true_zero"] += int(values[j] == 0)
                    z[side + "_" + reasons[j]] += 1
                z["audit_date_hours"] += int(targ and audit_day(d))
                z["known_audit_west"] += int(targ and audit_day(d) and y[0] >= 0)
                z["busy_audit_west"] += int(targ and audit_day(d) and y[0] == 1)
                for s, f in masks.items():
                    z[s + "_" + stats(f)] += 1
                    z[s + "_discordant"] += int(min(f) >= 0 and f[0] != f[1])
        assert all(next(s, None) is None for s in streams)
    assert (
        len(dates) == 1461
        and len(allmonths) == 96
        and stat["warm"]["intended"] == stat["target"]["intended"] == 35056
    )
    with (folder / "day_mask.csv").open(newline="") as f:
        tab = csv.reader(f)
        assert next(tab) == ["date", "sha256", "first_byte", "west_held_out"]
        for date, (digest_, hold) in dates.items():
            assert next(tab) == [
                date,
                digest_,
                str(int(digest_[:2], 16)),
                str(int(hold)),
            ]
        assert next(tab, None) is None
    for i in range((datetime(2022, 1, 1) - datetime(2014, 1, 1)) // hour):
        d = datetime(2014, 1, 1) + i * hour
        n = len(choices.get(d, ()))
        for k in (
            "warm" if d.year < 2018 else "target",
            d.strftime("%Y-%m"),
            str(d.year),
        ):
            period[k]["wall_hours"] += 1
            if n != 1:
                period[k]["ambiguous" if n else "nonexistent"] += 1
    assert {k: dict(v) for k, v in period.items()} == cov["periods"]
    if available:
        ok = set(group) - mixed
        check_values(
            cov["source_transport"],
            raw_rows=rows,
            distinct_timestamp_tokens=len(tokens),
            distinct_wall_hours=len(set(group) | mixed),
            unsupported_wall_hours=len(mixed),
            repeated_wall_hours=sum(seen[k] > 1 for k in ok),
            exact_duplicate_rows=sum(seen[k] - len(group[k]) for k in ok),
            conflicting_wall_hours=sum(len(group[k]) > 1 for k in ok),
        )
    recs = []
    for (ph, sd, kind), vals in runs.items():
        for _, it in itertools.groupby(
            enumerate(vals), lambda j: j[1].astimezone(timezone.utc) - j[0] * hour
        ):
            dates_ = list(it)
            recs.append(
                dict(
                    phase=ph,
                    direction=sd,
                    status=kind,
                    start=dates_[0][1].isoformat(),
                    end=dates_[-1][1].isoformat(),
                    hours=len(dates_),
                )
            )
    recs.sort(key=lambda u: (u["start"], u["direction"], u["status"]))
    with gzip.open(folder / "direction_runs.csv.gz", "rt") as f:
        for actual, ex in zip(csv.DictReader(f), recs, strict=True):
            assert actual == {k: str(v) for k, v in ex.items()}, (actual, ex)
    for ph, sd, kind in itertools.product(
        ("warm", "target"), DIRECTIONS, ("native_missing", "recorded_zero")
    ):
        ex = max(
            (
                r
                for r in recs
                if (r["phase"], r["direction"], r["status"]) == (ph, sd, kind)
            ),
            key=lambda r: r["hours"],
            default=None,
        )
        assert ex == cov["longest_runs"][ph][sd][kind]
    for k, ex in cov["files"].items():
        blob = (folder / k).read_bytes()
        raw = gzip.decompress(blob) if k.endswith(".gz") else blob
        check_values(
            ex,
            sha256=sha(blob),
            decoded_sha256=sha(raw),
            bytes=len(blob),
            rows=raw.count(b"\n") - 1,
        )
    with gzip.open(folder / "feedback_natural.csv.gz", "rb") as f:
        assert (
            sha(b"".join(itertools.islice(f, 35057)))
            == cov["warm_identical_feedback_sha256"]
        )
    out = []
    for mid, rows_ in allmonths.items():
        d, c, y, z, rs = zip(*rows_, strict=True)
        out.append(
            Assessment(
                mid, d, np.asarray(c), np.asarray(y, np.int8), np.asarray(z, bool), rs
            )
        )
    return out, dict(
        raw_records=rows,
        raw_sha256=receipt.get("raw_response_sha256"),
        assessed_file_sha256=digest(folder / "assessment.csv.gz"),
        released_file_sha256={
            s: digest(folder / f"feedback_{s}.csv.gz") for s in SCENARIOS
        },
        eligible_hours=sum(len(b.y) for b in out),
        validated_source_periods=len(period),
        validated_zero_and_missing_runs=len(recs),
        heldout_dates=sum(int(h) for _, h in dates.values()),
        warm=stat["warm"],
        target=stat["target"],
    )


def services(run, a, t):
    found = []
    if t == run.cut and a in ("topology", "warm_tree"):
        found.extend(
            (t, "warm", rank["winner"], rank["parent"])
            for rank in run.greedy
            if rank["strict"]
        )
    if a in run.paths:
        h = run.paths[a]
        for effect, org, _, serving in h.installs:
            if effect == t:
                r = h.steps[org - run.cut]["rank"]
                if r["edit"] == "split":
                    found.append(
                        (
                            org,
                            "immediate" if a == "immediate" else "confirmed",
                            serving,
                            r["parent"],
                        )
                    )
    return found


def counts(m):
    n = int(m.counts.sum())
    a = int(m.a.sum())
    b = m.block
    return dict(
        known_a=a,
        complete=n,
        discordant=int(m.counts[:, 1:3].sum()),
        a_only=a - n,
        b_only=int(((b.y[:, 0] < 0) & (b.y[:, 1] >= 0)).sum()),
        neither=int((b.y < 0).all(axis=1).sum()),
    )


def served(run, a, t):
    if t >= run.cut and a in run.paths:
        return run.paths[a].steps[t - run.cut]["served"]
    if a == "bank":
        return None
    if t < run.cut or a == "base":
        return ZERO
    return run.tree if a == "warm_tree" else run.warm


def rank_check(note, r, t, run, rule):
    r19.rank_check(note, r, t)
    if r is None:
        return
    cnt = Counter()
    for u in r["history"]:
        cnt.update(counts(run.months[u]))
    check_values(
        note,
        support_rule=rule,
        known_a_rows=cnt["known_a"],
        complete_rows=cnt["complete"],
        discordant_rows=cnt["discordant"],
        a_only_rows=cnt["a_only"],
        b_only_rows=cnt["b_only"],
        neither_rows=cnt["neither"],
        a_zero_rows=sum(int(run.months[u].a[:, 0].sum()) for u in r["history"]),
        a_one_rows=sum(int(run.months[u].a[:, 1].sum()) for u in r["history"]),
        eligible_a_splits=r["eligible_a"],
        eligible_legacy_splits=r["eligible_legacy"],
        legal_split_locations=r["legal"],
        blocked_by_legacy_locations=r["eligible_a"] - r["eligible_legacy"],
        ineligible_split_candidates=r["blocked"] * 121,
    )


def issue_meta(r, rec, t):
    histories = {}
    stats = Counter()
    for a, meta in rec["arms"].items():
        tr = served(r, a, t)
        assert r19.treeval(meta["tree"]) == tr
        path = r.paths.get(a)
        step = path.steps[t - r.cut] if t >= r.cut and path else None
        rank = step["rank"] if step else None
        rule = "complete_discordant" if a == "legacy" else "known_a"
        rank_check(meta["ranking"], rank, t, r, rule)
        histories[a] = rank["history"] if rank else None
        if rank:
            stats.update(
                rankings=1,
                scored_candidates=rank["candidate_count"],
                eligible_a=rank["eligible_a"],
                eligible_legacy=rank["eligible_legacy"],
                actual_eligible=rank["eligible"],
            )
        if step and step["shadow"] is not None:
            rv = path.stages[t]
            check_values(meta, review_origin=rv["origin"], shadow_index=step["index"])
            assert (
                r19.treeval(meta["shadow_tree"]) == rv["challenger"]
                and r19.treeval(meta["parent_tree"]) == rv["parent"]
                and r19.treeval(meta["nominee_tree"])
                == (rv["challenger"] if rv["origin"] == t else None)
            )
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
            e = meta["immediate_edit"]
            check_values(
                e,
                origin=t,
                block_id=t,
                effective_issue_id=t,
                edit=rank["edit"],
                predicate=rank["predicate"],
                path=list(rank["path"]),
            )
            assert (
                r19.treeval(e["incumbent_tree"]) == rank["inc"]
                and r19.treeval(e["nominee_tree"]) == rank["winner"]
                and r19.treeval(e["parent_tree"]) == rank["parent"]
            )
            stats["immediate_edits"] += 1
        else:
            assert meta["immediate_edit"] is None
        for n, (org, src, actual, cf) in zip(
            meta["service_comparisons"], services(r, a, t), strict=True
        ):
            check_values(n, origin=org, block_id=t, source=src)
            assert (
                r19.treeval(n["tree"]) == actual and r19.treeval(n["parent_tree"]) == cf
            )
    return histories, stats


def release_meta(r, t, tail, rec):
    m = r.months[t]
    cnt = counts(m)
    b = m.block
    y = b.y
    mask = {k + "_count": v for k, v in cnt.items()}
    stats = Counter()
    for a, note in rec.items():
        west = r.scalars[t][a]
        q = r.forecasts[t][a]
        l0 = -np.log1p(-west)
        l1 = -np.log(west)
        zero = fsum(l0 * m.a[:, 0])
        one = fsum(l1 * m.a[:, 1])
        lc = fsum(
            l0 * (m.counts[:, 0] + m.counts[:, 2])
            + l1 * (m.counts[:, 1] + m.counts[:, 3])
        )
        joint = fsum((-np.log(q) * m.counts).ravel())
        check_values(
            note,
            block_id=t,
            row_count=len(y),
            terminal=tail,
            feedback_sha256=sha(encoded(y, "i1")),
            a_zero_count=int(m.a[:, 0].sum()),
            a_one_count=int(m.a[:, 1].sum()),
            **mask,
        )
        check_values(
            note["served_scores"],
            a_loss=zero + one,
            a_zero_loss=zero,
            a_one_loss=one,
            complete_a_loss=lc,
            complete_joint_loss=joint,
        )
        stats["served_scores"] += 1
        h = r.paths.get(a)
        row = h.settled.get(t) if h else None
        if row:
            rv = h.stages[t]
            stage = note["progress"]
            used = row["applied"]
            cf = rv["parent"]
            check_values(
                stage,
                block_id=t,
                origin=rv["origin"],
                shadow_index=rv["sent"].index(t) + 1,
                used=used,
                discarded=not used,
                terminal=tail,
                known_a_count=cnt["known_a"],
                complete_count=cnt["complete"],
                discordant_count=cnt["discordant"],
            )
            if used:
                ids = rv["used"][: rv["used"].index(t) + 1]
                cs = Counter()
                for i in ids:
                    cs.update(counts(r.months[i]))
                check_values(
                    stage,
                    gain=row["gain"],
                    incumbent_loss=row["old"],
                    nominee_loss=row["new"],
                    parent_loss=fsum(loss_cells(m, GRID[r19.routing(cf)]))
                    if cf
                    else None,
                    cumulative_gain=row["total"],
                    panels_used=len(ids),
                    cumulative_known_a=cs["known_a"],
                    cumulative_complete=cs["complete"],
                    cumulative_discordant=cs["discordant"],
                )
                stats["credited"] += 1
            else:
                assert all(
                    stage[k] is None
                    for k in (
                        "gain",
                        "incumbent_loss",
                        "nominee_loss",
                        "parent_loss",
                        "cumulative_gain",
                    )
                )
                stats["discarded"] += 1
            if row["stop"]:
                n = note["review"]
                check_values(
                    n,
                    origin=rv["origin"],
                    block_id=t,
                    reason=rv["closed"],
                    qualified=rv["closed"] == "upper",
                    terminal=tail,
                    installed=rv["effective"] is not None,
                    effective_issue_id=rv["effective"],
                    issued_issue_ids=rv["sent"],
                    discarded_issue_ids=rv["sent"][len(rv["used"]) :],
                    cumulative_gain=rv["gain"],
                    cumulative_known_a=cs["known_a"],
                    cumulative_complete=cs["complete"],
                    cumulative_discordant=cs["discordant"],
                )
                for k, tr in [
                    ("incumbent", rv["inc"]),
                    ("nominee", rv["challenger"]),
                    ("parent", cf),
                ]:
                    assert r19.treeval(n[k + "_tree"]) == tr
                    check_values(
                        n,
                        **{
                            k + "_loss": fsum(
                                fsum(loss_cells(r.months[i], GRID[r19.routing(tr)]))
                                for i in rv["used"]
                            )
                            if tr
                            else None
                        },
                    )
                check_values(
                    n,
                    split_gain_over_parent=n["parent_loss"] - n["nominee_loss"]
                    if cf
                    else None,
                )
                stats[rv["closed"]] += 1
                stats["installs"] += int(rv["effective"] is not None)
            else:
                assert note["review"] is None
        else:
            assert note["progress"] is None and note["review"] is None
        for stage, (org, src, tr, cf) in zip(
            note["split_service"], services(r, a, t), strict=True
        ):
            old = fsum(loss_cells(m, GRID[r19.routing(cf)]))
            new = fsum(loss_cells(m, GRID[r19.routing(tr)]))
            check_values(
                stage,
                origin=org,
                source=src,
                block_id=t,
                terminal=tail,
                known_a_count=cnt["known_a"],
                complete_count=cnt["complete"],
                discordant_count=cnt["discordant"],
                tree_loss=new,
                parent_loss=old,
                gain_over_parent=old - new,
            )
            stats["split_service"] += 1
    return stats


def originals(directory, blocks, runs):
    result = defaultdict(dict)
    hashes = {}
    stats = Counter()
    err = Counter()
    with ExitStack() as stack:
        panels, bases, weights, shadows, services_ = (
            r20.table_reader(stack, directory, f + ".csv.gz")
            for f in ("panels", "bases", "bank_weights", "shadows", "split_service")
        )
        assert panels.fieldnames == [
            "scenario",
            "clock",
            "phase",
            "block",
            "month",
            "issue_time",
            "timestamp",
            "cell",
            *(f"p_{a}_{k}" for a in ARMS for k in CODES),
            *("m_" + a for a in ARMS),
        ]
        panels_by = itertools.groupby(
            panels, lambda v: (v["scenario"], v["clock"], int(v["block"]))
        )
        for s in SCENARIOS:
            for c in CLOCKS:
                run = runs[s, c]
                run.identity = {}
                for t, b in enumerate(blocks[s]):
                    key, rs = next(panels_by)
                    assert key == (s, c, t)
                    rows = list(rs)
                    m = run.months[t]
                    n = len(b.y)
                    assert len(rows) == n
                    mo = r12.name(b.mid)
                    key = dict(scenario=s, clock=c, block=str(t))
                    ab = []
                    h = hashlib.sha256()
                    for dt, cell, row in zip(b.dates, b.cells, rows, strict=True):
                        stamp = dt.isoformat()
                        subset(
                            row,
                            dict(
                                timestamp=stamp,
                                month=mo,
                                issue_time=b.dates[0].isoformat(),
                                cell=str(cell),
                                phase="warm" if t < run.cut else "scored",
                            ),
                        )
                        entry = next(bases)
                        subset(entry, key | {"timestamp": stamp})
                        ab.append(
                            [float(entry["q" + code]) for code in CODES]
                            + [float(entry["m"])]
                        )
                    ab = np.asarray(ab)
                    assert np.array_equal(m.aux[b.cells], ab[:, :4]) and np.array_equal(
                        m.direct[b.cells], ab[:, 4]
                    )
                    stats["original_bases"] += n
                    vals = np.asarray([list(x.values())[8:] for x in rows], dtype=float)
                    p = {}
                    west = {}
                    sj = {}
                    sa = {}
                    for j, a in enumerate(ARMS):
                        y = vals[:, 4 * j : 4 * j + 4]
                        x = vals[:, 4 * len(ARMS) + j]
                        p[a] = y
                        west[a] = x
                        expect = run.forecasts[t][a][b.cells]
                        e = float(abs(y - expect).max())
                        d = float(abs(x - run.scalars[t][a][b.cells]).max())
                        assert (
                            e < 5e-12
                            and d < 5e-12
                            and np.all(y > 0)
                            and np.all(x > 0)
                            and np.all(x < 1)
                            and np.all(abs(y.sum(axis=1) - 1) < 1e-12)
                        ), (s, c, t, a, e, d)
                        err["joint"] = max(err["joint"], e)
                        err["direct_a"] = max(err["direct_a"], d)
                        stats["original_joint_and_west_pairs"] += n
                        assert np.all(abs(y[:, 1] + y[:, 3] - x) < 3e-13)
                        for ids in ([0, 2], [1, 3]):
                            assert np.all(
                                abs(
                                    y[:, ids] / y[:, ids].sum(axis=1)[:, None]
                                    - ab[:, ids] / ab[:, ids].sum(axis=1)[:, None]
                                )
                                < 5e-13
                            )
                        run.identity[t, a, served(run, a, t)] = int(
                            (x == ab[:, 1] + ab[:, 3]).sum()
                        )
                        z = encoded(y)
                        h.update(z)
                        sj[a] = sha(z)
                        z = encoded(x)
                        h.update(z)
                        sa[a] = sha(z)
                    if t >= run.cut:
                        result[s, c][t] = (p, west)
                        w = []
                        for j in range(len(r19.BANK)):
                            row = next(weights)
                            subset(
                                row,
                                key | dict(month=mo, arm="bank", expert_index=str(j)),
                            )
                            w.append(float(row["weight"]))
                        e = float(abs(np.asarray(w) - run.bank[t]).max())
                        assert e < 3e-10 and abs(fsum(w) - 1) < 1e-13
                        err["bank_weights"] = max(err["bank_weights"], e)
                        h.update(encoded(w))
                        stats["weights"] += len(w)
                    for a in MODES:
                        head = run.paths.get(a)
                        stage = head.stages.get(t) if head else None

                        def read_vectors(fields, trees, table, meta):
                            js = [[] for _ in trees]
                            sc = [[] for _ in trees]
                            for dt in b.dates:
                                row = next(table)
                                subset(
                                    row,
                                    key
                                    | meta
                                    | dict(arm=a, month=mo, timestamp=dt.isoformat()),
                                )
                                for j, (name, tr) in enumerate(
                                    zip(fields, trees, strict=True)
                                ):
                                    vv = [row[name + "_" + k] for k in CODES]
                                    ww = row["m_" + name]
                                    if tr is None:
                                        assert vv == [""] * 4 and ww == ""
                                    else:
                                        js[j].append(list(map(float, vv)))
                                        sc[j].append(float(ww))
                            out = []
                            for j, tr in enumerate(trees):
                                if tr is None:
                                    out.append(None)
                                    continue
                                jj, aa = np.asarray(js[j]), np.asarray(sc[j])
                                np.testing.assert_allclose(
                                    jj, pr(m, tr)[b.cells], atol=1e-11, rtol=0
                                )
                                np.testing.assert_allclose(
                                    aa, direct_pr(m, tr)[b.cells], atol=1e-11, rtol=0
                                )
                                run.identity[t, a, tr] = int(
                                    (aa == ab[:, 1] + ab[:, 3]).sum()
                                )
                                out.append((jj, aa))
                                stats["prospective_and_service_vector_pairs"] += n
                            return out

                        if stage:
                            ix = stage["sent"].index(t) + 1
                            v = read_vectors(
                                ("inc", "nom", "parent"),
                                (stage["inc"], stage["challenger"], stage["parent"]),
                                shadows,
                                dict(origin=str(stage["origin"]), shadow_index=str(ix)),
                            )
                            assert np.array_equal(v[0][0], p[a]) and np.array_equal(
                                v[0][1], west[a]
                            )
                            for ii in (0, 1):
                                for z in v[1:]:
                                    if z is not None:
                                        h.update(encoded(z[ii]))
                        for j, (org, src, tr, cf) in enumerate(services(run, a, t)):
                            v = read_vectors(
                                ("tree", "parent"),
                                (tr, cf),
                                services_,
                                dict(
                                    origin=str(org), source=src, comparison_index=str(j)
                                ),
                            )
                            for ii in (0, 1):
                                for z in v:
                                    h.update(encoded(z[ii]))
                    hashes[s, c, t] = dict(
                        panel_sha256=h.hexdigest(),
                        arm_sha256=sj,
                        arm_m_sha256=sa,
                        original_q_sha256=sha(encoded(ab[:, :4])),
                        original_m_sha256=sha(encoded(ab[:, 4])),
                        features_sha256=sha(encoded(BITS[b.cells], "i1")),
                    )
        assert (
            next(panels_by, None)
            is next(bases, None)
            is next(weights, None)
            is next(shadows, None)
            is next(services_, None)
            is None
        )
    for c, gap in CLOCKS.items():
        for t in range(len(blocks["natural"])):
            a = hashes["permanent", c, t]
            b = hashes["natural", c, t]
            if t < WARM + gap:
                assert a == b
                stats["common_prefix_issues"] += 1
            for mode in ARMS:
                if a["arm_sha256"][mode] != b["arm_sha256"][mode]:
                    stats["changed_joint_policy_issues_across_feedback"] += 1
                if (
                    mode == "legacy"
                    and a["arm_m_sha256"][mode] != b["arm_m_sha256"][mode]
                ):
                    stats["changed_legacy_west_issues_across_feedback"] += 1
                if mode != "legacy":
                    assert a["arm_m_sha256"][mode] == b["arm_m_sha256"][mode], (
                        c,
                        t,
                        mode,
                    )
                    stats["identical_west_across_feedback_by_policy"] += 1
    return result, hashes, dict(counts=stats, max_absolute_error=err)


def ledgers(directory, blocks, runs, issued):
    cut = read(directory / "commission.json")["scenarios"]
    fingerprints = {s: {} for s in SCENARIOS}
    total = Counter()
    decisions = {s: {} for s in SCENARIOS}
    with ExitStack() as stack:
        files = [
            map(json.loads, stack.enter_context(gzip.open(directory / n, "rt")))
            for n in (
                "issues.jsonl.gz",
                "commitments.jsonl.gz",
                "calendar_counts.jsonl.gz",
            )
        ]
        issue, chain, cals = files
        for s in SCENARIOS:
            for clk, gap in CLOCKS.items():
                B = blocks[s]
                end = len(B)
                run = runs[s, clk]
                fp = hashlib.sha256()
                prev = "0" * 64
                sealed = cut[s]["clocks"][clk]

                def event(expected):
                    nonlocal prev
                    row = next(chain)
                    check_values(row, previous=prev, scenario=s, clock=clk, **expected)
                    body = dict(row)
                    prev = body.pop("sha256")
                    assert prev == sha(compact(body))
                    fp.update(compact(row))
                    return prev

                for a, note in sealed.items():
                    check_values(
                        note,
                        arrived_warm_block_ids=[m.t for m in run.history],
                        pending_warm_block_ids=list(range(len(run.history), run.cut)),
                    )
                    if a in ("base", "bank"):
                        assert (
                            note["root_ranking"] is None and not note["warm_rankings"]
                        )
                        continue
                    rank_check(
                        note["root_ranking"],
                        run.root_rank,
                        run.cut,
                        run,
                        "complete_discordant" if a == "legacy" else "known_a",
                    )
                    assert r19.treeval(note["root_tree"]) == run.warm and r19.treeval(
                        note["tree"]
                    ) == (run.tree if a in ("warm_tree", "topology") else run.warm)
                    for rr, z in zip(
                        note["warm_rankings"],
                        run.greedy if a in ("warm_tree", "topology") else (),
                        strict=True,
                    ):
                        rank_check(rr, z, run.cut, run, "known_a")
                for t, tail in itertools.chain(
                    ((j, False) for j in range(end)),
                    ((j, True) for j in range(end - gap, end)),
                ):
                    rec = next(issue)
                    due = t if tail else t - gap if t >= gap else None
                    check_values(
                        rec,
                        scenario=s,
                        clock=clk,
                        kind="terminal" if tail else "issue",
                        block=t,
                        month=r12.name(B[t].mid),
                        due=due,
                    )
                    if due is not None:
                        b = B[due]
                        y = b.y
                        check_values(
                            rec["calendar_release"],
                            block_id=due,
                            rows=len(y),
                            complete=int(b.counts.sum()),
                            states=b.counts.sum(axis=0).tolist(),
                            west_known=int(b.a.sum()),
                            west_busy=int(b.a[:, 1].sum()),
                        )
                        signed = event(
                            dict(
                                kind="release",
                                origin=due,
                                rows=len(y),
                                terminal=tail,
                                feedback_sha256=sha(encoded(y, "i1")),
                                mask_sha256=sha(encoded(y >= 0, "u1")),
                                release_receipt_sha256=sha(compact(rec["release"])),
                            )
                        )
                        assert rec["due_commit"] == signed
                        total.update(release_meta(run, due, tail, rec["release"]))
                        total["release_commits"] += 1
                    else:
                        assert rec["due_commit"] is rec[
                            "calendar_release"
                        ] is None and all(v is None for v in rec["release"].values())
                    if not tail:
                        b = B[t]
                        hist, st = issue_meta(run, rec, t)
                        total.update(st)
                        if t == run.cut:
                            fp.update(compact(sealed))
                        signed = event(
                            dict(
                                kind="issue",
                                origin=t,
                                rows=len(b.y),
                                commissioned_sha256=sha(compact(sealed))
                                if t == run.cut
                                else None,
                                history_block_ids=hist,
                                metadata_sha256=sha(compact(rec["arms"])),
                                **issued[s, clk, t],
                            )
                        )
                        check_values(
                            rec,
                            issue_commit=signed,
                            panel_sha256=issued[s, clk, t]["panel_sha256"],
                            phase="warm" if t < run.cut else "scored",
                            issue_time=b.dates[0].isoformat(),
                            pending_origins=list(range(max(0, t - gap + 1), t + 1)),
                        )
                        z = next(cals)
                        check_values(
                            z, scenario=s, clock=clk, block=t, month=r12.name(b.mid)
                        )
                        h = run.calstate[t]
                        for k in ("pooled", "quarter", "month"):
                            assert (
                                sha(encoded(z["direct_" + k], ">i8")) == h["direct"][k]
                            )
                        for k, field in [("pooled", "overall"), ("quarter", "quarter")]:
                            assert sha(encoded(z["joint_" + k], ">i8")) == h[field]
                        assert z["rolling"] == [
                            [u, int(B[u].a.sum()), int(B[u].a[:, 1].sum())]
                            for u in range(max(0, t - gap - 3), t - gap + 1)
                        ]
                        total["issue_commits"] += 1
                    else:
                        assert (
                            rec["pending_origins"] == list(range(t + 1, end))
                            and rec["arms"] == {}
                        )
                    fp.update(compact(rec))
                fingerprints[s][clk] = fp.hexdigest()
                decisions[s][clk] = {
                    a: dict(
                        reviews=Counter(rv["closed"] for rv in h.reviews),
                        installs=len(h.installs),
                    )
                    for a, h in run.paths.items()
                }
        assert all(next(f, None) is None for f in files)
    return fingerprints, dict(counts=total, decisions=decisions)


DESIGNS = ("west", "exclusive")
SIDE = ("westbound", "eastbound")


def datekeys(stamps):
    return [
        [
            hashlib.sha256(f"BGT-R15-allocation-v1|{dt}|{side}".encode()).digest()
            for side in DIRECTIONS
        ]
        for dt in stamps
    ]


def plan(design, q, m, stamps, key):
    west = design == "west"
    n = len(m)
    d = (
        np.zeros(n, np.int8)
        if west
        else np.asarray(
            [
                int(p[2] > p[1] or p[2] == p[1] and h[1] < h[0])
                for p, h in zip(q, key, strict=True)
            ],
            np.int8,
        )
    )
    z = m if west else q[np.arange(n), 1 + d]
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
            within_hour_direction_ties=0 if west else int((q[:, 1] == q[:, 2]).sum()),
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


def west_check(rec, loss, y, select):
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
    west = y[:, 0]
    state = y[:, 0] + 2 * y[:, 1]
    f = r19.possible(y)
    n = len(west)
    if paired:
        qq, mm, other = ref
        L = loss_a(mm) - loss_a(m)
        J = np.log(q) - np.log(qq)
        check_values(
            rec,
            changed_west=int((m != mm).sum()),
            materially_changed_west=int((abs(m - mm) > 1e-12).sum()),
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
        west_check(rec["west"][tag], L, west, select)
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
        known = (west >= 0) if design == "west" else full
        z = np.where(west >= 0, west, 0) if design == "west" else state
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
                ex = m[j] if design == "west" else q[j, 1 + a[j]]
                check_values(
                    zz,
                    shifts=len(j),
                    valid_shifts=len(iv),
                    partial_or_unknown=len(j) - len(iv),
                    observed_hits=g if len(iv) else None,
                    additive_observed_hits=g,
                    hit_rate=rate(g, len(iv)),
                    identified_hits=int(low[j].sum()),
                    possible_hits=int(high[j].sum()),
                    unresolved=int((low[j] != high[j]).sum()),
                    expected_hits=fsum(ex),
                )


def outcomes(directory, assessment, blocks, original):
    R = read(directory / "results.json")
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
    hold = np.asarray([audit_day(d) for d in dates])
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
                    keys = datekeys(stamps)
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
                                    (b.y[i, 0] >= 0)
                                    if design == "west"
                                    else full[st + i]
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
                                        west="" if b.y[i, 0] < 0 else str(b.y[i, 0]),
                                        east="" if b.y[i, 1] < 0 else str(b.y[i, 1]),
                                        west_audit_date=str(int(hold[st + i])),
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
                loss = (loss_a(m["legacy"]) - loss_a(m["a_support"]))[:, [0, 1, 0, 1]]
                joint = np.log(q["a_support"]) - np.log(q["legacy"])
                for a, b in itertools.combinations(ARMS, 2):
                    term = np.log(q[a]) - np.log(q[b])
                    binary = (loss_a(m[b]) - loss_a(m[a]))[:, [0, 1, 0, 1]]
                    assert float(np.abs(term - binary).max()) < 1e-12
                    stats["common_conditional_complete_state_gain_identities"] += (
                        term.size
                    )
                for kind, delta, use in [
                    ("withheld_west_loss", loss, hold & (y[:, 0] < 0)),
                    ("all_west_loss", loss, y[:, 0] < 0),
                    ("joint_loss", joint, ~full),
                    *(
                        (
                            k + "_hits",
                            payoff(ac[k, "a_support"], k) - payoff(ac[k, "legacy"], k),
                            y[:, 0] < 0 if k == "west" else ~full,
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
                        audit_valid_west=int((hold[ix] & (known[:, 0] >= 0)).sum()),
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
                        report["all"]["comparisons"]["a_support_vs_" + k]["west"][
                            "withheld"
                        ]
                    )
                    for k in ("legacy", "root")
                }
        assert all(next(rr, None) is None for rr in (selections, ties, witness))
    for c in CLOCKS:
        l = stored["permanent", c]
        r = stored["natural", c]
        for tag, k, ix in periods:
            rr = R["telemetry"][c][tag][k] if k else R["telemetry"][c][tag]
            for a in ARMS:
                score_check(
                    rr["arms"][a],
                    l[0][a][ix],
                    l[1][a][ix],
                    {d: l[2][d, a][ix] for d in DESIGNS},
                    y[ix],
                    hold[ix],
                    (r[0][a][ix], r[1][a][ix], {d: r[2][d, a][ix] for d in DESIGNS}),
                )
                stats["cross_view_pairs"] += 1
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
    return dict(counts=stats, west_withheld_gains=prim)


def costs(work, blocks, runs):
    """Reprice all three work phases including live buffers, score workspace and calendar queues."""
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
            west_updates=known,
            west_busy=busy,
            west_missing=rows - known,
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
                distinct = 1
                tr = served(run, a, j)
                for _, _, act, cf in services(run, a, j):
                    distinct += int(act != tr) + int(cf != tr)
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
                        distinct += 1 + int(
                            rev["parent"] is not None and rev["parent"] != tr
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
                w["service_comparison_loss_rows"] += 2 * e * len(services(run, a, j))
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
                ident = run.identity[j, a, tr]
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
                    if step and step["shadow"] is not None:
                        rev = model.stages[t]
                        extra += 1
                        route(rev["challenger"], w, t)
                        if rev["parent"] and rev["parent"] != tr:
                            extra += 1
                            route(rev["parent"], w, t)
                        w.update(shadow_panels=1, shadow_rows=num)
                    for _, _, left, right in services(run, a, t):
                        w["service_comparisons"] += 1
                        for x in (left, right):
                            if x != tr:
                                extra += 1
                                route(x, w, t)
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


def isolated_canary(directory):
    """Replay the sealed permanent worker with an altered evaluator file planted at the denied path."""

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
            if date.year >= 2018:
                for k, allow in zip(DIRECTIONS, allowed(date, "permanent", True)):
                    if not allow and row[k] != "":
                        row[k] = str(1 - int(row[k]))
                        row[k + "_count"] = "25" if row[k] == "1" else "0"
                        mutations += 1
            w.writerow(row)
    poison = plain.getvalue().encode()
    src_hash = sha(gzip.decompress((src / "assessment.csv.gz").read_bytes()))
    poison_hash = sha(poison)
    assert mutations > 0 and src_hash != poison_hash
    with tempfile.TemporaryDirectory(prefix="r21-verified-inputs-") as private:
        stage = Path(private)
        outputs = stage / "output"
        inputs = list(lock["runtime_modules"])
        with ZipFile(HERE / "execution_files.zip") as z:
            for name in inputs:
                dest = stage / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(z.read(name))
                assert digest(dest) == lock["sha256"][name]
        shutil.copyfile(src / "feedback_permanent.csv.gz", stage / "feedback.csv.gz")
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
            scenario="permanent",
            action="issue",
            arguments=[
                "--feedback",
                str(stage / "feedback.csv.gz"),
                "--output-dir",
                str(outputs),
                "--scenario",
                "permanent",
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
            "permanent"
        ]
        assert rec == recorded
        for name, v in rec["sha256"].items():
            assert digest(outputs / name) == v
        bound = read(outputs / "boundary.json")
        assert bound == read(directory / "boundary.json")["scenarios"]["permanent"]
    return dict(
        changed_known_assessment_bits=mutations,
        clean_assessment_decoded_sha256=src_hash,
        mutated_assessment_decoded_sha256=poison_hash,
        verified_unchanged_native_artifacts=len(rec["sha256"]),
        native_permanent_fingerprints=rec["forecast_fingerprints"],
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
                    "calendar_" + a for a in ("base", "month", "pooled", "rolling")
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
                    a if a in ("pooled", "rolling", "month") else "base"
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
        == "39da2b1f3b2d4806c1f8542e1d8e3e0c249f9fefd23d793a4caaffb1c4cbd616"
    )
    sealed_pathway = read(reg)["archived_pathway_sha256"]
    with ZipFile(HERE / "pre_acquisition/pathways.zip") as z:
        assert set(z.namelist()) == set(sealed_pathway) and all(
            sha(z.read(k)) == v for k, v in sealed_pathway.items()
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
    authorization = src.parent / acquired["authorization_receipt"]
    assert digest(authorization) == acquired["authorization_sha256"]
    check_values(
        read(authorization),
        joint_protocol_sha256=digest(reg),
        source_registration_sha256=digest(src),
    )
    dates = [
        read(src)["sealed_utc"],
        read(reg)["locked_utc"],
        acquired["request_started_utc"],
        acquired["response_file_utc"],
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


def mechanism(directory, runs):
    rec = read(directory / "mechanism.json")
    streams = {}
    checked = Counter()
    for name, v in (rec["ledger_sha256"] | rec["output_sha256"]).items():
        assert digest(directory / name) == v
    for s, v in rec["feedback_sha256"].items():
        assert digest(HERE / "source" / f"feedback_{s}.csv.gz") == v
    for k, n in rec["output_rows"].items():
        with (directory / k).open(newline="") as f:
            streams[k] = list(csv.DictReader(f))
        assert len(streams[k]) == n

    def compare(row, **kw):
        for k, v in kw.items():
            if isinstance(v, (float, np.floating)):
                close(float(row[k]), v, 2e-8)
            else:
                assert row[k] == ("" if v is None else str(v)), (k, row[k], v)

    for (s, c), r in runs.items():
        end = len(r.months)
        start = r.cut
        report = rec["scenarios"][s][c]
        check_values(
            report,
            issues=end - start,
            terminal_releases=CLOCKS[c],
            nonterminal_releases=end - start - CLOCKS[c],
        )

        def parts(m, p):
            z = -np.log1p(-p)
            o = -np.log(p)
            l0 = fsum(z * m.a[:, 0])
            l1 = fsum(o * m.a[:, 1])
            return dict(
                a_loss=l0 + l1,
                a_zero_loss=l0,
                a_one_loss=l1,
                complete_a_loss=fsum(
                    z * (m.counts[:, 0] + m.counts[:, 2])
                    + o * (m.counts[:, 1] + m.counts[:, 3])
                ),
            )

        @lru_cache(None)
        def metric(t, tr):
            return parts(r.months[t], direct_pr(r.months[t], tr))

        def span(tag, ts, old, new):
            ids = list(ts)
            v = Counter(
                months=len(ids), intended=sum(len(r.months[t].block.y) for t in ids)
            )
            v.update(dict.fromkeys(counts(r.months[start]), 0))
            for t in ids:
                v.update(counts(r.months[t]))
            for k in ("a_loss", "a_zero_loss", "a_one_loss", "complete_a_loss"):
                v[k + "_gain"] = fsum(
                    metric(t, old)[k] - metric(t, new)[k] for t in ids
                )
            return {tag + "_" + k: x for k, x in v.items()}

        def sides(rr):
            if rr["edit"] != "split":
                return (None,) * 4
            branch = next(
                mask
                for _, path, mask, _ in r19.regions(rr["inc"])
                if path == rr["path"]
            )
            f = BITS[:, rr["predicate"]].astype(bool)
            return tuple(
                sum(
                    int(
                        (
                            r.months[t].a.sum(axis=1)
                            if k == "a"
                            else r.months[t].counts[:, 1:3].sum(axis=1)
                        )[branch & side].sum()
                    )
                    for t in rr["history"]
                )
                for k in ("a", "discordant")
                for side in (~f, f)
            )

        for a in ARMS:
            obs = Counter()
            for t in range(start, end):
                obs.update(parts(r.months[t], r.scalars[t][a]))
            summary = report["arms"][a]
            check_values(summary["loss_on_feedback"], **obs)
            if a in ("bank", "month", "pooled", "rolling"):
                continue
            h = r.paths.get(a)
            initial = (
                r.tree
                if a in ("topology", "warm_tree")
                else ZERO
                if a == "base"
                else r.warm
            )
            edits = {
                at: (org, old, new) for at, org, old, new in (h.installs if h else [])
            }
            changes = sorted({start, *edits})
            rv = {v["origin"]: v for v in h.reviews} if h else {}

            def scoped(f):
                return [
                    z
                    for z in streams[f + ".csv"]
                    if (z["scenario"], z["clock"], z["arm"]) == (s, c, a)
                ]

            def parse(row, k):
                return r19.treeval(json.loads(row[k])) if row[k] else None

            for row, t, u in zip(
                scoped("state_runs"), changes, changes[1:] + [end], strict=True
            ):
                org, old, new = edits.get(t, (None, initial, initial))
                assert parse(row, "tree") == new and parse(row, "old") == old
                compare(
                    row,
                    start_block=t,
                    end_block=u - 1,
                    leaves=r19.leaves(new),
                    distinct_offsets=len(set(r19.routing(new))),
                    **span("service", range(t, u), old, new),
                    **span("suffix", range(t, end), old, new),
                )
            tables = {("warm_root", start, 0): r.root_rank} if a != "base" else {}
            if a in ("topology", "warm_tree"):
                tables.update(
                    {("warm", start, i): z for i, z in enumerate(r.greedy, 1)}
                )
            for step in h.steps if h else []:
                if step["rank"]:
                    tables["scored", step["t"], 0] = step["rank"]
            for row in scoped("fit_support"):
                k = row["phase"], int(row["block"]), int(row["step"])
                z = tables.pop(k)
                cnt = Counter()
                for u in z["history"]:
                    cnt.update(counts(r.months[u]))
                assert z["history"] == json.loads(row["history"])
                al, ah, dl, dh = sides(z)
                pg = (
                    z["parent_loss"] - z["losses"][z["winner"]]
                    if z["edit"] == "split"
                    else None
                )
                compare(
                    row,
                    **cnt,
                    support_rule="complete_discordant" if a == "legacy" else "known_a",
                    rank_edit=z["edit"],
                    strict=z["strict"],
                    ranked_candidates=z["candidate_count"],
                    legal_split_locations=z["legal"],
                    eligible_a_splits=z["eligible_a"],
                    eligible_legacy_splits=z["eligible_legacy"],
                    blocked_by_legacy_locations=z["eligible_a"] - z["eligible_legacy"],
                    eligible_splits=z["eligible"],
                    ineligible_split_candidates=121 * z["blocked"],
                    distinct_partitions=z["partitions"],
                    distinct_score_partitions=z["distinct_score_partitions"],
                    a_low=al,
                    a_high=ah,
                    discordant_low=dl,
                    discordant_high=dh,
                    history_gain=z["losses"][z["inc"]] - z["losses"][z["winner"]],
                    history_gain_vs_parent=pg,
                )
            assert not tables
            for row in scoped("stage_service"):
                t = int(row["block"])
                v = h.stages[t]
                ex = h.settled[t]
                st = v["sent"].index(t) + 1
                pg = (
                    None
                    if v["parent"] is None
                    else metric(t, v["parent"])["a_loss"]
                    - metric(t, v["challenger"])["a_loss"]
                )
                m1, m2 = metric(t, v["inc"]), metric(t, v["challenger"])
                compare(
                    row,
                    origin=v["origin"],
                    stage=st,
                    used=ex["applied"],
                    terminal=ex["terminal"],
                    **counts(r.months[t]),
                    gain=ex["gain"],
                    zero_gain=m1["a_zero_loss"] - m2["a_zero_loss"],
                    one_gain=m1["a_one_loss"] - m2["a_one_loss"],
                    complete_a_gain=m1["complete_a_loss"] - m2["complete_a_loss"],
                    gain_vs_parent=pg,
                    cumulative_decision_gain=ex["total"] if ex["applied"] else None,
                    decision=ex["stop"]
                    or (
                        "continue"
                        if ex["applied"]
                        else "discarded_after_" + v["closed"]
                    ),
                )
            rows = scoped("review_service")
            assert len(rows) == (len(edits) if a == "immediate" else len(rv))
            for row in rows:
                t = int(row["origin"])
                z = h.steps[t - start]["rank"]
                v = rv.get(t)
                i = v["effective"] if v else t
                comparable = list(v["used"] if v else [])
                old, new = z["inc"], z["winner"]
                stop = next((t for t in changes if i is not None and t > i), end)

                def gain(k, old):
                    return (
                        fsum(metric(j, old)[k] - metric(j, new)[k] for j in comparable)
                        if comparable and old
                        else None
                    )

                compare(
                    row,
                    issued=len(v["sent"]) if v else 0,
                    used=len(comparable),
                    discarded=len(v["sent"]) - len(comparable) if v else 0,
                    effective_issue=i,
                    installed=i is not None,
                    terminal=v["terminal"] if v else False,
                    gain=gain("a_loss", old),
                    zero_gain=gain("a_zero_loss", old),
                    one_gain=gain("a_one_loss", old),
                    gain_vs_parent=gain("a_loss", z["parent"]),
                    reason=v["closed"] if v else "immediate",
                    edit=z["edit"],
                    predicate=z["predicate"],
                    **span(
                        "service", range(i, stop) if i is not None else (), old, new
                    ),
                    **span("suffix", range(i, end) if i is not None else (), old, new),
                )
                assert parse(row, "old_tree") == old and parse(row, "new_tree") == new
            for row in scoped("split_parent"):
                t = int(row["origin"])
                src = row["source"]
                new = parse(row, "split")
                z = (
                    next(v for v in r.greedy if v["winner"] == new)
                    if src == "warm"
                    else h.steps[t - start]["rank"]
                )
                par = z["parent"]
                assert parse(row, "parent") == par
                al, ah, dl, dh = sides(z)
                v = rv.get(t) if src in ("confirmed", "uninstalled") else None
                i = v["effective"] if v else t

                def g(k):
                    return (
                        metric(i, par)[k] - metric(i, new)[k] if i is not None else None
                    )

                compare(
                    row,
                    history_a_low=al,
                    history_a_high=ah,
                    history_discordant_low=dl,
                    history_discordant_high=dh,
                    also_legacy_eligible=bool(dl and dh),
                    history_gain_vs_parent=z["parent_loss"] - z["losses"][new],
                    first_issue=i,
                    first_intended=len(r.months[i].block.y) if i is not None else 0,
                    first_gain_vs_parent=g("a_loss"),
                    first_zero_gain_vs_parent=g("a_zero_loss"),
                    first_one_gain_vs_parent=g("a_one_loss"),
                    confirmation_gain_vs_parent=fsum(
                        metric(j, par)["a_loss"] - metric(j, new)["a_loss"]
                        for j in v["used"]
                    )
                    if v
                    else None,
                    equals_served=new == served(r, a, i) if i is not None else None,
                )
            for key in streams:
                checked[key] += len(scoped(key.partition(".")[0]))
    assert dict(checked) == rec["output_rows"]
    return dict(
        native_fitting_stages_and_service_rows=dict(checked),
        sha256=digest(directory / "mechanism.json"),
    )


def verify(directory):
    original, custodial = custody(directory)
    assessed, source_proof = source()
    streams = {s: supplied(assessed, s, WARM) for s in SCENARIOS}
    paths = {
        (s, c): replay(streams[s], g) for s in SCENARIOS for c, g in CLOCKS.items()
    }
    issues, hashes, comparison = originals(directory, streams, paths)
    fp, decisions = ledgers(directory, streams, paths, hashes)
    assert fp == original["forecast_fingerprints"]
    analytics = mechanism(directory, paths)
    w = read(directory / "work.json")["scenarios"]
    units = {
        s: costs(w[s], streams[s], {c: paths[s, c] for c in CLOCKS}) for s in SCENARIOS
    }
    resources = resource_receipts(directory, streams)
    scores = outcomes(directory, assessed, streams, issues)
    return dict(
        status="passed",
        verifier_sha256=digest(Path(__file__)),
        independent_predecessor_sha256=digest(PREV),
        source=source_proof,
        fixtures=fixtures(),
        custody=custodial,
        original_issuances=comparison,
        checked_decisions=decisions,
        independent_fingerprints=fp,
        mechanism=analytics,
        scores=scores,
        work=units,
        resource_checks=resources,
        price_sha256=digest(directory / "standalone_costs.json"),
        schedule_cost_sha256=digest(directory / "schedule_costs.json"),
        nonleakage_canary=isolated_canary(directory),
        scope="Elapsed runtime and Python allocations are measured by the sealed workers. Their provenance, call arithmetic and medians were checked. The file-read boundary and changed-assessment replay apply to the frozen Python learner and original feedback path.",
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(
        description=__doc__,
        epilog="The full verification reads the retained local source and original ledgers, and replays a changed-assessment canary under a temporary directory.",
    )
    cli.add_argument(
        "--directory",
        type=Path,
        default=HERE,
        help="folder containing original result files",
    )
    cli.add_argument(
        "--fixtures-only", action="store_true", help="check fabricated examples only"
    )
    cli.add_argument("--output", type=Path, help="write a deterministic JSON receipt")
    args = cli.parse_args()
    result = fixtures() if args.fixtures_only else verify(args.directory)
    data = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(data)
    else:
        print(data, end="")
