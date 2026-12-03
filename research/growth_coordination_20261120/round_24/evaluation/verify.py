"""Verify the Round 24 historical bank and residual search on original first-due observations."""

import argparse
import csv
import statistics
import itertools
from contextlib import ExitStack
from collections import defaultdict
from collections import Counter
from dataclasses import dataclass
import gzip
import hashlib
import importlib.util
from itertools import combinations
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
PREV = HERE.parents[1] / "round_23/evaluation/verify.py"


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


assert (
    digest(PREV) == "44bb6b422a85ccad1b181b5c5a83ffb117de8b5acd4a3a6fc8d7f53726ecd8d6"
)
spec = importlib.util.spec_from_file_location("r24_independent23", PREV)
v = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = v
spec.loader.exec_module(v)
PARENT = v.HERE
ROOT = v.ROOT
OFFSETS = np.array([0, -0.125, 0.125, -0.25, 0.25, -0.5, 0.5, -1.0, 1.0, -1.5, 1.5])
FULL_GRID = np.sort(OFFSETS)
WARM = 24
ARMS = ("direct", "global", "staged", "fixed_stump", "fixed_pair", "bank")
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
GATED = ARMS[:3]
U20, U10 = math.log(20), math.log(10)
ZERO = ((), (0.0,))
read = v.read
check_values = v.check_values
close = v.close


@dataclass
class Block:
    index: int
    x: np.ndarray
    b: np.ndarray
    joint: np.ndarray
    y: np.ndarray


@dataclass(frozen=True)
class Fit:
    state: tuple
    count: tuple
    leaf_nats: tuple
    nats: float
    exact_rows: int

    @property
    def eligible(self):
        return min(self.count) >= 8


def assignments(x, axis):
    if not axis:
        return np.zeros(len(x), np.int32)
    if len(axis) == 1:
        return x[:, axis[0]].astype(np.int32)
    return 2 * x[:, axis[0]].astype(np.int32) + x[:, axis[1]]


def correct(b, d):
    # Use an independent log-odds implementation and return the preserved value at zero.
    eta = np.log(b) - np.log1p(-b) + d
    return np.where(np.asarray(d) == 0, b, np.exp(-np.logaddexp(0.0, -eta)))


def forecast(block, state):
    axis, values = state
    d = np.asarray(values)[assignments(block.x, axis)]
    p = correct(block.b, d)
    q = block.joint.copy()
    changed = p != block.b
    for left, right, m in ((0, 2, 1 - p), (1, 3, p)):
        total = q[changed, left] + q[changed, right]
        for col in (left, right):
            q[changed, col] = block.joint[changed, col] / total * m[changed]
    return p, q


def binloss(p, y):
    z = y == 0
    o = y == 1
    return math.fsum(-np.log1p(-p[z])), math.fsum(-np.log(p[o]))


