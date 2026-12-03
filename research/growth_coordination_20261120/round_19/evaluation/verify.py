"""Independent physical-hour replay of the Elliott Bay conditional direction experiment."""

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
from types import SimpleNamespace
from urllib.parse import parse_qs, urlparse
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
ROOT = HERE.parents[3]
PRIOR = ROUND.parent / "round_18/evaluation/verify.py"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


assert (
    digest(PRIOR) == "b0a08d4bcc39771e146277a51b94f9aa8b06c3cb94880cefdb077644775de3e7"
)
spec = importlib.util.spec_from_file_location("r19_prior_independent", PRIOR)
r18 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r18
spec.loader.exec_module(r18)
r17, r15, r13, r12 = r18.r17, r18.r15, r18.r13, r18.r12
close, subset, read = r13.close, r13.subset, r18.read
CLOCKS = {"delayed": 2, "prompt": 1}
WARM = 60
SCORE = 36
GRID = np.array([-1.5, -1.0, -0.5, -0.25, -0.125, 0.0, 0.125, 0.25, 0.5, 1.0, 1.5])
ZERO = 5
H = 4
BOUND = math.log(10.0)
BITS = (r15.sign_cells()[::2, :26] + 1) // 2
CODES = ("00", "10", "01", "11")
OUTCOMES = np.array([[0, 0], [1, 0], [0, 1], [1, 1]])
ARMS = (
    "grow",
    "root",
    "marg_grow",
    "marg_root",
    "base",
    "warm_root",
    "warm_tree",
    "topology",
    "immediate",
    "bank",
    "month",
    "pooled",
    "product",
)
GATES = ("grow", "root", "marg_grow", "marg_root", "topology")
fsum = math.fsum


@dataclass
class Block:
    mid: int
    dates: tuple
    cells: np.ndarray
    y: np.ndarray
    reasons: tuple
    counts: np.ndarray


def complete_counts(cells, y):
    known = (y >= 0).all(axis=1)
    idx = y[:, 0] + 2 * y[:, 1]
    return np.bincount(
        cells[known].astype(np.int64) * 4 + idx[known], minlength=72 * 4
    ).reshape((72, 4))