def fit(history):
    """Aggregate per-(bank probability, calendar signature, outcome) multiplicities."""
    x = np.concatenate([b.x for b in history])
    b = np.concatenate([row.b for row in history])
    y = np.concatenate([row.y for row in history])
    width = x.shape[1]
    ok = y >= 0
    bitvals = np.left_shift(np.uint32(1), np.arange(width, dtype=np.uint32))
    packed = x[ok].astype(np.uint32) @ bitvals
    values = np.rec.fromarrays([packed, b[ok]], names=("bits", "b"))
    uniq, ix = np.unique(values, return_inverse=True)
    feats = (uniq.bits[:, None] & bitvals) != 0
    zero = np.bincount(ix[y[ok] == 0], minlength=len(uniq))
    one = np.bincount(ix[y[ok] == 1], minlength=len(uniq))
    grid = OFFSETS
    eta = np.log(uniq.b) - np.log1p(-uniq.b)
    # Preserve exact ordering of equivalent predictors on the originally rounded rate grid.
    raw = b[ok]
    scale = raw[:, None] * np.exp(grid)
    rounded = np.where(grid == 0, raw[:, None], scale / ((1 - raw[:, None]) + scale))
    raw_losses = np.where(y[ok, None] == 1, -np.log(rounded), -np.log1p(-rounded))
    row_ids = np.arange(len(raw))
    nll = (
        np.logaddexp(0.0, eta[:, None] + grid) * zero[:, None]
        + np.logaddexp(0.0, -eta[:, None] - grid) * one[:, None]
    )
    axes = [(), *((j,) for j in range(width)), *combinations(range(width), 2)]
    fits = {}
    for axis in axes:
        route = assignments(feats, axis)
        counts = []
        index = []
        losses = []
        exact_rows = 0
        for i in range(2 ** len(axis)):
            m = route == i
            counts.append(int(np.sum((zero + one)[m])))
            # math.fsum gives aliased candidate features exactly the same sum.
            totals = tuple(
                math.fsum(nll[m, j]) + 0.5 * d * d for j, d in enumerate(grid)
            )
            margin = (8 * counts[-1] + 16) * np.finfo(float).eps * max(1, max(totals))
            exact_rows += counts[-1] * sum(z <= min(totals) + margin for z in totals)
            near = [j for j, g in enumerate(totals) if g <= min(totals) + margin]
            if len(near) > 1 and counts[-1]:
                chosen_mask = m[ix]
                choice = min(
                    near,
                    key=lambda k: math.fsum(raw_losses[chosen_mask, k])
                    + grid[k] ** 2 / 2,
                )
            else:
                choice = int(np.argmin(totals))
            index.append(float(grid[choice]))
            losses.append(totals[choice])
        offset_ids = [np.flatnonzero(grid == value)[0] for value in index]
        objective = math.fsum(
            raw_losses[row_ids, np.asarray(offset_ids)[route[ix]]]
        ) + math.fsum(d * d / 2 for d in index)
        fits[axis] = Fit(
            (axis, tuple(index)), tuple(counts), tuple(losses), objective, exact_rows
        )
    return fits


def nominate(fits, state, arm):
    axis = state[0]
    refit = fits[axis]
    width = sum(len(k) == 1 for k in fits)
    if arm in ("fixed_pair", "fixed_stump"):
        need = 2 if arm == "fixed_pair" else 1
        options = [a for a in fits if len(a) == need]
    elif arm == "global" or len(axis) == 2:
        options = []
    else:
        options = [
            a
            for a in fits
            if set(axis) < set(a)
            and (len(a) == len(axis) + 1 or (arm == "direct" and len(axis) == 0))
        ]
    valid = [fits[k] for k in options if fits[k].eligible]
    best = min(valid, key=lambda z: (z.nats, len(z.state[0]), z.state[0]), default=None)
    result = dict(I=state, R=refit.state)
    if best:
        result["T"] = best.state
        if arm == "direct" and not axis and len(best.state[0]) == 2:
            for j, k in enumerate(best.state[0]):
                result["S" + str(j)] = fits[(k,)].state
    return result, dict(
        scanned=len(options),
        eligible=len(valid),
        invalid=len(options) - len(valid),
        width=width,
    )


def decide(loss):
    inc = loss["I"]
    ref = loss["R"]
    exp = loss.get("T")
    refs = ["R", *[k for k in ("S0", "S1") if k in loss]]
    if exp is not None and inc - exp >= U20 and all(loss[k] - exp >= U10 for k in refs):
        return "T"
    return "R" if inc - ref >= U20 else "I"


def replay(blocks, gap, cut=WARM):
    """Reconstruct the first-due release queue, fixed openings and before-issue service."""
    heads = {a: ZERO for a in ARMS[:-1]}
    records = []
    opportunities = []
    closures = []
    active = None
    for t in range(len(blocks) + gap):
        due = t - gap
        terminal = t >= len(blocks)
        if active is not None and due in active["sent"]:
            stage = active["sent"][due]
            label = blocks[due].y
            for arm in GATED:
                totals = active["losses"][arm]
                for role, p in stage[arm].items():
                    totals[role].append(math.fsum(binloss(p, label)))
            active["used"].append(due)
            if len(active["used"]) == 4 or (terminal and due == len(blocks) - 1):
                for arm in GATED:
                    score = {
                        r: math.fsum(vals) for r, vals in active["losses"][arm].items()
                    }
                    complete = len(active["used"]) == 4
                    choice = decide(score) if complete else None
                    candidate = active["roles"][arm][choice] if choice else heads[arm]
                    closures.append(
                        dict(
                            arm=arm,
                            origin=active["origin"],
                            last=due,
                            terminal=terminal,
                            choice=choice,
                            effective=t if complete and not terminal else None,
                            n=sum(
                                int(np.sum(blocks[j].y >= 0)) for j in active["used"]
                            ),
                            used=tuple(active["used"]),
                            scores=score,
                            previous=heads[arm],
                            result=candidate,
                        )
                    )
                    if not terminal:
                        heads[arm] = candidate
                active = None
        if terminal:
            continue
        opening = t >= cut and active is None
        if opening:
            history = blocks[due - 3 : due + 1]
            assert len(history) == 4
            fits = fit(history)
            roles = {}
            selection = {}
            for arm in ARMS[:-1]:
                z, stats = nominate(fits, heads[arm], arm)
                selection[arm] = stats
                roles[arm] = z
                if arm in ("fixed_stump", "fixed_pair"):
                    heads[arm] = z.get("T", fits[()].state)
            active = dict(
                origin=t,
                sent={},
                used=[],
                roles={a: roles[a] for a in GATED},
                losses={a: {r: [] for r in roles[a]} for a in GATED},
            )
            opportunities.append(
                dict(
                    t=t,
                    history=[h.index for h in history],
                    fits=fits,
                    roles=roles,
                    selection=selection,
                )
            )
        b = blocks[t]
        s = {**heads, "bank": ZERO}
        issued = {a: forecast(b, x) for a, x in s.items()}
        stages = {}
        if active is not None and t < active["origin"] + 4:
            for a, role in active["roles"].items():
                stages[a] = {k: forecast(b, z) for k, z in role.items()}
            active["sent"][t] = {
                a: {k: p for k, (p, _) in group.items()} for a, group in stages.items()
            }
        records.append(
            dict(
                t=t,
                due=due,
                states=s,
                issued=issued,
                stage=stages,
                origin=active["origin"] if active else None,
            )
        )
    assert active is None
    return records, opportunities, closures


def fixtures():
    width = 3
    n = 32
    x = np.repeat(
        np.array([[0, 0, 0], [0, 1, 0], [1, 0, 1], [1, 1, 1]], np.int8), n, axis=0
    )
    rows = []
    for t in range(19):
        rate = np.full(len(x), (0.4, 0.45, 0.55, 0.6)[t % 4])
        q = np.c_[0.65 * (1 - rate), 0.7 * rate, 0.35 * (1 - rate), 0.3 * rate]
        y = np.logical_not(np.logical_xor(x[:, 0], x[:, 1])).astype(np.int8)
        rows.append(Block(t, x, rate, q, y))
    rs, ops, closures = replay(rows, 2, cut=6)
    assert [o["t"] for o in ops] == [6, 11, 16] and all(
        r["stage"] == {} for r in (rs[10], rs[15])
    )
    assert all(o["fits"][(0,)].state[1] == o["fits"][(2,)].state[1] for o in ops)
    assert all(
        not o["fits"][(0, 2)].eligible and o["fits"][(0, 1)].eligible for o in ops
    )
    assert (
        ops[0]["roles"]["direct"]["T"][0] == (0, 1)
        and not rs[6]["states"]["direct"][0]
        and rs[11]["states"]["direct"][0] == (0, 1)
    )
    assert all(r["effective"] is None for r in closures if r["terminal"])
    for rec in rs:
        b = rows[rec["t"]]
        for a, (p, q) in rec["issued"].items():
            keep = p == b.b
            assert np.array_equal(q[keep], b.joint[keep])
            np.testing.assert_allclose(q[:, 1] + q[:, 3], p, rtol=0, atol=3e-16)
    empty = [
        Block(h.index, h.x, h.b, h.joint, np.full(len(h.y), -1, np.int8))
        for h in rows[:4]
    ]
    f = fit(empty)
    assert all(
        z.state[1] == (0.0,) * len(z.count) and not z.eligible and z.nats == 0
        for z in f.values()
    )
    assert decide(dict(I=U20, R=U10, T=0.0, S0=U10, S1=U10)) == "T"
    assert all(
        decide(
            dict(I=U20 + 1, R=U10, T=0.0, S0=U10, S1=U10)
            | {r: np.nextafter(U10, -math.inf)}
        )
        != "T"
        for r in ("R", "S0", "S1")
    )
    assert (
        decide(dict(I=U20, R=0.0)) == "R"
        and decide(dict(I=np.nextafter(U20, -math.inf), R=0.0)) == "I"
    )
    baseline = np.full(2, 0.4)
    joint = np.array([[0.3, 0.20000000000000004, 0.3, 0.20000000000000004]] * 2)
    assert np.all(joint[:, 1] + joint[:, 3] != baseline)
    z = Block(0, np.zeros((2, 3), int), baseline, joint, np.zeros(2, int))
    assert np.array_equal(forecast(z, ZERO)[1], joint)
    return dict(
        zero_offset_copies_nonidentical_rounded_joint_marginal=True,
        forward_origins=[o["t"] for o in ops],
        first_direct_service=11,
        terminal_comparisons=len([r for r in closures if r["terminal"]]),
        synthetic_feature_width=width,
        empty_fit_functions=len(f),
        strict_and_inclusive_gate_endpoints_verified=True,
    )