def calendars(blocks, gap):
    overall = np.zeros((72, 4), np.int64)
    by_month = np.zeros((12, 72, 4), np.int64)
    by_quarter = np.zeros((4, 72, 4), np.int64)
    months = []
    history = []

    def update(t):
        b = blocks[t]
        m = b.mid % 12
        overall[:] += b.counts
        by_month[m] += b.counts
        by_quarter[m // 3] += b.counts

    for t, b in enumerate(blocks):
        if t >= gap:
            update(t - gap)
        m = b.mid % 12
        global_ = (overall + 0.5) / (overall.sum(axis=1, keepdims=True) + 2)

        def shrink(x, k):
            return (x + k * global_) / (x.sum(axis=1, keepdims=True) + k)

        quarter = shrink(by_quarter[m // 3], 32)
        monthly = shrink(by_month[m], 32)
        north = quarter[:, 1] + quarter[:, 3]
        south = quarter[:, 2] + quarter[:, 3]
        prod = np.column_stack(
            (
                (1 - north) * (1 - south),
                north * (1 - south),
                (1 - north) * south,
                north * south,
            )
        )
        months.append(
            SimpleNamespace(
                t=t,
                mid=b.mid,
                counts=b.counts,
                q=quarter,
                pooled=global_,
                month=monthly,
                product=prod,
            )
        )

        def hist(n):
            return hashlib.sha256(np.asarray(n, dtype=">i8").tobytes()).hexdigest()

        history.append(
            dict(
                overall=hist(overall),
                month=hist(by_month),
                quarter=hist(by_quarter),
                complete=int(overall.sum()),
            )
        )
    return months, history


def conditional(q, coef):
    base = q[:, 1]
    other = q[:, 2]
    return base / (base + other * np.exp(-np.asarray(coef)))


def probabilities(q, coef):
    s = conditional(q, coef)
    d = q[:, 1] + q[:, 2]
    out = np.column_stack((q[:, 0], d * s, d * (1 - s), q[:, 3]))
    return np.where(np.broadcast_to(np.asarray(coef) == 0, (len(q),))[:, None], q, out)


def cell_loss(q, counts, b, criterion):
    if criterion == "cond":
        s = conditional(q, b)
        return -counts[:, 1] * np.log(s) - counts[:, 2] * np.log1p(-s)
    p = probabilities(q, b)
    n = p[:, 1] + p[:, 3]
    s = p[:, 2] + p[:, 3]
    total = counts.sum(axis=1)
    cn = counts[:, 1] + counts[:, 3]
    cs = counts[:, 2] + counts[:, 3]
    return -0.5 * (
        cn * np.log(n)
        + (total - cn) * np.log1p(-n)
        + cs * np.log(s)
        + (total - cs) * np.log1p(-s)
    )


class Surface:
    def __init__(self, months, criterion, discount=False):
        self.months = months
        self.criterion = criterion
        self.loss = np.zeros((len(BITS), len(GRID)))
        self.support = np.zeros(len(BITS), np.int64)
        self.valid = 0
        self.allcells = np.zeros(len(BITS), int)
        for pos, m in enumerate(months):
            w = (2 ** (-0.25)) ** (len(months) - 1 - pos) if discount else 1
            self.loss += w * np.column_stack(
                [cell_loss(m.q, m.counts, b, criterion) for b in GRID]
            )
            self.support += m.counts[:, 1] + m.counts[:, 2]
            self.valid += int(m.counts.sum())
            self.allcells += m.counts.sum(axis=1)
        self._fit = {}

    def best(self, mask):
        key = mask.tobytes()
        if key not in self._fit:
            costs = self.loss[mask].sum(axis=0)
            pick = min(range(len(GRID)), key=lambda j: (round(float(costs[j]), 10), j))
            self._fit[key] = (pick, costs)
        return self._fit[key]

    def value(self, tree):
        return fsum(self.loss[np.arange(len(BITS)), routing(tree)])


def leaf(index):
    return (0, int(index))


def node(j, left, right):
    return (1, int(j), left, right)


def isleaf(t):
    return t[0] == 0


def leaves(t):
    return 1 if isleaf(t) else leaves(t[2]) + leaves(t[3])


def replace(t, path, value):
    if not path:
        return value
    branch = path[0]
    return node(
        t[1],
        replace(t[2], path[1:], value) if branch == 0 else t[2],
        replace(t[3], path[1:], value) if branch == 1 else t[3],
    )


@lru_cache(None)
def regions(tree):
    out = []

    def walk(t, path, mask, used):
        out.append((t, path, mask, used))
        if not isleaf(t):
            j = t[1]
            walk(t[2], path + (0,), mask & (BITS[:, j] == 0), used + (j,))
            walk(t[3], path + (1,), mask & (BITS[:, j] == 1), used + (j,))

    walk(tree, (), np.ones(len(BITS), bool), ())
    return tuple(out)


@lru_cache(None)
def routing(tree):
    out = np.empty(len(BITS), np.int8)
    for t, _, mask, _ in regions(tree):
        if isleaf(t):
            out[mask] = t[1]
    return out


def history_rank(surf, current, mode):
    # Score each complete neighborhood using independently counted original cell/offset costs.
    current_values = surf.loss[np.arange(len(BITS)), routing(current)]
    original = fsum(current_values)
    losses = {current: original}
    winner = current
    best_key = (round(original, 10), leaves(current), current)
    nref = nmerge = eligible = skips = partitions = scored_parts = support_work = (
        projection
    ) = workspace = 0
    edit = where = parent = pred_id = None

    def consider(tree, val, action, path, cf=None, pred=None):
        nonlocal winner, best_key, edit, where, parent, pred_id
        if tree == current:
            return
        losses[tree] = val
        key = (round(val, 10), leaves(tree), tree)
        if key[0] < round(original, 10) and key < best_key:
            winner = tree
            best_key = key
            edit = action
            where = path
            parent = cf
            pred_id = pred

    for t, path, mask, used in regions(current):
        outside = fsum(current_values[~mask])
        local = surf.best(mask)[1]
        ls = outside + local
        if isleaf(t):
            parent_idx = min(
                range(len(GRID)), key=lambda k: (round(float(ls[k]), 10), k)
            )
            if round(ls[t[1]], 10) == round(ls[parent_idx], 10):
                parent_idx = t[1]
            cf = replace(current, path, leaf(parent_idx))
            if mode != "greedy":
                nref += 1
                for k, loss in enumerate(ls):
                    consider(
                        replace(current, path, leaf(k)), float(loss), "refit", path
                    )
            if mode in ("grow", "greedy") and len(path) < 2:
                seen = set()
                scoreseen = set()
                support = mask & (surf.support > 0)
                ncells = surf.support if surf.criterion == "cond" else surf.allcells
                s_count = int(surf.support[mask].sum())
                e_count = int(ncells[mask].sum())
                n_allowed = len(BITS[0]) - len(used)
                all_n = int(ncells.sum())
                support_work += n_allowed * s_count
                ne = 0
                for pred in range(BITS.shape[1]):
                    if pred in used:
                        continue
                    left = mask & (BITS[:, pred] == 0)
                    right = mask & ~left
                    if not (np.any(left & support) and np.any(right & support)):
                        skips += 1
                        continue
                    eligible += 1
                    ne += 1
                    sc = BITS[mask & (ncells > 0), pred]
                    scoreseen.add(min(sc.tobytes(), (1 - sc).tobytes()))
                    side = BITS[support, pred]
                    seen.add(min(side.tobytes(), (1 - side).tobytes()))
                    lo = surf.best(left)[1]
                    hi = surf.best(right)[1]
                    scores = (outside + lo[:, None]) + hi
                    np.fill_diagonal(scores, ls)
                    # All 121 scores are materialized; the lexically first minimal offset pair represents this edit location.
                    least = np.round(scores, 10).min()
                    choices = np.argwhere(np.round(scores, 10) == least)
                    l, h = map(int, choices[0])
                    tr = replace(current, path, node(pred, leaf(l), leaf(h)))
                    consider(tr, float(scores[l, h]), "split", path, cf, pred)
                partitions += len(seen)
                scored_parts += len(scoreseen)
                projection += 11 * e_count * ne
                if ne:
                    workspace = max(
                        workspace,
                        all_n * (11 * 8 + 26)
                        + (e_count + s_count) * n_allowed
                        + math.ceil(s_count / 8) * ne
                        + e_count * ne * 8
                        + 2 * ne * 11 * 8
                        + ne * 121 * 8,
                    )
        elif mode == "grow" and isleaf(t[2]) and isleaf(t[3]):
            nmerge += 1
            for k, loss in enumerate(ls):
                consider(replace(current, path, leaf(k)), float(loss), "merge", path)
    return dict(
        inc=current,
        winner=winner,
        losses=losses,
        strict=winner != current,
        eligible=eligible,
        blocked=skips,
        partitions=partitions,
        extra_work=dict(
            refit_candidates=10 * nref,
            merge_candidates=11 * nmerge,
            split_candidates=121 * eligible,
            split_support_predicate_rows=support_work,
            split_score_projection_cells=projection,
            workspace=workspace,
        ),
        distinct_score_partitions=scored_parts,
        candidate_count=1 + 10 * nref + 11 * nmerge + 121 * eligible,
        edit=edit,
        path=where,
        parent=parent,
        predicate=pred_id,
        history=[m.t for m in surf.months],
        complete=surf.valid,
        discordant=int(surf.support.sum()),
        parent_loss=surf.value(parent) if parent else None,
    )


def loss_of(m, tree, criterion):
    b = GRID[routing(tree)]
    return fsum(cell_loss(m.q, m.counts, b, criterion))


class Model:
    def __init__(self, arm, start):
        self.arm = arm
        self.current = start
        self.active = None
        self.stages = {}
        self.reviews = []
        self.settled = []
        self.steps = []
        self.installs = []
        self.criterion = "marg" if arm.startswith("marg") else "cond"
        self.mode = "grow" if arm in ("grow", "marg_grow", "immediate") else "refit"

    def issue(self, t, m, surf, cache):
        initial = self.current
        r = None
        test = None
        review = self.active
        if review is None:
            key = self.criterion, self.mode, self.current
            if key not in cache:
                cache[key] = history_rank(surf, self.current, self.mode)
            r = cache[key]
            if r["strict"]:
                if self.arm == "immediate":
                    self.current = r["winner"]
                    self.installs.append((t, t, initial, self.current))
                else:
                    review = dict(
                        origin=t,
                        inc=self.current,
                        challenger=r["winner"],
                        parent=r["parent"],
                        rank=r,
                        used=[],
                        sent=[],
                        gain=0.0,
                        eligible=0,
                        closed=None,
                        effective=None,
                        terminal=False,
                    )
                    self.reviews.append(review)
                    self.active = review
        if review is not None and len(review["sent"]) < H:
            test = review["challenger"]
            review["sent"].append(t)
            self.stages[t] = review
        p = probabilities(m.q, GRID[routing(self.current)])
        self.steps.append(
            dict(
                t=t,
                served=self.current,
                initial=initial,
                rank=r,
                shadow=test,
                active=review["origin"] if review else None,
                index=len(review["sent"]) if test else None,
            )
        )
        return p

    def release(self, m, when, terminal):
        t = m.t
        if t not in self.stages:
            return
        rev = self.stages[t]
        old = loss_of(m, rev["inc"], self.criterion)
        new = loss_of(m, rev["challenger"], self.criterion)
        gain = old - new
        valid = int(m.counts.sum())
        disc = int(m.counts[:, 1:3].sum())
        applied = rev is self.active
        stop = None
        if applied:
            rev["gain"] += gain
            rev["used"].append(t)
            rev["eligible"] += disc if self.criterion == "cond" else valid
            if rev["eligible"] and rev["gain"] >= BOUND:
                stop = "upper"
            elif rev["eligible"] and rev["gain"] <= -BOUND:
                stop = "lower"
            elif len(rev["used"]) == H:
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
                t=t,
                when=when,
                origin=rev["origin"],
                applied=applied,
                stop=stop,
                old=old,
                new=new,
                gain=gain,
                total=rev["gain"],
                valid=valid,
                discordant=disc,
                terminal=terminal,
            )
        )


BANK = (
    leaf(ZERO),
    *[leaf(k) for k in range(11) if k != ZERO],
    *[
        node(j, leaf(l), leaf(h))
        for j in range(26)
        for l in range(11)
        for h in range(11)
        if l != h
    ],
)
assert len(BANK) == 2871


def fixed_bank(m, surf):
    nonbase = [i for i in range(11) if i != ZERO]
    offdiag = ~np.eye(11, dtype=bool)
    totals = surf.loss.sum(axis=0)
    raw = [totals[np.array([ZERO, *nonbase])]]
    for j in range(26):
        left = surf.loss[BITS[:, j] == 0].sum(axis=0)
        right = surf.loss[BITS[:, j] != 0].sum(axis=0)
        raw.append((left[:, None] + right[None, :])[offdiag])
    costs = np.concatenate(raw)
    logits = -costs
    logits[1:] -= math.log(len(costs) - 1)
    post = np.exp(logits - logits.max())
    post /= post.sum()
    pred = np.column_stack([conditional(m.q, b) for b in GRID])
    cond = pred[:, [ZERO, *nonbase]] @ post[:11]
    for j, v in enumerate(post[11:].reshape(26, 110)):
        tab = np.zeros((11, 11))
        tab[offdiag] = v
        cond += np.where(BITS[:, j], pred @ tab.sum(axis=0), pred @ tab.sum(axis=1))
    d = m.q[:, 1] + m.q[:, 2]
    return (
        np.column_stack((m.q[:, 0], d * cond, d * (1 - cond), m.q[:, 3])),
        post,
        costs,
    )


def replay(months, delay, cut=WARM):
    hist = months[: cut - delay + 1]
    obj = Surface(hist, "cond", True)
    root = history_rank(obj, leaf(ZERO), "refit")
    warm = root["winner"]
    tree = warm
    greedy = []
    for _ in range(3):
        r = history_rank(obj, tree, "greedy")
        greedy.append(r)
        if not r["strict"]:
            break
        tree = r["winner"]
    paths = {
        a: Model(a, tree if a == "topology" else warm) for a in (*GATES, "immediate")
    }
    out = []
    bank = {}
    for t, m in enumerate(months):
        if t - delay >= cut:
            for path in paths.values():
                path.release(months[t - delay], t, False)
        values = {
            "base": m.q,
            "month": m.month,
            "pooled": m.pooled,
            "product": m.product,
        }
        if t < cut:
            values.update({a: m.q for a in ARMS if a not in values})
        else:
            hist_ = months[t - delay - 3 : t - delay + 1]
            objs = {k: Surface(hist_, k) for k in ("cond", "marg")}
            cache = {}
            for a, h in paths.items():
                values[a] = h.issue(t, m, objs[h.criterion], cache)
            values["warm_root"] = probabilities(m.q, GRID[routing(warm)])
            values["warm_tree"] = probabilities(m.q, GRID[routing(tree)])
            values["bank"], weights, costs = fixed_bank(m, objs["cond"])
            bank[t] = dict(weights=weights, costs=costs)
        out.append(values)
    for t in range(len(months) - delay, len(months)):
        for path in paths.values():
            path.release(months[t], t + delay, True)
    return SimpleNamespace(
        paths=paths,
        forecasts=out,
        bank=bank,
        warm=warm,
        tree=tree,
        greedy=greedy,
        history=hist,
        months=months,
        warm_surface=obj,
        root_rank=root,
    )


FIELDS = (
    "date",
    "eilliott_bay_trail_in_myrtle_edwards_park_total",
    "pedestrian_northbound",
    "pedestrian_southbound",
    "bicyclist_northbound",
    "bicyclist_southbound",
)
DIRECTIONS = ("northbound", "southbound")


def source():
    folder = HERE / "source"
    info = read(folder / "source_receipt.json")
    cov = read(folder / "coverage.json")
    assert (
        digest(folder / "source_lock.json") == info["source_lock_sha256"]
        and digest(HERE / "protocol_lock.json")
        == info["evaluation_protocol_lock_sha256"]
    )
    groups = defaultdict(set)
    mixed = set()
    repeats = Counter()
    tokens = set()
    total = 0
    available = info["status"] != "unavailable"
    if available:
        archive = folder / info["preserved_file"]
        raw = gzip.decompress(archive.read_bytes())
        assert (
            digest(archive) == info["gzip_sha256"]
            and hashlib.sha256(raw).hexdigest() == info["raw_response_sha256"]
            and len(raw) == info["raw_response_bytes"]
        )
        u = urlparse(info["query_url"])
        assert (
            u.hostname in ("data.seattle.gov", "cos-data.seattle.gov")
            and u.path == "/resource/4qej-qvrz.csv"
        )
        assert parse_qs(u.query) == {
            "$select": [",".join(FIELDS)],
            "$where": [
                "date >= '2018-01-01T00:00:00' AND date < '2026-01-01T00:00:00'"
            ],
            "$order": ["date"],
            "$limit": ["100000"],
        }
        table = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
        assert tuple(next(table)) == FIELDS
        for row in table:
            total += 1
            assert len(row) == 6
            d = datetime.fromisoformat(row[0])
            wall = d.replace(minute=0, second=0, microsecond=0)
            assert not d.tzinfo and datetime(2018, 1, 1) <= d < datetime(2026, 1, 1)
            tokens.add(row[0])
            if d != wall or row[0].partition(".")[2].strip("0"):
                mixed.add(wall)
            else:
                groups[wall].add(tuple(row[1:]))
                repeats[wall] += 1
        assert total == info["source_records"] and total < 100000
    start = datetime(2018, 1, 1, tzinfo=r12.SEATTLE).astimezone(timezone.utc)
    end = datetime(2026, 1, 1, tzinfo=r12.SEATTLE).astimezone(timezone.utc)
    physical = defaultdict(list)
    for i in range((end - start) // r12.HOUR):
        dt = (start + r12.HOUR * i).astimezone(r12.SEATTLE)
        physical[dt.replace(tzinfo=None)].append(dt)
    months = defaultdict(list)
    digests = {
        (ph, k): hashlib.sha256()
        for ph in ("warm", "deployment", "all")
        for k in ("sample", "reasons")
    }
    runs = defaultdict(list)
    census = defaultdict(Counter)
    details = defaultdict(lambda: defaultdict(Counter))
    for wall, choices in sorted(physical.items()):
        if len(choices) != 1:
            continue
        dt = choices[0]
        mid = r12.month_id(dt.year, dt.month)
        phase = "warm" if dt.year < 2023 else "deployment"
        g = groups[wall]
        reason = (
            "source_unavailable"
            if not available
            else "unsupported_resolution"
            if wall in mixed
            else "absent"
            if not g
            else "conflict"
            if len(g) > 1
            else None
        )
        vals = None if reason else tuple(map(r12.integer, next(iter(g))))
        if vals and None not in vals and vals[0] != sum(vals[1:]):
            reason = "combined_mismatch"
        scope = (r12.name(mid), str(dt.year), phase)
        for key in scope:
            hours = details[key]["hours"]
            hours["intended_hours"] += 1
            if vals:
                if None in vals:
                    hours["incomplete_five_numeric"] += 1
                    for fld, v in zip(("combined", *FIELDS[2:]), vals, strict=True):
                        hours["unavailable_" + fld] += int(v is None)
                else:
                    hours["complete_five_numeric"] += 1
                    hours[
                        "complete_five_mismatch" if reason else "complete_five_agree"
                    ] += 1
        ys = []
        why = []
        c = 3 * dt.hour + max(0, dt.weekday() - 4)
        for j, dir_ in enumerate(DIRECTIONS):
            value = vals[1 + j] if not reason else None
            y = None if value is None else int(value >= 25)
            ys.append(y)
            why.append(
                reason or ("invalid_pedestrian_direction" if y is None else "accepted")
            )
            for key in scope:
                stat_ = details[key][dir_]
                stat_["intended"] += 1
                if y is None:
                    stat_["missing"] += 1
                    stat_[why[-1]] += 1
                else:
                    stat_["settled"] += 1
                    stat_["positive"] += y
                    stat_["explicit_zero"] += int(value == 0)
            stat = "missing" if y is None else "observed_zero" if value == 0 else None
            if stat:
                series = runs[phase, dir_, stat]
                if series and dt.timestamp() - series[-1][1].timestamp() == 3600:
                    series[-1][1] = dt
                    series[-1][2] += 1
                else:
                    series.append([dt, dt, 1])
        for k, v in (
            ("sample", [dt.isoformat(), BITS[c].tolist(), *ys]),
            ("reasons", [dt.isoformat(), *ys, *why]),
        ):
            b = (json.dumps(v, separators=(",", ":")) + "\n").encode()
            digests[phase, k].update(b)
            digests["all", k].update(b)
        y = [-1 if u is None else u for u in ys]
        months[mid].append((dt, c, y, why))
        label = "".join("?" if u is None else str(u) for u in ys)
        for key in scope:
            census[key][label] += 1
            details[key]["hours"][
                ("both_missing", "south_only", "north_only", "both_valid")[
                    2 * int(ys[0] is not None) + int(ys[1] is not None)
                ]
            ] += 1
            if "?" not in label:
                details[key]["complete_states"][label] += 1
    civil = datetime(2018, 1, 1)
    while civil < datetime(2026, 1, 1):
        keys = (
            civil.strftime("%Y-%m"),
            str(civil.year),
            "warm" if civil.year < 2023 else "deployment",
        )
        for key in keys:
            hours = details[key]["hours"]
            hours["wall_hours"] += 1
            if len(physical[civil]) != 1:
                hours["nonexistent" if not physical[civil] else "ambiguous"] += 1
        civil += r12.HOUR
    if available:
        exact = {wall for wall, g in groups.items() if g}
        check_values(
            cov["transport"],
            raw_records=total,
            distinct_timestamp_tokens=len(tokens),
            distinct_wall_hours=len(exact | mixed),
            unsupported_wall_hours=len(mixed),
            native_repeated_wall_hours=sum(k > 1 for k in repeats.values()),
            exact_duplicate_native_rows=sum(repeats[g] - len(groups[g]) for g in exact),
            conflicting_native_wall_hours=sum(len(groups[g]) > 1 for g in exact),
        )
    for scope in ("months", "years", "phases"):
        for key, entries in cov[scope].items():
            for name, row in entries.items():
                assert Counter(row) == details[key][name], (key, name)
    blocks = []
    for mid, rows in sorted(months.items()):
        d, c, y, why = zip(*rows, strict=True)
        y = np.asarray(y, np.int8)
        c = np.asarray(c)
        blocks.append(Block(mid, d, c, y, why, complete_counts(c, y)))
    assert (
        len(blocks),
        sum(len(b.dates) for b in blocks[:WARM]),
        sum(len(b.dates) for b in blocks[WARM:]),
    ) == (96, 43814, 26298)
    hashes = {
        ph: {k: digests[ph, k].hexdigest() for k in ("sample", "reasons")}
        for ph in ("warm", "deployment", "all")
    }
    for k in ("sample", "reasons"):
        assert hashes["all"][k] == cov[k + "_sha256"]
        assert all(
            hashes[phase][k] == v for phase, v in cov["phase_" + k + "_sha256"].items()
        )
    runfile = folder / "direction_runs.csv.gz"
    with gzip.open(runfile, "rt", newline="") as f:
        observed = {
            tuple(
                r[x] for x in ("phase", "direction", "status", "start", "end", "hours")
            )
            for r in csv.DictReader(f)
        }
    expected = {
        (*key, d.isoformat(), e.isoformat(), str(h))
        for key, s in runs.items()
        for d, e, h in s
    }
    assert observed == expected
    return blocks, dict(
        original_rows=total,
        raw_sha256=info.get("raw_response_sha256"),
        hashes=hashes,
        physically_continuous_runs=len(expected),
        states={ph: census[ph] for ph in ("warm", "deployment")},
    )


def score_matrix(p, kind):
    if kind == "joint":
        return -np.log(p)
    if kind == "conditional":
        total = p[:, 1] + p[:, 2]
        return np.column_stack(
            (
                np.zeros(len(p)),
                -np.log(p[:, 1] / total),
                -np.log(p[:, 2] / total),
                np.zeros(len(p)),
            )
        )
    n = p[:, 1] + p[:, 3]
    s = p[:, 2] + p[:, 3]
    return np.column_stack(
        [
            -0.5 * (np.log(n) if y0 else np.log1p(-n))
            - 0.5 * (np.log(s) if y1 else np.log1p(-s))
            for y0, y1 in OUTCOMES
        ]
    )


def possible(y):
    return np.all((y[:, None, :] == OUTCOMES[None, :, :]) | (y[:, None, :] < 0), axis=2)


def sharp(values, feasible):
    lo = np.argmin(np.where(feasible, values, np.inf), axis=1)
    hi = np.argmax(np.where(feasible, values, -np.inf), axis=1)
    i = np.arange(len(values))
    return fsum(values[i, lo]), fsum(values[i, hi]), lo, hi


def plan(p, stamps, legacy, kind, base_slots=None):
    scores = p[:, 1:3].copy()
    if kind == "marginal":
        scores += p[:, 3:4]

    def key(i, j):
        return (-scores[i, j], legacy[i][j], stamps[i], DIRECTIONS[j])

    best = np.array([int(key(i, 1) < key(i, 0)) for i in range(len(p))], np.int8)
    order = sorted(
        range(len(p)) if base_slots is None else base_slots,
        key=lambda i: key(i, best[i]),
    )
    chosen = order[: len(p) // 10]
    actions = np.full(len(p), -1, np.int8)
    actions[chosen] = best[chosen]
    return actions, chosen, scores, best


def payoff(choices, busy):
    out = np.zeros((len(choices), 4), np.int8)
    for j in (0, 1):
        idx = choices == j
        if busy:
            out[idx] = OUTCOMES[:, j]
        else:
            out[idx, 1 + j] = 1
    return out


def fixtures():
    # One split, one refit and an interaction invisible when projected on either gate.
    q = np.tile([0.25, 0.25, 0.25, 0.25], (72, 1))
    x = BITS[:, 23] > 0

    def month(t):
        counts = np.zeros((72, 4), int)
        counts[:, 0] = 10
        counts[:, 3] = 12
        counts[:, 1] = np.where(x, 18, 3)
        counts[:, 2] = np.where(x, 4, 19)
        return SimpleNamespace(
            t=t, mid=t, counts=counts, q=q, pooled=q, month=q, product=q
        )

    m = month(0)
    s = Surface([m], "cond")
    a = leaf(ZERO)
    ans = history_rank(s, a, "grow")
    assert ans["strict"] and ans["edit"] == "split"
    assert ans["eligible"] and not ans["blocked"]
    m2 = month(1)
    m2.counts[~x, 1:3] = 0
    resc = history_rank(Surface([m2], "marg"), a, "grow")
    assert resc["blocked"] > 0
    pa = probabilities(q, GRID[routing(a)])
    pb = probabilities(q, GRID[routing(ans["winner"])])
    cond = score_matrix(pa, "conditional") - score_matrix(pb, "conditional")
    joint = score_matrix(pa, "joint") - score_matrix(pb, "joint")
    np.testing.assert_allclose(cond, joint, atol=2e-15)
    # Two opposing assignments on the same partially known hour must use the same state.
    y = np.array([[1, -1], [-1, -1], [0, 1]])
    f = possible(y)
    left = np.array([0, 0, 1])
    right = np.array([1, -1, 0])
    d = payoff(left, False) - payoff(right, False)
    lower, upper, lo, hi = sharp(d, f)
    brute = [
        sum(d[j, z] for j, z in enumerate(row))
        for row in itertools.product(*[np.flatnonzero(mask) for mask in f])
    ]
    assert (lower, upper) == (min(brute), max(brute)) and (lower, upper) == (1, 3)
    return True


DESIGNS = ("exclusive", "fixed_base_hours", "marginal")
LOSSES = ("joint", "marginal", "conditional")


def check_value(receipt, key, num):
    if num is None:
        assert receipt[key] is None, (key, receipt[key])
    elif isinstance(num, (float, np.floating)):
        close(receipt[key], float(num), 2e-8)
    else:
        assert receipt[key] == num, (key, receipt[key], num)


def check_values(receipt, **expected):
    for k, v in expected.items():
        check_value(receipt, k, v)


def scheduling(directory, blocks, paths):
    by_clock = {}
    selected = ties = wit = 0
    with (
        gzip.open(directory / "schedule.csv.gz", "rt", newline="") as f,
        gzip.open(directory / "schedule_ties.csv.gz", "rt", newline="") as g,
        gzip.open(directory / "bounds_witness.csv.gz", "rt", newline="") as h,
    ):
        rr = csv.DictReader(f)
        tt = csv.DictReader(g)
        ww = csv.DictReader(h)
        for c in CLOCKS:
            by_clock[c] = {}
            for t, b in enumerate(blocks[WARM:], WARM):
                y = b.y
                feas = possible(y)
                labels = [
                    "|".join(k for k, m in zip(CODES, mask, strict=True) if m)
                    for mask in feas
                ]
                stamps = [d.isoformat() for d in b.dates]
                mo = r12.name(b.mid)
                q = paths[c][t]
                actions = {}
                common = None
                hashes = [
                    [
                        hashlib.sha256(
                            f"BGT-R15-allocation-v1|{s}|{d}".encode()
                        ).digest()
                        for d in ("north", "south")
                    ]
                    for s in stamps
                ]
                for kind in DESIGNS:
                    for a in ARMS:
                        sel, ix, z, best = plan(
                            q[a],
                            stamps,
                            hashes,
                            kind,
                            common if kind == "fixed_base_hours" else None,
                        )
                        actions[kind, a] = sel
                        if kind == "exclusive" and a == "base":
                            common = ix
                        checked = (
                            common
                            if kind == "fixed_base_hours"
                            else list(range(len(stamps)))
                        )
                        i_all = np.asarray(checked)
                        chosen = z[ix, best[ix]]
                        boundary = chosen[-1]
                        tot = z[i_all, best[i_all]]
                        rec = next(tt)
                        subset(
                            rec,
                            dict(
                                clock=c,
                                month=mo,
                                arm=a,
                                design=kind,
                                intended_hours=str(len(y)),
                                scanned_hours=str(len(checked)),
                                direction_ties=str(
                                    int((z[i_all, 0] == z[i_all, 1]).sum())
                                ),
                                budget=str(len(ix)),
                                score_tie_selected_at_boundary=str(
                                    int((chosen == boundary).sum())
                                ),
                                score_tie_unselected_at_boundary=str(
                                    int(
                                        (tot == boundary).sum()
                                        - (chosen == boundary).sum()
                                    )
                                ),
                            ),
                        )
                        ties += 1
                        payoff_ = payoff(sel, kind == "marginal")
                        for rank, j in enumerate(ix, 1):
                            rec = next(rr)
                            k = best[j]
                            lo, hi = (
                                int(min(payoff_[j, feas[j]])),
                                int(max(payoff_[j, feas[j]])),
                            )
                            both = min(y[j]) >= 0
                            subset(
                                rec,
                                dict(
                                    clock=c,
                                    month=mo,
                                    design=kind,
                                    arm=a,
                                    rank=str(rank),
                                    issue_time=stamps[0],
                                    timestamp=stamps[j],
                                    direction=DIRECTIONS[k],
                                    tie_sha256=hashes[j][k].hex(),
                                    y_north=str(y[j, 0]) if y[j, 0] >= 0 else "",
                                    y_south=str(y[j, 1]) if y[j, 1] >= 0 else "",
                                    feasible_states=labels[j],
                                    complete=str(bool(both)),
                                    hit_if_identified=str(lo) if lo == hi else "",
                                    complete_hit=str(lo) if both else "",
                                    hit_lower=str(lo),
                                    hit_upper=str(hi),
                                ),
                            )
                            assert float(rec["objective_p"]) == z[j, k]
                            selected += 1
                for family, kind in itertools.chain(
                    itertools.product(("schedule",), DESIGNS),
                    itertools.product(("loss",), LOSSES),
                ):
                    if family == "schedule":
                        a, ref = actions[kind, "grow"], actions[kind, "root"]
                        delta = payoff(a, kind == "marginal") - payoff(
                            ref, kind == "marginal"
                        )
                    else:
                        delta = score_matrix(q["grow"], kind) - score_matrix(
                            q["root"], kind
                        )
                    _, _, low, high = sharp(delta, feas)
                    for j in np.flatnonzero((y < 0).any(axis=1)):
                        rec = next(ww)
                        subset(
                            rec,
                            dict(
                                clock=c,
                                month=mo,
                                timestamp=stamps[j],
                                quantity=family + "_" + kind,
                                y_north="" if y[j, 0] < 0 else str(y[j, 0]),
                                y_south="" if y[j, 1] < 0 else str(y[j, 1]),
                                feasible_states=labels[j],
                                min_state=CODES[low[j]],
                                max_state=CODES[high[j]],
                                first_choice=DIRECTIONS[a[j]]
                                if family == "schedule" and a[j] >= 0
                                else "",
                                second_choice=DIRECTIONS[ref[j]]
                                if family == "schedule" and ref[j] >= 0
                                else "",
                            ),
                        )
                        close(float(rec["min_delta"]), delta[j, low[j]], 1e-12)
                        close(float(rec["max_delta"]), delta[j, high[j]], 1e-12)
                        wit += 1
                by_clock[c][t] = actions
        assert next(rr, None) is next(tt, None) is next(ww, None) is None
    costs = read(directory / "schedule_costs.json")
    assert costs["panel_sha256"] == digest(directory / "panels.csv.gz")
    for c in CLOCKS:
        for a, rec in costs["clocks"][c].items():
            assert (
                rec["calls"] == SCORE
                and len(rec["pass_ns"]) == 3
                and min(rec["pass_ns"]) > 0
                and rec["median_ns"] == statistics.median(rec["pass_ns"])
                and 0 <= rec["traced_temporary"] <= rec["traced_peak_above_entry"]
            )
    return by_clock, dict(
        selected_slots=selected, allocation_tie_receipts=ties, sharp_witness_rows=wit
    )


def group(report, y, p, choices, months):
    known = (y >= 0).all(axis=1)
    discord = known & (y[:, 0] != y[:, 1])
    feas = possible(y)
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
    mats = {a: {k: score_matrix(p[a], k) for k in LOSSES} for a in ARMS}
    hits = {k: payoff(v, k[0] == "marginal") for k, v in choices.items()}

    def score(obs, x, k, pair):
        amount = fsum(x[i, s])
        lo, hi, *_ = sharp(x, feas)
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
        for k in LOSSES:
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
        for design in DESIGNS:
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
        for k in LOSSES:
            score(rec["loss"][k], mats[a][k] - mats[b][k], k, True)
        check_values(
            rec,
            joint_forecasts_differ=int((p[a] != p[b]).any(axis=1).sum()),
            joint_material_differences=int(
                (abs(p[a] - p[b]).max(axis=1) > 1e-12).sum()
            ),
        )
        for design in DESIGNS:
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
                delta = payoff(aonly, design == "marginal") - payoff(
                    bonly, design == "marginal"
                )
                lmin, lmax, *_ = sharp(delta, feas)
                check_values(
                    sub["by_direction"][side],
                    complete_hit_difference=int(delta[i, s].sum()),
                    lower=int(lmin),
                    upper=int(lmax),
                    shared_slot=int(((l == j) & (r == j)).sum()),
                    first_only_slot=int(((l == j) & (r != j)).sum()),
                    second_only_slot=int(((r == j) & (l != j)).sum()),
                )
    return report["comparisons"]["grow_minus_root"]


def outcomes(directory, blocks, p, actions):
    doc = read(directory / "results.json")
    assert doc["original_panel_sha256"] == digest(directory / "panels.csv.gz") and doc[
        "protocol_sha256"
    ] == digest(HERE / "OUTCOMES_PROTOCOL.md")
    for key in ("schedule.csv.gz", "bounds_witness.csv.gz", "schedule_ties.csv.gz"):
        assert doc[key]["sha256"] == digest(directory / key)
    scored = blocks[WARM:]
    ys = np.vstack([b.y for b in scored])
    months = np.concatenate([[r12.name(b.mid)] * len(b.dates) for b in scored])
    res = {}
    for c in CLOCKS:
        z = {a: np.vstack([x[a] for x in p[c][WARM:]]) for a in ARMS}
        slot = {
            k: np.concatenate([actions[c][t][k] for t in range(WARM, WARM + SCORE)])
            for k in actions[c][WARM]
        }
        obs = doc["clocks"][c]

        def one(rec, mask):
            return group(
                rec,
                ys[mask],
                {a: v[mask] for a, v in z.items()},
                {k: v[mask] for k, v in slot.items()},
                months[mask],
            )

        all_ = one(obs["all"], np.ones(len(ys), bool))
        for name, rec in obs["months"].items():
            one(rec, months == name)
        for year, rec in obs["years"].items():
            one(rec, np.char.startswith(months, year))
        res[c] = dict(
            complete_pairs=int((ys >= 0).all(axis=1).sum()),
            intended=len(ys),
            groups=1 + len(obs["months"]) + len(obs["years"]),
            pairs=78,
            primary=all_["schedules"]["exclusive"],
            loss=all_["loss"],
        )
    return res


def treeval(raw):
    if raw is None:
        return None
    return (
        leaf(raw[1]) if raw[0] == 0 else node(raw[1], treeval(raw[2]), treeval(raw[3]))
    )


def rank_check(note, r, t):
    if r is None:
        assert note is None
        return
    assert (
        treeval(note["incumbent_tree"]) == r["inc"]
        and treeval(note["winner_tree"]) == r["winner"]
        and treeval(note["parent_tree"]) == r["parent"]
    ), (t, note, r["winner"], r["parent"])
    assert (None if note["path"] is None else tuple(note["path"])) == r["path"]
    check_values(
        note,
        block_id=t,
        history_block_ids=r["history"],
        strict=r["strict"],
        edit=r["edit"],
        predicate=r["predicate"],
        candidate_count=r["candidate_count"],
        eligible_splits=r["eligible"],
        ineligible_splits=r["blocked"],
        distinct_partitions=r["partitions"],
        distinct_score_partitions=r["distinct_score_partitions"],
        complete_rows=r["complete"],
        discordant_rows=r["discordant"],
        incumbent_loss=r["losses"][r["inc"]],
        winner_loss=r["losses"][r["winner"]],
        parent_history_loss=r["parent_loss"],
    )


def services(run, a, t):
    v = []
    if a in ("warm_tree", "topology") and t == WARM:
        for r in run.greedy:
            if r["strict"]:
                v.append((WARM, "warm", r["winner"], r["parent"]))
    if a in run.paths and t >= WARM:
        h = run.paths[a]
        for effect, origin, old, new in h.installs:
            if effect != t:
                continue
            r = h.steps[origin - WARM]["rank"]
            if r["edit"] == "split":
                v.append(
                    (
                        origin,
                        "immediate" if a == "immediate" else "confirmed",
                        new,
                        r["parent"],
                    )
                )
    return v


def read_originals(directory, blocks, runs):
    original = {c: [] for c in CLOCKS}
    receipts = Counter()
    err = Counter()
    hashes = {}
    with gzip.open(directory / "panels.csv.gz", "rt", newline="") as f:
        for (c, t), rows in itertools.groupby(
            csv.DictReader(f), lambda x: (x["clock"], int(x["block"]))
        ):
            b = blocks[t]
            r = runs[c]
            rows = list(rows)
            assert len(b.dates) == len(rows) and len(original[c]) == t
            p = {}
            for i, row in enumerate(rows):
                subset(
                    row,
                    dict(
                        timestamp=b.dates[i].isoformat(),
                        issue_time=b.dates[0].isoformat(),
                        month=r12.name(b.mid),
                        phase="warm" if t < WARM else "scored",
                        cell=str(b.cells[i]),
                        y_north="" if b.y[i, 0] < 0 else str(b.y[i, 0]),
                        y_south="" if b.y[i, 1] < 0 else str(b.y[i, 1]),
                    ),
                )
            for a in ARMS:
                z = np.array(
                    [[float(row[f"p_{a}_{v}"]) for v in CODES] for row in rows]
                )
                assert np.all(z > 0) and np.all(abs(z.sum(axis=1) - 1) < 1e-12)
                d = float(abs(z - r.forecasts[t][a][b.cells]).max())
                assert d < 5e-12, (c, t, a, d)
                err[a] = max(err[a], d)
                p[a] = z
                receipts["served_four_state_vectors"] += len(z)
            original[c].append(p)
            if t >= WARM:
                for a in ARMS[:10]:
                    assert np.array_equal(p[a][:, [0, 3]], p["base"][:, [0, 3]])
                    np.testing.assert_allclose(
                        p[a][:, 1:3].sum(axis=1),
                        p["base"][:, 1:3].sum(axis=1),
                        rtol=0,
                        atol=2e-14,
                    )

    def forecast(run, t, tr, b):
        return probabilities(run.months[t].q, GRID[routing(tr)])[b.cells]

    with (
        gzip.open(directory / "bank_weights.csv.gz", "rt", newline="") as f,
        gzip.open(directory / "shadows.csv.gz", "rt", newline="") as g,
        gzip.open(directory / "split_service.csv.gz", "rt", newline="") as h,
    ):
        bank = csv.DictReader(f)
        shadows = csv.DictReader(g)
        first = csv.DictReader(h)
        for c, run in runs.items():
            for t, (p, b) in enumerate(zip(original[c], blocks, strict=True)):
                panel = hashlib.sha256()

                def add(x):
                    panel.update(np.asarray(x, dtype=">f8").tobytes())

                for a in ARMS:
                    add(p[a])
                if t >= WARM:
                    w = []
                    for j, expected in enumerate(run.bank[t]["weights"]):
                        row = next(bank)
                        subset(
                            row,
                            dict(
                                clock=c,
                                block=str(t),
                                month=r12.name(b.mid),
                                expert_index=str(j),
                            ),
                        )
                        w.append(float(row["weight"]))
                    d = max(abs(np.asarray(w) - run.bank[t]["weights"]))
                    assert d < 3e-10 and abs(fsum(w) - 1) < 5e-14
                    err["bank_weights"] = max(err["bank_weights"], float(d))
                    add(w)
                    receipts["bank_weights"] += len(w)
                for a in ARMS[:10]:
                    path = run.paths.get(a)
                    step = path.steps[t - WARM] if path and t >= WARM else None
                    if step and step["shadow"] is not None:
                        rev = path.stages[t]
                        trees = [rev["inc"], rev["challenger"], rev["parent"]]
                        observed = [[] for _ in trees]
                        for i, stamp in enumerate(b.dates):
                            row = next(shadows)
                            subset(
                                row,
                                dict(
                                    clock=c,
                                    block=str(t),
                                    month=r12.name(b.mid),
                                    arm=a,
                                    origin=str(rev["origin"]),
                                    shadow_index=str(step["index"]),
                                    timestamp=stamp.isoformat(),
                                ),
                            )
                            for j, (prefix, tr) in enumerate(
                                zip(("inc", "nom", "parent"), trees, strict=True)
                            ):
                                vals = [row[prefix + "_" + k] for k in CODES]
                                if tr is None:
                                    assert vals == [""] * 4
                                else:
                                    observed[j].append(list(map(float, vals)))
                        for j, tr in enumerate(trees):
                            if tr is None:
                                continue
                            x = np.asarray(observed[j])
                            d = float(abs(x - forecast(run, t, tr, b)).max())
                            assert d < 1e-11, (c, t, a, tr, d)
                            if j == 0:
                                assert np.array_equal(x, p[a])
                            else:
                                add(x)
                            receipts[
                                [
                                    "incumbent_shadow",
                                    "challenger_shadow",
                                    "parent_shadow",
                                ][j]
                            ] += len(x)
                    for j, (origin, source_, tr, parent) in enumerate(
                        services(run, a, t)
                    ):
                        arrays = [[], []]
                        for stamp in b.dates:
                            row = next(first)
                            subset(
                                row,
                                dict(
                                    clock=c,
                                    block=str(t),
                                    month=r12.name(b.mid),
                                    arm=a,
                                    origin=str(origin),
                                    source=source_,
                                    comparison_index=str(j),
                                    timestamp=stamp.isoformat(),
                                ),
                            )
                            for arr, prefix in zip(
                                arrays, ("tree", "parent"), strict=True
                            ):
                                arr.append(
                                    [float(row[prefix + "_" + k]) for k in CODES]
                                )
                        for arr, tree in zip(arrays, (tr, parent), strict=True):
                            np.testing.assert_allclose(
                                arr, forecast(run, t, tree, b), rtol=0, atol=1e-11
                            )
                            add(arr)
                            receipts["first_service_vectors"] += len(arr)
                hashes[c, t] = panel.hexdigest()
        assert next(bank, None) is next(shadows, None) is next(first, None) is None
    with gzip.open(directory / "bounds_inputs.csv.gz", "rt", newline="") as f:
        rr = csv.DictReader(f)
        for b in blocks[WARM:]:
            for stamp, y, reason in zip(b.dates, b.y, b.reasons, strict=True):
                subset(
                    next(rr),
                    dict(
                        timestamp=stamp.isoformat(),
                        y_north="" if y[0] < 0 else str(y[0]),
                        y_south="" if y[1] < 0 else str(y[1]),
                        north_reason=reason[0],
                        south_reason=reason[1],
                    ),
                )
        assert next(rr, None) is None
    return original, hashes, dict(counts=receipts, max_abs_error=err)


def check_ledger(directory, blocks, runs, hist, hashes):
    cut = read(directory / "commission.json")
    tally = Counter()
    events = Counter()
    by_arm = defaultdict(Counter)
    fps = {c: hashlib.sha256() for c in CLOCKS}

    def encoded(x):
        return json.dumps(
            x, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()

    for c, run in runs.items():
        ids = [x.t for x in run.history]
        pending = range(len(ids), WARM)
        for a, rec in cut[c].items():
            subset(
                rec,
                dict(arrived_warm_block_ids=ids, pending_warm_block_ids=list(pending)),
            )
            if a == "base" or a == "bank":
                assert rec["root_ranking"] is None and not rec["warm_rankings"]
                continue
            rank_check(rec["root_ranking"], run.root_rank, WARM)
            assert treeval(rec["root_tree"]) == run.warm
            assert treeval(rec["tree"]) == (
                run.tree if a in ("topology", "warm_tree") else run.warm
            )
            for got, r in zip(
                rec["warm_rankings"],
                run.greedy if a in ("warm_tree", "topology") else (),
                strict=True,
            ):
                rank_check(got, r, WARM)
    seen = []
    with (
        gzip.open(directory / "calendar_counts.jsonl.gz", "rt") as f,
        gzip.open(directory / "issues.jsonl.gz", "rt") as g,
    ):
        for line in g:
            rec = json.loads(line)
            c = rec["clock"]
            t = rec["block"]
            ordinary = rec["kind"] == "issue"
            r = runs[c]
            gap = CLOCKS[c]
            due = t - gap if ordinary and t >= gap else None if ordinary else t
            seen.append((c, ordinary, t))
            assert rec["due"] == due and rec["month"] == r12.name(blocks[t].mid)
            if ordinary:
                if t == WARM:
                    fps[c].update(encoded(cut[c]))
                assert rec["panel_sha256"] == hashes[c, t] and rec[
                    "pending_origins"
                ] == list(range(max(0, t - gap + 1), t + 1))
                cal = json.loads(next(f))
                subset(cal, dict(clock=c, block=t, month=rec["month"]))
                for k, key in (
                    ("pooled", "overall"),
                    ("quarter", "quarter"),
                    ("month_of_year", "month"),
                ):
                    assert (
                        hashlib.sha256(
                            np.asarray(cal[k], dtype=">i8").tobytes()
                        ).hexdigest()
                        == hist[c][t][key]
                    )
                for a, arm in rec["arms"].items():
                    path = r.paths.get(a)
                    step = path.steps[t - WARM] if path and t >= WARM else None
                    tree = (
                        step["served"]
                        if step
                        else None
                        if a == "bank"
                        else leaf(ZERO)
                        if t < WARM or a == "base"
                        else r.tree
                        if a == "warm_tree"
                        else r.warm
                    )
                    assert treeval(arm["tree"]) == tree
                    rank = step["rank"] if step else None
                    rank_check(arm["ranking"], rank, t)
                    if rank:
                        for k in (
                            "candidate_count",
                            "eligible",
                            "blocked",
                            "partitions",
                            "distinct_score_partitions",
                        ):
                            tally[k] += rank[k]
                        tally["searches"] += 1
                    if step and step["shadow"] is not None:
                        rev = path.stages[t]
                        assert (
                            treeval(arm["shadow_tree"]) == rev["challenger"]
                            and treeval(arm["parent_tree"]) == rev["parent"]
                        )
                        assert treeval(arm["nominee_tree"]) == (
                            rev["challenger"] if rev["origin"] == t else None
                        )
                        subset(
                            arm,
                            dict(
                                review_origin=rev["origin"], shadow_index=step["index"]
                            ),
                        )
                    else:
                        assert all(
                            arm[k] is None
                            for k in (
                                "shadow_tree",
                                "parent_tree",
                                "nominee_tree",
                                "review_origin",
                                "shadow_index",
                            )
                        )
                    assert arm["pending_review_block"] == (
                        step["active"] if step else None
                    )
                    if a == "immediate" and rank and rank["strict"]:
                        note = arm["immediate_edit"]
                        check_values(
                            note,
                            origin=t,
                            block_id=t,
                            effective_issue_id=t,
                            edit=rank["edit"],
                            predicate=rank["predicate"],
                            path=list(rank["path"]),
                        )
                        assert (
                            treeval(note["incumbent_tree"]) == rank["inc"]
                            and treeval(note["nominee_tree"]) == rank["winner"]
                            and treeval(note["parent_tree"]) == rank["parent"]
                        )
                    else:
                        assert arm["immediate_edit"] is None
                    for n, (u, src, actual, parent) in zip(
                        arm["service_comparisons"], services(r, a, t), strict=True
                    ):
                        subset(n, dict(origin=u, source=src, block_id=t))
                        assert (
                            treeval(n["tree"]) == actual
                            and treeval(n["parent_tree"]) == parent
                        )
            fps[c].update(encoded(rec))
            if due is None:
                assert rec["calendar_release"] is None and all(
                    v is None for v in rec["release"].values()
                )
                continue
            b = blocks[due]
            m = r.months[due]
            nc = int(b.counts.sum())
            nd = int(b.counts[:, 1:3].sum())
            n = len(b.dates)
            subset(
                rec["calendar_release"],
                dict(
                    block_id=due,
                    rows=n,
                    complete=nc,
                    states=b.counts.sum(axis=0).tolist(),
                ),
            )
            for a, note in rec["release"].items():
                subset(
                    note,
                    dict(
                        block_id=due,
                        row_count=n,
                        complete_count=nc,
                        discordant_count=nd,
                        terminal=not ordinary,
                    ),
                )
                path = r.paths.get(a)
                criterion = path.criterion if path else "cond"
                stage = (
                    next((s for s in path.settled if s["t"] == due), None)
                    if path
                    else None
                )
                if stage:
                    rev = path.stages[due]
                    st = note["progress"]
                    ap = stage["applied"]
                    count = rev["sent"].index(due) + 1
                    subset(
                        st,
                        dict(
                            block_id=due,
                            origin=rev["origin"],
                            shadow_index=count,
                            used=ap,
                            discarded=not ap,
                            terminal=not ordinary,
                            complete_count=nc,
                            discordant_count=nd,
                        ),
                    )
                    if ap:
                        prev = rev["used"][: rev["used"].index(due) + 1]
                        lp = (
                            loss_of(m, rev["parent"], criterion)
                            if rev["parent"]
                            else None
                        )
                        check_values(
                            st,
                            gain=stage["gain"],
                            incumbent_loss=stage["old"],
                            nominee_loss=stage["new"],
                            parent_loss=lp,
                            cumulative_gain=stage["total"],
                            panels_used=len(prev),
                            cumulative_complete=sum(
                                int(blocks[j].counts.sum()) for j in prev
                            ),
                            cumulative_discordant=sum(
                                int(blocks[j].counts[:, 1:3].sum()) for j in prev
                            ),
                        )
                    else:
                        assert all(
                            st[k] is None
                            for k in (
                                "gain",
                                "incumbent_loss",
                                "nominee_loss",
                                "cumulative_gain",
                                "parent_loss",
                            )
                        )
                    tally["credited" if ap else "discarded"] += 1
                    if stage["stop"]:
                        events[rev["closed"]] += 1
                        by_arm[c, a][rev["closed"]] += 1
                        got = note["review"]
                        check_values(
                            got,
                            reason=rev["closed"],
                            terminal=rev["terminal"],
                            qualified=rev["closed"] == "upper",
                            installed=rev["effective"] is not None,
                            effective_issue_id=rev["effective"],
                            issued_issue_ids=rev["sent"],
                            discarded_issue_ids=[
                                j for j in rev["sent"] if j not in rev["used"]
                            ],
                            cumulative_gain=rev["gain"],
                            edit=rev["rank"]["edit"],
                        )
                        assert (
                            treeval(got["parent_tree"]) == rev["parent"]
                            and treeval(got["incumbent_tree"]) == rev["inc"]
                            and treeval(got["nominee_tree"]) == rev["challenger"]
                        )
                        if rev["parent"]:
                            incr = fsum(
                                loss_of(r.months[u], rev["parent"], criterion)
                                - loss_of(r.months[u], rev["challenger"], criterion)
                                for u in rev["used"]
                            )
                            close(got["split_gain_over_parent"], incr, 2e-8)
                            tally["parent_validation_comparisons"] += 1
                    else:
                        assert note["review"] is None
                else:
                    assert note["progress"] is None and note["review"] is None
                for got, (u, src, tr, cf) in zip(
                    note["split_service"], services(r, a, due), strict=True
                ):
                    subset(
                        got,
                        dict(
                            origin=u,
                            source=src,
                            block_id=due,
                            complete_count=nc,
                            discordant_count=nd,
                            terminal=not ordinary,
                        ),
                    )
                    l = loss_of(m, tr, criterion)
                    p = loss_of(m, cf, criterion)
                    check_values(
                        got, tree_loss=l, parent_loss=p, gain_over_parent=p - l
                    )
                    tally["first_service_comparisons"] += 1
        assert next(f, None) is None
    assert seen == [
        (c, flag, t)
        for c, gap in CLOCKS.items()
        for flag, t in [
            *[(True, t) for t in range(len(blocks))],
            *[(False, t) for t in range(len(blocks) - gap, len(blocks))],
        ]
    ]
    computed = {c: h.hexdigest() for c, h in fps.items()}
    assert (
        computed == read(directory / "execution_receipt.json")["forecast_fingerprints"]
    )
    return dict(
        search_and_confirmation=tally,
        fingerprints=computed,
        decisions=events,
        decisions_by_clock={c: {a: by_arm[c, a] for a in GATES} for c in CLOCKS},
    )


def costs(directory, blocks, runs):
    """Reprice all three work phases including live buffers, score workspace and calendar queues."""
    work = read(directory / "work.json")
    n = [len(b.dates) for b in blocks]
    end = len(n)
    calendar = ("base", "month", "pooled", "product")
    E = len(BANK)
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
        for a in ARMS[:10]:
            model = run.paths.get(a)
            conditional = model is None or model.criterion == "cond"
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
                e = r["discordant"] if discount or conditional else r["complete"]
                if prepare:
                    w["score_offset_rows"] += 11 * e
                    scratch = max(scratch, e * (148 + 8 * discount))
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
                e = di if conditional else co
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
                if bank:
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
                    for leaf_, path, mask, _ in regions(tr)
                    if isleaf(leaf_)
                )
                w.update(routed_forecast_rows=nr, routed_predicate_tests=tests)
                if actual:
                    w.update(
                        served_nonbase_leaf_rows=nr * (tr != leaf(ZERO)),
                        served_nonzero_offset_rows=int(
                            (routing(tr)[cells] != ZERO).sum()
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
                    for _, _, left, right in services(run, a, t):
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
                pending[t] = num * (58 * raw + 32 * (extra + include_served))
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


def prices(directory, blocks):
    data = read(directory / "timing.json")
    cost = read(directory / "standalone_costs.json")
    work = read(directory / "work.json")
    proof = Counter()
    assert (
        cost["panels_sha256"] == digest(directory / "panels.csv.gz")
        and len(data["passes"]) == 3
    )
    n = [len(b.dates) for b in blocks]
    expected_keys = set(ARMS[:10]) | {
        "calendar_" + a for a in ("base", "month", "pooled", "product")
    }
    for t, (b, g) in enumerate(zip(blocks, work["calendar_grids"], strict=True)):
        dt = b.dates[0]
        last = b.dates[-1]
        wall = 24 * last.day
        ambiguous = int(dt.month == 11)
        nonexistent = int(dt.month == 3)
        assert len(b.dates) == wall - ambiguous - nonexistent
        check_values(
            g,
            block=t,
            month=r12.name(b.mid),
            intended_hours=n[t],
            feature_bytes=26 * n[t],
            cell_bytes=n[t],
            ambiguous=ambiguous,
            nonexistent=nonexistent,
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
        all_ns = []
        for i, p in enumerate(data["passes"]):
            assert p["order"] == list(ARMS[3 * i : 10] + ARMS[: 3 * i]) and p[
                "clock_order"
            ] == (list(reversed(CLOCKS)) if i == 1 else list(CLOCKS))
            native = p["clocks"][c]
            assert set(native["elapsed_ns"]) == expected_keys
            for a, record in native["elapsed_ns"].items():
                for op, rows in ops.items():
                    assert (
                        record[op] > 0
                        and native["calls"][a][op]
                        == (1 if op == "construct" else len(rows))
                        and native["cases"][a][op] == sum(rows)
                    )
                    proof["measured_operation_counters"] += 1
                if a in ARMS[:10]:
                    assert (
                        0 < native["cut_commission_subset_ns"][a] <= record["cut_issue"]
                    )
            all_ns.append(native["elapsed_ns"])
        for a, record in data["medians"][c].items():
            for op, value in record.items():
                assert value == statistics.median(t[a][op] for t in all_ns)
        for a, v in cost["clocks"][c].items():
            assert (
                v["calendar_peak_numeric_bytes"]
                == work["clocks"][c]["after_terminal"]["calendars"][
                    a if a in ("month", "pooled", "product") else "base"
                ]["peak_numeric_bytes"]
            )
            assert len(v["passes_ns"]) == 3 and all(
                set(op) == set(ops) and min(op.values()) > 0 for op in v["passes_ns"]
            )
            assert v["median_ns"] == {
                k: statistics.median(p[k] for p in v["passes_ns"]) for k in ops
            }
            tr = v["trace"]
            assert (
                0
                <= tr["temporary_above_endpoints_bytes"]
                <= tr["over_entry_bytes"]
                <= tr["total_traced_bytes"]
            )
            for field, which, denom in [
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
                assert v[field] == statistics.median(
                    sum(p[op] for op in which) for p in v["passes_ns"]
                ) / (1e3 * denom)
            proof["operational_arms_priced"] += 1
    archive = read(directory / "audit_storage.json")["files"]
    for k, v in archive.items():
        assert (directory / k).stat().st_size == v["file_bytes"]
        if k.endswith(".gz"):
            with gzip.open(directory / k, "rb") as f:
                assert (
                    sum(len(b) for b in iter(lambda: f.read(2**20), b""))
                    == v["uncompressed_bytes"]
                )
    proof["archived_file_sizes"] = len(archive)
    return proof


def custody(directory):
    registration = HERE / "protocol_lock.json"
    base = HERE / "source/source_lock.json"
    source_impl = base.parent / "implementation_lock.json"
    proto = ROUND / "prototype/model_lock.json"
    seal = HERE / "implementation_lock.json"
    service = HERE / "service_analysis_lock.json"
    locks = (base, registration, source_impl, proto, seal, service)
    for p in locks:
        for name, value in read(p)["sha256"].items():
            assert digest(ROOT / name) == value, (p, name)
    locked = read(seal)
    assert (
        digest(seal)
        == "5366be99c50b904c9c0042dbb6410ffe74c47f453ff1e804f88347e8450f5bdb"
    )
    check_values(
        locked,
        registration_sha256=digest(registration),
        source_lock_sha256=digest(source_impl),
        model_lock_sha256=digest(proto),
        model_package_sha256=digest(ROUND / "prototype/shared_model.zip"),
        package_sha256=digest(HERE / "execution_files.zip"),
    )
    with ZipFile(HERE / "execution_files.zip") as zip_:
        for name in zip_.namelist():
            assert hashlib.sha256(zip_.read(name)).hexdigest() == locked["sha256"][name]
        assert set(locked["sha256"]) - set(zip_.namelist()) <= {
            name for name in locked["sha256"] if name.endswith(".gz")
        }
    rec = read(directory / "execution_receipt.json")
    check_values(
        rec,
        status="passed",
        identical_passes=3,
        implementation_lock_sha256=digest(seal),
        protocol_lock_sha256=digest(registration),
    )
    for k, v in rec["sha256"].items():
        assert digest(directory / k) == v
    src = read(base.parent / "source_receipt.json")
    dates = [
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
    stamps = list(map(datetime.fromisoformat, dates))
    assert (
        stamps == sorted(stamps)
        and datetime.fromisoformat(read(proto)["locked_utc"]) <= stamps[-3]
    )
    assert datetime.fromisoformat(read(service)["sealed_utc"]) >= stamps[-2]
    repeat = read(directory / "reproduction.json")
    assert repeat["verified"] and repeat["original_execution_receipt_sha256"] == digest(
        directory / "execution_receipt.json"
    )
    other = repeat["second_execution_receipt"]
    same = repeat["byte_identical_sha256"]
    assert (
        other["identical_passes"] == 3
        and other["forecast_fingerprints"] == rec["forecast_fingerprints"]
        and set(rec["deterministic"]) <= set(same)
    )
    for k, v in same.items():
        assert digest(directory / k) == v and (
            k not in rec["deterministic"] or other["sha256"][k] == rec["sha256"][k] == v
        )
    dom = read(directory / "domain.json")
    assert [treeval(x) for x in dom["bank_entries"]] == list(BANK)
    check_values(
        dom,
        arms=list(ARMS),
        state_order=list(CODES),
        predicates=[f"hour>={j}" for j in range(1, 24)]
        + ["weekday", "Saturday", "Sunday"],
        offsets=GRID.tolist(),
        raw_stumps=3146,
        raw_plus_base=3147,
        distinct_stump_functions=len(BANK),
    )
    mech = read(directory / "mechanism.json")
    for k, value in (mech["output_sha256"] | mech["input_sha256"]).items():
        assert digest(directory / k) == value
    return dict(
        locks={str(p.relative_to(ROUND)): digest(p) for p in locks},
        raw_source_sha256=src["raw_response_sha256"],
        verified_registered_file_digests=sum(len(read(p)["sha256"]) for p in locks),
        sealed_input_count=len(locked["sha256"]),
        identical_second_execution_artifacts=len(same),
        original_execution_receipt_sha256=digest(directory / "execution_receipt.json"),
        reproduction_sha256=digest(directory / "reproduction.json"),
        results_sha256=digest(directory / "results.json"),
        mechanism_sha256=digest(directory / "mechanism.json"),
    )


def mechanisms(directory, blocks, runs):
    """Independently price each observed tree against the previous tree across service and suffix spans."""
    data = read(directory / "mechanism.json")
    end = len(blocks)
    tables = {}
    seen = Counter()
    for file in data["output_counts"]:
        with (directory / file).open(newline="") as f:
            tables[file] = list(csv.DictReader(f))
        assert len(tables[file]) == data["output_counts"][file]

    def compare(row, **fields):
        for k, v in fields.items():
            if isinstance(v, (float, np.floating)):
                close(float(row[k]), v, 2e-8)
            else:
                assert row[k] == ("" if v is None else str(v)), (k, row[k], v)

    for c, run in runs.items():
        stats = data["clocks"][c]["arms"]
        month = lambda t: r12.name(blocks[t].mid)

        @lru_cache(None)
        def score(t, tr):
            m = run.months[t]
            pr = probabilities(m.q, GRID[routing(tr)])
            return dict(
                joint=fsum(-np.log(pr).ravel() * m.counts.ravel()),
                marginal=loss_of(m, tr, "marg"),
                conditional=loss_of(m, tr, "cond"),
            )

        def span(row, label, rg, old, tr):
            d = dict(
                months=len(rg),
                intended=sum(len(blocks[t].y) for t in rg),
                complete=sum(int(blocks[t].counts.sum()) for t in rg),
                discordant=sum(int(blocks[t].counts[:, 1:3].sum()) for t in rg),
            )
            for k in LOSSES:
                d[k + "_gain"] = fsum(score(t, old)[k] - score(t, tr)[k] for t in rg)
            compare(row, **{label + "_" + k: v for k, v in d.items()})

        for a in ARMS[:10]:
            if a == "bank":
                continue
            h = run.paths.get(a)
            criterion = h.criterion if h else "cond"
            objective = "conditional" if criterion == "cond" else "marginal"
            init = (
                run.tree
                if a in ("warm_tree", "topology")
                else leaf(ZERO)
                if a == "base"
                else run.warm
            )
            actual = [step["served"] for step in h.steps] if h else [init] * SCORE
            inserts = {i: (org, o, tr) for i, org, o, tr in h.installs} if h else {}
            changes = sorted({WARM, *inserts})
            info = stats[a]
            check_values(
                info,
                initial_leaves=leaves(init),
                changes=len(inserts),
                multi_leaf_months=sum(leaves(tr) > 1 for tr in actual),
                first_multileaf_month=next(
                    (month(t) for t, tr in enumerate(actual, WARM) if leaves(tr) > 1),
                    None,
                ),
                max_leaves=max(map(leaves, actual)),
            )
            for k in LOSSES:
                obs = fsum(score(t, tr)[k] for t, tr in enumerate(actual, WARM))
                init_loss = fsum(score(t, init)[k] for t in range(WARM, end))
                close(obs, info["observed"][k], 2e-8)
                close(init_loss, info["initial_tree_loss"][k], 2e-8)
                close(init_loss - obs, info["telescoped_gain_vs_initial"][k], 2e-8)
            relevant = lambda name: [
                x for x in tables[name] if x["clock"] == c and x["arm"] == a
            ]
            for row, i, u in zip(
                relevant("state_runs.csv"), changes, (*changes[1:], end), strict=True
            ):
                org, old, tr = inserts.get(i, (None, init, init))
                assert (
                    treeval(json.loads(row["tree"])) == tr
                    and treeval(json.loads(row["previous_tree"])) == old
                )
                compare(
                    row,
                    start_block=i,
                    end_block=u - 1,
                    start_month=month(i),
                    end_month=month(u - 1),
                    origin=org,
                    objective=objective,
                    leaves=leaves(tr),
                )
                span(row, "service", range(i, u), old, tr)
                span(row, "suffix", range(i, end), old, tr)
                seen["state_runs.csv"] += 1
            revs = {rev["origin"]: rev for rev in h.reviews} if h else {}
            stages = relevant("stage_service.csv")
            assert len(stages) == len(h.settled if h else ())
            seen_ids = set()
            for row in stages:
                i = int(row["issue"])
                rv = h.stages[i]
                s = next(x for x in h.settled if x["t"] == i)
                assert i not in seen_ids
                seen_ids.add(i)
                par = score(i, rv["parent"])[objective] if rv["parent"] else None
                compare(
                    row,
                    origin=rv["origin"],
                    shadow_index=rv["sent"].index(i) + 1,
                    release_month=None if s["terminal"] else month(s["when"]),
                    used=s["applied"],
                    terminal=s["terminal"],
                    intended=len(blocks[i].y),
                    complete=s["valid"],
                    discordant=s["discordant"],
                    incumbent_loss=s["old"],
                    nominee_loss=s["new"],
                    parent_loss=par,
                    gain=s["gain"],
                    split_gain_vs_parent=par - s["new"] if par is not None else None,
                    cumulative_used_gain=s["total"] if s["applied"] else None,
                    status=s["stop"]
                    or (
                        "continue"
                        if s["applied"]
                        else "discarded_after_" + rv["closed"]
                    ),
                )
                seen["stage_service.csv"] += 1
            rows = relevant("review_service.csv")
            assert len(rows) == (len(h.installs) if a == "immediate" else len(revs))
            assert len({x["origin"] for x in rows}) == len(rows)
            for row in rows:
                org = int(row["origin"])
                r = h.steps[org - WARM]["rank"]
                rv = revs.get(org)
                i = rv["effective"] if rv else org
                old = r["inc"]
                tr = r["winner"]
                par = r["parent"]
                assert (
                    treeval(json.loads(row["old_tree"])) == old
                    and treeval(json.loads(row["new_tree"])) == tr
                )
                conf = (
                    fsum(
                        score(t, par)[objective] - score(t, tr)[objective]
                        for t in rv["used"]
                    )
                    if rv and par
                    else None
                )
                compare(
                    row,
                    installed=i is not None,
                    terminal=rv["terminal"] if rv else False,
                    qualified=rv["closed"] == "upper" if rv else None,
                    reason=rv["closed"] if rv else "immediate",
                    effective_issue=i,
                    stages_used=len(rv["used"]) if rv else 0,
                    stages_issued=len(rv["sent"]) if rv else 0,
                    stages_discarded=len(rv["sent"]) - len(rv["used"]) if rv else 0,
                    history_gain=r["losses"][old] - r["losses"][tr],
                    confirmation_gain=rv["gain"] if rv else None,
                    confirmation_gain_vs_parent=conf,
                )
                u = next((x for x in changes if x > i), end) if i is not None else end
                span(row, "service", range(i, u) if i is not None else (), old, tr)
                span(row, "suffix", range(i, end) if i is not None else (), old, tr)
                seen["review_service.csv"] += 1
            splits = (
                {("warm", WARM, r["winner"]): r for r in run.greedy if r["strict"]}
                if a in ("warm_tree", "topology")
                else {}
            )
            if h:
                for step in h.steps:
                    rank = step["rank"]
                    if rank and rank["edit"] == "split":
                        i = step["t"]
                        rv = revs.get(i)
                        src = (
                            "immediate"
                            if a == "immediate"
                            else "confirmed"
                            if rv["effective"] is not None
                            else "uninstalled"
                        )
                        splits[src, i, rank["winner"]] = rank
            for row in relevant("split_parent.csv"):
                src = row["source"]
                org = int(row["origin"])
                tr = treeval(json.loads(row["split_tree"]))
                r = splits.pop((src, org, tr))
                par = r["parent"]
                assert treeval(json.loads(row["parent_tree"])) == par
                mask = next(z[2] for z in regions(r["inc"]) if z[1] == r["path"])
                low = mask & (BITS[:, r["predicate"]] == 0)
                high = mask & ~low
                disc = sum(
                    (
                        blocks[u].counts[:, 1] + blocks[u].counts[:, 2]
                        for u in r["history"]
                    ),
                    np.zeros(72, int),
                )
                i = org if src in ("warm", "immediate") else revs[org]["effective"]
                compare(
                    row,
                    history_discordant_low=int(disc[low].sum()),
                    history_discordant_high=int(disc[high].sum()),
                    parent_history_loss=r["parent_loss"],
                    split_history_loss=r["losses"][tr],
                    history_gain_vs_parent=r["parent_loss"] - r["losses"][tr],
                    first_service_block=i,
                    first_service_comparison=i is not None,
                    first_service_gain_vs_parent=score(i, par)[objective]
                    - score(i, tr)[objective]
                    if i is not None
                    else None,
                    first_service_tree_equals_served=tr == actual[i - WARM]
                    if i is not None
                    else None,
                )
                seen["split_parent.csv"] += 1
            assert not splits
    assert seen == Counter(data["output_counts"])
    return seen


def main():
    cli = argparse.ArgumentParser(
        description=__doc__,
        epilog="Use --output verification.json to retain the deterministic receipt.",
    )
    cli.add_argument(
        "--directory",
        type=Path,
        default=HERE,
        help="directory containing the original execution and outcome ledgers",
    )
    cli.add_argument(
        "--output", type=Path, help="receipt output path (default: stdout)"
    )
    cli.add_argument(
        "--fixtures-only",
        action="store_true",
        help="only run artificial split, joint odds and sharp shared-state tests",
    )
    args = cli.parse_args()
    directory = args.directory
    if not __debug__:
        raise RuntimeError("Verification requires enabled assertions")
    assert fixtures()
    if args.fixtures_only:
        print("Independent fixture checks passed.")
        return
    document = dict(
        verified=True,
        verifier_sha256=digest(Path(__file__)),
        prior_independent_verifier_sha256=digest(PRIOR),
        custody=custody(directory),
    )
    blocks, document["source"] = source()
    runs = {}
    history = {}
    for c, delay in CLOCKS.items():
        m, history[c] = calendars(blocks, delay)
        runs[c] = replay(m, delay)
    p, hashes, document["original_forecasts"] = read_originals(directory, blocks, runs)
    document["model_events"] = check_ledger(directory, blocks, runs, history, hashes)
    document["work"] = costs(directory, blocks, runs)
    document["resources"] = prices(directory, blocks)
    document["mechanism_rows"] = mechanisms(directory, blocks, runs)
    choices, document["allocation"] = scheduling(directory, blocks, p)
    document["outcomes"] = outcomes(directory, blocks, p, choices)
    document["scope"] = (
        "All original two-clock, four-state forecasts, all sharp feasible completions and costs checked. Recorded elapsed time and traced Python allocations are measurements; their arithmetic, call counts and receipt hashes are verified."
    )
    content = json.dumps(document, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(content)
    else:
        sys.stdout.write(content)


if __name__ == "__main__":
    main()