SCENARIOS = v.SCENARIOS
CLOCKS = v.CLOCKS
SCORE = 24
DESIGNS = v.DESIGNS
CODES = v.CODES
r12, r19, r20 = v.r12, v.r19, v.r20
plan, payoff, loss_a, datekeys, score_check, calibration = (
    v.plan,
    v.payoff,
    v.loss_a,
    v.datekeys,
    v.score_check,
    v.calibration,
)
subset = v.subset
day = v.day
fsum = math.fsum


def outcomes(site, directory, assessment, original):
    ARMS = COMPETITORS
    SIDE = site.peers
    R = read(directory / "results.json")
    check_values(
        R,
        site=site.name,
        resource_id=site.resource,
        field_ids=list(site.peers),
        census_sha256=digest(PARENT / "source/census.json"),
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
                loss = (loss_a(m["global"]) - loss_a(m["direct"]))[:, [0, 1, 0, 1]]
                joint = np.log(q["direct"]) - np.log(q["global"])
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
                            payoff(ac[k, "direct"], k) - payoff(ac[k, "global"], k),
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
                        report["all"]["comparisons"]["direct_vs_" + k]["a"]["withheld"]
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


def harray(array, kind=">f8"):
    return hashlib.sha256(np.ascontiguousarray(array, dtype=kind).tobytes()).hexdigest()


def stream_hash(q, p):
    return hashlib.sha256(v.encoded(q) + v.encoded(p)).hexdigest()


def make_state(values):
    if values is None:
        return None
    axis, ids = values
    return tuple(axis), tuple(float(FULL_GRID[j]) for j in ids)


def echo_rows(site, blocks, ledger):
    all_ = {}
    items = csv.DictReader(ledger)
    for c in CLOCKS:
        all_[c] = {}
        for t, b in enumerate(blocks):
            raw = list(itertools.islice(items, len(b.y)))
            assert len(raw) == len(b.y)
            for row, stamp, cell in zip(raw, b.dates, b.cells, strict=True):
                assert [
                    row[k]
                    for k in (
                        "clock",
                        "scenario",
                        "phase",
                        "block",
                        "month",
                        "issue_time",
                        "timestamp",
                        "cell",
                    )
                ] == [
                    c,
                    "permanent",
                    "warm" if t < WARM else "scored",
                    str(t),
                    v.r12.name(b.mid),
                    b.dates[0].isoformat(),
                    stamp.isoformat(),
                    str(cell),
                ]
            arms = [k[2:] for k in raw[0] if k.startswith("m_")]
            left = {
                a: np.asarray(
                    [[float(z["p_" + a + "_" + k]) for k in CODES] for z in raw]
                )
                for a in arms
            }
            right = {a: np.asarray([float(z["m_" + a]) for z in raw]) for a in arms}
            all_[c][t] = (left, right)
    assert next(items, None) is None
    return all_


def originals(site, feedback):
    directory = HERE / site.name
    source = HERE / "source" / site.name
    assert digest(source / "feedback.csv.gz") == digest(
        PARENT / "source" / site.name / "feedback.csv.gz"
    )
    with gzip.open(PARENT / site.name / "panels.csv.gz", "rt") as f:
        prior = echo_rows(site, feedback, f)
    with gzip.open(directory / "panels.csv.gz", "rt") as f:
        panel = echo_rows(site, feedback, f)
    commits = read(source / "issue_commitments.json")
    blocks = {}
    combined = {}
    stats = Counter()
    err = 0.0
    for c, gap in CLOCKS.items():
        months, _ = v.r21.calendars(feedback, gap)
        current = []
        joined = {}
        rows = commits["clocks"][c]
        with np.load(source / (c + ".npz"), allow_pickle=False) as archive:
            assert tuple(archive.files) == (
                "start",
                "timestamp",
                "x",
                "q",
                "m",
                "b",
                "bank_joint",
            )
            start = archive["start"]
            assert np.array_equal(start, np.cumsum([0, *[len(b.y) for b in feedback]]))
            data = {k: archive[k] for k in archive.files}
        for t, (b, m) in enumerate(zip(feedback, months, strict=True)):
            q23, p23 = prior[c][t]
            q, p = panel[c][t]
            sl = slice(start[t], start[t + 1])
            copies = rows[t]
            np.testing.assert_array_equal(
                data["timestamp"][sl], [d.isoformat().encode() for d in b.dates]
            )
            assert (
                np.array_equal(data["x"][sl], v.BITS[b.cells])
                and harray(data["x"][sl], "i1")
                == copies["input_sha256"]["features_sha256"]
            )
            assert (
                harray(data["q"][sl]) == copies["input_sha256"]["original_q_sha256"]
                and harray(data["m"][sl]) == copies["input_sha256"]["original_m_sha256"]
            )
            assert np.array_equal(data["m"][sl], m.direct[b.cells]) and np.array_equal(
                data["q"][sl], m.aux[b.cells]
            )
            assert copies["feedback_sha256"] == harray(b.y, "i1") and copies[
                "mask_sha256"
            ] == harray(b.y >= 0, "u1")
            for arm in v.ARMS:
                assert (
                    harray(q23[arm]) == copies["joint_sha256"][arm]
                    and harray(p23[arm]) == copies["marginal_sha256"][arm]
                )
            assert np.array_equal(q["bank"], q23["bank"]) and np.array_equal(
                p["bank"], p23["bank"]
            )
            assert np.array_equal(q["bank"], data["bank_joint"][sl]) and np.array_equal(
                p["bank"], data["b"][sl]
            )
            if t < WARM:
                bp = m.direct
                qp = m.q
                assert all(
                    np.array_equal(p[arm], p["bank"])
                    and np.array_equal(q[arm], q["bank"])
                    for arm in ARMS
                )
            else:
                qp, weights, bp = v.r21.fixed_bank(
                    m, v.r21.Surface(months[t - gap - 3 : t - gap + 1], "a")
                )
                assert len(weights) == 2871
                joined[t] = (q23 | q, p23 | p)
            diff = max(
                np.max(abs(bp[b.cells] - p["bank"])),
                np.max(abs(qp[b.cells] - q["bank"])),
            )
            assert diff < 3e-12
            err = max(err, float(diff))
            current.append(
                Block(
                    t, data["x"][sl], data["b"][sl], data["bank_joint"][sl], b.y[:, 0]
                )
            )
            stats["all_hour_bank_pairs_exact"] += len(b.y)
            stats["scored_hour_bank_pairs_exact"] += (t >= WARM) * len(b.y)
        blocks[c] = current
        combined["permanent", c] = joined
    return (
        panel,
        combined,
        blocks,
        dict(counts=stats, max_independent_bank_abs_difference=err),
    )


def inspect_fit(rec, fitted, force=False):
    state = fitted.state
    axis = state[0]
    check_values(rec, features=list(axis), cell_counts=list(fitted.count))
    ok = force or fitted.eligible
    assert rec["eligible"] == ok
    if ok:
        assert make_state(rec["state"]) == state
        penalty = fsum(d * d * 0.5 for d in state[1])
        for k, val in [
            ("penalty", penalty),
            ("data_loss", fitted.nats - penalty),
            ("objective", fitted.nats),
        ]:
            close(rec[k], val, 2e-8)
    else:
        assert all(
            rec[k] is None for k in ("state", "penalty", "data_loss", "objective")
        )


def rankings(rec, arm, op, blocks, stats):
    fits = op["fits"]
    role = op["roles"][arm]
    t = op["t"]
    hist = [blocks[j] for j in op["history"]]
    y = np.concatenate([b.y for b in hist])
    axis = role["I"][0]
    check_values(
        rec,
        block_id=t,
        history_block_ids=op["history"],
        history_rows=len(y),
        known_a_count=int((y >= 0).sum()),
        a_zero_count=int((y == 0).sum()),
        a_one_count=int((y == 1).sum()),
    )
    expect = op["selection"][arm]
    check_values(
        rec,
        attempted_candidates=expect["scanned"],
        eligible_candidates=expect["eligible"],
        ineligible_candidates=expect["invalid"],
    )
    assert make_state(rec["incumbent_state"]) == role["I"]
    expect_fit = (
        (None if "T" in role else fits[()]) if arm.startswith("fixed_") else fits[axis]
    )
    if expect_fit is None:
        assert rec["refit"] is rec["refit_state"] is None
    else:
        inspect_fit(rec["refit"], expect_fit, True)
        assert make_state(rec["refit_state"]) == expect_fit.state
    assert make_state(rec["challenger_state"]) == role.get("T")
    assert make_state(rec["selected_state"]) == (
        role.get("T", fits[()].state) if arm.startswith("fixed_") else role["I"]
    )
    if arm == "global":
        axes = []
    elif arm in ("fixed_stump", "fixed_pair"):
        axes = [k for k in fits if len(k) == (1 if arm == "fixed_stump" else 2)]
    elif len(axis) == 2:
        axes = []
    else:
        axes = [
            k
            for k in fits
            if set(axis) < set(k)
            and (len(k) == len(axis) + 1 or arm == "direct" and not axis)
        ]
    assert {tuple(z["features"]) for z in rec["candidates"]} == set(axes) and len(
        rec["candidates"]
    ) == len(axes)
    for entry in rec["candidates"]:
        inspect_fit(entry, fits[tuple(entry["features"])])
        stats["candidate_rows"] += 1
    assert set(rec["nested"]) == {k for k in role if k in ("S0", "S1")}
    for k, entry in rec["nested"].items():
        inspect_fit(entry, fits[role[k][0]])
        stats["nested_fits"] += 1


def gain_values(loss):
    return {
        k: loss[a] - loss[b] if a in loss and b in loss else None
        for k, a, b in [
            ("ti", "I", "T"),
            ("tr", "R", "T"),
            ("ri", "I", "R"),
            ("ts0", "S0", "T"),
            ("ts1", "S1", "T"),
        ]
    }


def compare_numeric_dict(record, values):
    for k, value in values.items():
        if value is None:
            assert record[k] is None
        else:
            close(record[k], value, 2e-8)


def inspect_events(site, feedback, blocks, panel):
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
        assert next(iss, None) is next(commits, None) is next(shadows, None) is None
    return dict(counts=stat, openings=history, reviews=evidence), all_meta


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
            if arm == "global":
                axes = []
            elif arm.startswith("fixed_"):
                axes = [k for k in fits if len(k) == (1 if arm == "fixed_stump" else 2)]
            elif len(axis) == 2:
                axes = []
            else:
                axes = [
                    k
                    for k in fits
                    if set(axis) < set(k)
                    and (len(k) == len(axis) + 1 or arm == "direct" and not axis)
                ]
            charged = set(axes)
            eligible = {k for k in axes if fits[k].eligible}
            w.update(
                structural_candidates=len(axes),
                eligible_candidates=len(eligible),
                ineligible_candidates=len(axes) - len(eligible),
                candidate_cells=sum(2 ** len(k) for k in axes),
            )
            if arm in GATED or not eligible:
                k = axis if arm in GATED else ()
                charged.add(k)
                eligible.add(k)
            w["support_rows"] += known * sum(map(len, charged))
            w["reused_fits"] += sum(k in role for k in ("S0", "S1"))
            scratch = max(scratch, known * (width + 8 + 1 + 4 * 11 * 8 + 8))
            for k in eligible:
                num = 2 ** len(k)
                w[("global_fits", "stump_fits", "pair_fits")[len(k)]] += 1
                w.update(
                    grouped_loss_row_offsets=known * 11,
                    scored_leaf_offset_options=11 * num,
                    exact_leaf_score_rows=fits[k].exact_rows,
                    candidate_objective_rows=known,
                    penalty_terms=num,
                )
                scratch = max(
                    scratch,
                    known * (width + 11 * 8 + 8 + 8 + 8 + 17) + num * (8 + 2 * 11 * 8),
                )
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


def resources(site, fb, blocks, details):
    d = HERE / site.name
    work = read(d / "work.json")["clocks"]
    old = read(PARENT / site.name / "work.json")["scenarios"]["permanent"]["clocks"]
    prices = read(d / "standalone_costs.json")
    stats = Counter()
    for c, gap in CLOCKS.items():
        archive = old[c]["after_terminal"]
        raw = work[c]["shared_bank"]
        assert (
            raw["bank"] == archive["arms"]["bank"]
            and raw["calendar"] == archive["calendars"]["base"]
        )
        for arm in ARMS:
            price = prices["clocks"][c][arm]
            if arm != "bank":
                rec = work[c]["arms"][arm]
                warm, score, env = account(arm, blocks[c], fb, details[c], gap)
                check_values(rec, **env)
                assert rec["peak_returned_ranking_metadata_bytes"] > 0
                assert make_state(rec["state"]) == details[c][0][-1]["states"][arm]
                for key, counters in [("warm", warm), ("scored", score)]:
                    for name, num in rec[key].items():
                        assert num == counters[name], (
                            site.name,
                            c,
                            arm,
                            key,
                            name,
                            num,
                            counters[name],
                        )
                        stats["independent_work_counter_fields"] += 1
                    assert set(counters) <= set(rec[key])
            check_values(
                price,
                calendar_peak_numeric_bytes=raw["calendar"]["peak_numeric_bytes"],
                head_peak_numeric_bytes=raw["bank"]["peak_state_array_bytes"],
                residual_peak_numeric_bytes=work[c]["arms"][arm][
                    "peak_state_array_bytes"
                ]
                if arm != "bank"
                else 0,
            )
            for field in ("passes_ns", "passes_cpu_ns"):
                assert len(price[field]) == 3
                for passed in price[field]:
                    s = Counter(passed["bank"])
                    s.update(passed.get("residual", {}))
                    assert s == passed["standalone"] and all(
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
                        sum(r.get(bucket, {}).get(ph, 0) for ph in phases)
                        for r in price["passes_ns"]
                    ]
                    assert price[
                        prefix + "_" + op + "_us_per_hour"
                    ] == statistics.median(samples) / (17540 * 1000)
            tr = price["trace"]
            assert (
                0
                <= tr["temporary_above_endpoints_bytes"]
                <= tr["over_entry_bytes"]
                <= tr["total_traced_bytes"]
            )
            stats["standalone_arms"] += 1
    for action, z in [
        ("issue", read(d / "boundary.json")),
        ("price", prices["boundary"]),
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
            "site_inputs/delayed.npz",
            "site_inputs/prompt.npz",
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
        shared_bank_matches_R23=True,
        native_cost_sha256=digest(d / "standalone_costs.json"),
        schedule_cost_sha256=digest(d / "schedule_costs.json"),
    )


def service(site, assess, blocks, all_meta):
    """Check each dated real service interval, including its class-wise forward contribution."""
    d = HERE / site.name
    rec = read(d / "mechanism.json")
    totals = Counter()
    facts = {}
    for k, pin in (rec["evidence_sha256"] | rec["output_sha256"]).items():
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
                        l0, l1 = binloss(forecast(hour, old)[0], y)
                        r0, r1 = binloss(forecast(hour, new)[0], y)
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


def custody():
    pins = {}
    for name in (
        "protocol_lock.json",
        "source/source_lock.json",
        "source/implementation_lock.json",
        "implementation_lock.json",
        "service_analysis_lock.json",
    ):
        path = HERE / name
        doc = read(path)
        pins[name] = digest(path)
        for k, r in doc.items():
            if (k == "sha256" or k.endswith("_sha256")) and isinstance(r, dict):
                for f, value in r.items():
                    fp = (
                        (ROOT / f)
                        if str(f).startswith("research/")
                        else path.parent / f
                    )
                    if name == "service_analysis_lock.json" and f.endswith(
                        "/round_24/prototype/residual_fixture.py"
                    ):
                        snapshot = HERE / "registration/service_residual_fixture.py"
                        assert (
                            digest(snapshot)
                            == value
                            == "31df03262849cada50ac006f23325b4d11b1fa9130b26020ad3491c731d791ce"
                        )
                        pins["registered_synthetic_service_fixture"] = {
                            "sha256": value,
                            "path": str(snapshot.relative_to(ROOT)),
                            "later_fixture_sha256": digest(fp),
                        }
                    else:
                        assert digest(fp) == value, (name, k, f)
    from zipfile import ZipFile

    lock = read(HERE / "implementation_lock.json")
    assert (
        pins["implementation_lock.json"]
        == "976bf7b37393713fe156ad8b29ce66933294f2405b5be2de4cfd17765eff472d"
    )
    assert digest(HERE / "execution_files.zip") == lock["package_sha256"]
    with ZipFile(HERE / "execution_files.zip") as archive:
        for n in archive.namelist():
            assert hashlib.sha256(archive.read(n)).hexdigest() == lock["sha256"][n]
    previous = read(PARENT / "verification.json")
    assert previous["status"] == "passed" and previous["verifier_sha256"] == digest(
        PREV
    )
    add_path = HERE / "service_custody_addendum.json"
    add = read(add_path)
    assert digest(HERE / add["original_manifest"]) == add["original_manifest_sha256"]
    for path, checksum in [
        ("snapshot", "snapshot_sha256"),
        ("final_fixture", "final_fixture_sha256"),
    ]:
        assert digest(ROOT / add[path]) == add[checksum]
    assert digest(HERE / add["verification_path"]) == add["verification_sha256"]
    validation = read(HERE / add["verification_path"])
    early, final = (
        validation["runs"]["service_registration"],
        validation["runs"]["prototype_release"],
    )
    assert (
        early["tests_passed"] == final["tests_passed"] == 3
        and early["trajectory_sha256"] == final["trajectory_sha256"]
        and len(early["trajectory_sha256"]) == 22
    )
    pins["service_fixture_addendum_sha256"] = digest(add_path)
    pins["service_fixture_validation_sha256"] = add["verification_sha256"]
    return pins


def verify_site(site):
    v.configure(site)
    d = HERE / site.name
    assess, source, *_ = v.source(site)
    fb = v.supplied(site, assess)
    panels, combined, blocks, bank = originals(site, fb)
    events, meta = inspect_events(site, fb, blocks, panels)
    scores = outcomes(site, d, assess, combined)
    exec_receipt = read(d / "execution_receipt.json")
    check_values(
        exec_receipt,
        status="passed",
        site=site.name,
        implementation_lock_sha256=digest(HERE / "implementation_lock.json"),
        protocol_lock_sha256=digest(HERE / "protocol_lock.json"),
    )
    for f, val in exec_receipt["sha256"].items():
        assert digest(d / f) == val
    reproduction = read(d / "reproduction.json")
    check_values(
        reproduction,
        verified=True,
        site=site.name,
        original_receipt_sha256=digest(d / "execution_receipt.json"),
        byte_identical_files=len(reproduction["sha256"]),
    )
    for f, val in reproduction["sha256"].items():
        assert digest(d / f) == val
    assert read(d / "standalone_costs.json")["execution_receipt_sha256"] == digest(
        d / "execution_receipt.json"
    )
    return dict(
        source=source,
        bank=bank,
        events=events,
        scores=scores,
        work=resources(site, fb, blocks, meta),
        service=service(site, assess, blocks, meta),
        execution_receipt_sha256=digest(d / "execution_receipt.json"),
        reproduction=dict(
            sha256=digest(d / "reproduction.json"),
            source_files_matched=len(reproduction["sha256"]),
        ),
        results_sha256=digest(d / "results.json"),
    )


def verify():
    pins = custody()
    return dict(
        status="passed",
        verifier_sha256=digest(Path(__file__)),
        predecessor_sha256=digest(PREV),
        locks=pins,
        fixtures=fixtures(),
        sites={k: verify_site(s) for k, s in v.SITES.items()},
        scope="Historical source and masks, calendar, fixed bank, candidate fits, original confirmation roles, deployment, utility, schedule bounds, counter arithmetic and byte-identical original commitments checked. Timers and allocator traces are measured natively and their aggregation and retained receipts are verified.",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fixtures-only",
        action="store_true",
        help="verify only fabricated residual fixtures",
    )
    parser.add_argument(
        "--output", type=Path, help="write deterministic JSON to this path"
    )
    args = parser.parse_args()
    result = fixtures() if args.fixtures_only else verify()
    data = json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(data)
    else:
        print(data, end="")
