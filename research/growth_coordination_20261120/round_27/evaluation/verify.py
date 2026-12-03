"""Verify retrospective Round 27 portfolio allocations and their publication receipts."""

import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack
import csv
from datetime import datetime
from decimal import Decimal, localcontext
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

import numpy as np

from verify_optimum import certify, fixtures, fraction, CAP, product_interval

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[1] / "round_26/evaluation"
ROOT = HERE.parents[3]


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def module(label, path, pin):
    assert digest(path) == pin, (label, pin)
    s = importlib.util.spec_from_file_location(label, path)
    m = importlib.util.module_from_spec(s)
    sys.modules[label] = m
    s.loader.exec_module(m)
    return m


old = module(
    "r26_independent_field",
    PRIOR / "verify.py",
    "986ada280b0fde6e5f5cebcb20709d38c7cc37ef571b761ef795a6d21a99a909",
)
prev = old.prev
read, check_values, number_fields, fsum = (
    old.read,
    old.check_values,
    old.number_fields,
    math.fsum,
)
KEYS = (
    "scenario",
    "clock",
    "phase",
    "block",
    "month",
    "issue_time",
    "timestamp",
    "cell",
)
NEW = ("allocator", "menu")
ALL_ARMS = NEW + old.ALL_ARMS
close = old.close
CODES, CLOCKS, COHORTS, WARM, SCORE, EPS = (
    old.CODES,
    old.CLOCKS,
    old.COHORTS,
    24,
    24,
    old.EPS,
)
v, r12, r19, r20, subset = old.v, old.r12, old.r19, old.r20, old.subset
day, datekeys, plan, payoff, loss_a, calibration, score_check = (
    old.day,
    old.datekeys,
    old.plan,
    old.payoff,
    old.loss_a,
    old.calibration,
    old.score_check,
)


def source(name):
    key, start, _ = COHORTS[name]
    base = prev.SITES[key]
    site = v.Site(key, base.resource, start, base.fields)
    fresh = name == "broadway_2019"
    assess, note, *_ = old.fresh_source(site) if fresh else prev.source(site)
    source_path = (PRIOR if fresh else old.PRIOR) / "source" / key
    with old.bind_prior(day=day):
        feedback = prev.supplied(site, assess)
        canary = prev.masking_canary(site, assess, feedback)
    native = PRIOR / name / "native" if fresh else old.PRIOR / key
    return site, assess, dict(raw=note, mask=canary), source_path, native


def cross_entropy(values, g):
    return fsum((-g) * np.log(values) - (1 - g) * np.log1p(-values))


def valued(q, p, g):
    increments = old.stable_excess(q, p)
    return fsum((1 - g) * increments[:, 0] + g * increments[:, 1])


def lift(bank, old_m, new_m):
    out = bank.copy()
    moved = old_m != new_m
    for i, j, mass in [(0, 2, 1 - new_m[moved]), (1, 3, new_m[moved])]:
        a, b = bank[moved, i], bank[moved, j]
        smaller = a <= b
        s = mass * (np.minimum(a, b) / (a + b))
        out[moved, i] = np.where(smaller, s, mass - s)
        out[moved, j] = np.where(smaller, mass - s, s)
    return out


def commits(q, m):
    return prev.stream_hash(q, m)


def forecast_trace(name, site, assessment, native, *, compare_assessor=True):
    root = HERE / name
    prior = PRIOR / name
    with gzip.open(native / "commitments.jsonl.gz", "rt") as f:
        native_pins = {
            (r["clock"], r["block"]): r["sha256"]
            for r in map(json.loads, f)
            if r["kind"] == "issue"
        }
    with gzip.open(prior / "transform_issues.jsonl.gz", "rt") as f:
        old_signatures = list(map(json.loads, f))
    protected = {
        (r["clock"], r["block"], r["arm"]): r["sha256"] for r in old_signatures
    }
    prior_work = {(r["clock"], r["block"], r["arm"]): r["work"] for r in old_signatures}
    combined = {}
    work = Counter()
    peaks = Counter()
    details = []
    menus = Counter()
    native_projection = io.BytesIO()
    reference = {c: [] for c in CLOCKS}
    with ExitStack() as ctx:
        inputs = [
            csv.DictReader(ctx.enter_context(gzip.open(f, "rt")))
            for f in (
                native / "panels.csv.gz",
                prior / "transformed.csv.gz",
                root / "allocated.csv.gz",
            )
        ]
        ledger = ctx.enter_context(gzip.open(root / "allocation_issues.jsonl.gz", "rt"))
        valtable, risk_table = (
            csv.DictReader(ctx.enter_context(gzip.open(root / file, "rt")))
            if compare_assessor
            else iter(())
            for file in ("valuation.csv.gz", "issue_risk.csv.gz")
        )
        gp = ctx.enter_context(
            gzip.GzipFile(
                fileobj=native_projection,
                filename="",
                mode="wb",
                mtime=0,
                compresslevel=5,
            )
        )
        out = csv.writer(
            ctx.enter_context(io.TextIOWrapper(gp, encoding="utf-8", newline="")),
            lineterminator="\n",
        )
        out.writerow((*KEYS, "q", "g", *("b_" + s for s in CODES)))
        for c in CLOCKS:
            combined["permanent", c] = {}
            for t, block in enumerate(assessment):
                n = len(block.y)
                st = [dt.isoformat() for dt in block.dates]
                mo = st[0][:7]
                phase = "warm" if t < WARM else "scored"
                q = {}
                m = {}
                archive = {}
                for j, (rd, arms) in enumerate(
                    zip(inputs, (prev.COMPETITORS, old.ARMS, NEW), strict=True)
                ):
                    rows = list(itertools.islice(rd, n))
                    for rr, ts, cell in zip(rows, st, block.cells, strict=True):
                        assert tuple(rr[k] for k in KEYS) == (
                            "permanent",
                            c,
                            phase,
                            str(t),
                            mo,
                            st[0],
                            ts,
                            str(cell),
                        )
                        if j == 0:
                            out.writerow(
                                (
                                    *(rr[k] for k in KEYS),
                                    rr["m_bank"],
                                    rr["m_domain_direct"],
                                    *(rr[f"p_bank_{s}"] for s in CODES),
                                )
                            )
                    for arm in arms:
                        q[arm] = np.asarray(
                            [[float(x[f"p_{arm}_{s}"]) for s in CODES] for x in rows]
                        )
                        m[arm] = np.asarray([float(x["m_" + arm]) for x in rows])
                        if j < 2:
                            pin = (
                                native_pins[c, t][arm]
                                if not j
                                else protected[c, t, arm]
                            )
                            assert commits(q[arm], m[arm]) == pin, arm
                            work["old_hourly_forecasts_checked"] += n
                        else:
                            archive[arm] = np.asarray(
                                [float(x["c_" + arm]) for x in rows]
                            )
                ref = {a: protected[c, t, a] for a in ("casewise", "subset_common")}
                reference[c].append(ref)
                bank = m["bank"]
                g = m["domain_direct"]
                k = max(1, n // 10)
                case, shared = m["casewise"], m["subset_common"]
                vdiff = valued(case, shared, g)
                winner = "casewise" if vdiff >= 0 else "subset_common"
                exact_margin = precise_gain(g, case, shared)
                winner = "casewise" if exact_margin >= 0 else "subset_common"
                native_choice = (
                    "casewise"
                    if cross_entropy(case, g) <= cross_entropy(shared, g)
                    else "subset_common"
                )
                if winner != native_choice:
                    assert abs(vdiff) < 5e-13
                    work["stable_value_vs_rounded_total_ties"] += 1
                gap = valued(m["allocator"], m["menu"], g)
                recs = []
                authored = None
                for a in NEW:
                    rec = json.loads(next(ledger))
                    recs.append(rec)
                    p = m[a]
                    joint = q[a]
                    check_values(
                        rec,
                        arm=a,
                        clock=c,
                        phase=phase,
                        month=mo,
                        block=t,
                        N=n,
                        K=k,
                        allowance=EPS,
                        sha256=commits(joint, p),
                        equal_to_bank=int(np.sum(p == bank)),
                        equal_to_growth=int(np.sum(p == g)),
                        growth_disagreement=int(np.sum(g != bank)),
                        fully_retained=int(np.sum((g != bank) & (p == g))),
                        partially_retained=int(np.sum((p != bank) & (p != g))),
                        menu_and_allocator_identical=bool(
                            np.array_equal(m["menu"], m["allocator"])
                        ),
                        menu_and_allocator_joint_identical=bool(
                            np.array_equal(q["menu"], q["allocator"])
                        ),
                    )
                    assert np.array_equal(lift(q["bank"], bank, p), joint)
                    assert abs(rec["objective"] - cross_entropy(p, g)) < 2e-10
                    assert abs(rec["menu_minus_allocator_objective_nats"] - gap) < 4e-12
                    inc = old.stable_excess(bank, p)
                    costs = inc.max(axis=1)
                    np.testing.assert_allclose(
                        archive[a], costs, rtol=2e-13, atol=6e-16
                    )
                    assert (
                        abs(rec["top_k_sum_c"] - fsum(sorted(costs, reverse=True)[:k]))
                        < 3e-12
                        and abs(rec["max_c"] - max(costs)) < 2e-13
                        and abs(rec["sum_c"] - fsum(costs)) < 3e-11
                    )
                    order = sorted(range(n), key=lambda i: -old.severity(bank[i], p[i]))
                    assert (
                        rec["order_sha256"]
                        == hashlib.sha256(
                            np.asarray(order, dtype="<i8").tobytes()
                        ).hexdigest()
                    )
                    workrec = rec["work"]
                    check_values(
                        workrec,
                        intended_rows=n,
                        post_issue_state_bytes=0,
                        returned_array_bytes=72 * n,
                    )
                    if a == "menu":
                        cert = rec["certificate"]
                        assert (
                            rec["path"] == "menu"
                            and rec["gap_bound"] is None
                            and cert["lower_bound"] is None
                        )
                        # Difference is casewise absolute loss minus subset absolute loss.
                        from decimal import Decimal

                        assert (
                            Decimal.from_float(cert["casewise_minus_subset_lower"])
                            <= -exact_margin
                            <= Decimal.from_float(cert["casewise_minus_subset_upper"])
                        )
                        for model, prefix in [
                            ("casewise", "casewise"),
                            ("subset_common", "common_subset"),
                        ]:
                            checked = prior_work[c, t, model]
                            for k0, val in checked.items():
                                assert workrec[prefix + "_" + k0] == val
                        assert rec["menu_choice"] == winner
                        chosen = rec["menu_choice"]
                        assert (
                            ref[chosen] == rec["sha256"]
                            and np.array_equal(m[chosen], p)
                            and np.array_equal(q[chosen], joint)
                        )
                        assert old.product_safe(
                            sorted(
                                [
                                    old.severity(b, x)
                                    for b, x in zip(bank, p, strict=True)
                                ],
                                reverse=True,
                            )[:k],
                            1.0,
                        )
                        if np.array_equal(case, shared):
                            assert chosen == "casewise"
                        menus[chosen] += 1
                    else:
                        authored = independent_allocation(
                            rec,
                            bank,
                            g,
                            p,
                            k,
                            costs,
                            m["casewise"],
                            old.stable_excess(bank, g).max(axis=1),
                            gap,
                        )
                        peaks["max_certified_remaining_possible_gain_nats"] = max(
                            peaks["max_certified_remaining_possible_gain_nats"],
                            authored["gap_upper"],
                        )
                        peaks["max_declared_gap_nats"] = max(
                            peaks["max_declared_gap_nats"], rec["gap_bound"]
                        )
                        work["branch/" + rec["path"]] += 1
                    work["issue_certificates_checked"] += 1
                    work["original_new_hourly_forecast_rows"] += n
                    work["bitwise_lift_coordinates"] += 4 * n
                assert authored is not None
                details.append(
                    dict(
                        clock=c,
                        block=t,
                        month=mo,
                        path=recs[0]["path"],
                        menu=recs[1]["menu_choice"],
                        gap_upper=authored["gap_upper"],
                        true_equal_cap_gap_upper=authored.get(
                            "exact_equal_cap_gap_upper"
                        ),
                        declared_gap=recs[0]["gap_bound"],
                        repair_cost=recs[0]["certificate"].get("repair_objective_cost"),
                        valuation_advantage=gap,
                    )
                )
                if compare_assessor:
                    verify_valuations(
                        valtable, risk_table, c, t, phase, mo, n, k, q, m, archive, recs
                    )
                if t >= WARM:
                    combined["permanent", c][t] = q, m
        assert all(
            next(rd, None) is None for rd in [*inputs, ledger, valtable, risk_table]
        )
    receipt = read(root / "allocation_receipt.json")
    assert (
        hashlib.sha256(native_projection.getvalue()).hexdigest()
        == receipt["projected_inputs_sha256"]
    )
    expected_bytes = (json.dumps(reference, indent=2, allow_nan=False) + "\n").encode()
    assert (
        hashlib.sha256(expected_bytes).hexdigest() == receipt["menu_reference_sha256"]
    )
    return combined, dict(
        counts=work, peaks=peaks, menu_choices=menus, per_issue=details
    )


def objective_interval(values, truth):
    with localcontext() as ctx:
        ctx.prec = 78
        lower = upper = Decimal(0)
        for (p, g), n in Counter(zip(values, truth, strict=True)).items():
            p, g = fraction(p), fraction(g)
            for prob, weight in ((p, g), (1 - p, 1 - g)):
                dl, du = product_interval(n * weight, 1 / prob)
                lower = (lower + dl).next_minus()
                upper = (upper + du).next_plus()
        return lower, upper


def equal_cap_gap(values, q, g):
    # When the exact real-valued equal-cap KKT test succeeds, the optimal
    # probability is known analytically, including sub-ULP distance from the issue.
    with localcontext() as ctx:
        ctx.prec = 78
        lo = hi = Decimal(0)
        for (p0, q0, g0), n in Counter(zip(values, q, g, strict=True)).items():
            p, b, t = map(fraction, (p0, q0, g0))
            opt = min(max(t, b / CAP), 1 - (1 - b) / CAP)
            for weight, ratio in ((n * t, opt / p), (n * (1 - t), (1 - opt) / (1 - p))):
                if ratio == 1:
                    continue
                dl, du = product_interval(weight, max(ratio, 1 / ratio))
                if ratio < 1:
                    dl, du = -du, -dl
                lo = (lo + dl).next_minus()
                hi = (hi + du).next_plus()
        assert hi >= 0
        return max(Decimal(0), lo), hi


def independent_allocation(rec, q, g, p, k, costs, casewise, raw, gap):
    cert = rec["certificate"]
    path = rec["path"]
    # The independent certificate optimizes a tangent LP from the issued coordinates.
    proof = certify(q, g, p, k)
    assert abs(proof["topk"] - rec["top_k_sum_c"]) < 2e-12
    assert gap >= -proof["gap_upper"] - 2e-11
    x = q != g
    if not np.any(x):
        assert path == "neutral" and np.array_equal(p, q)
    elif old.product_safe(
        sorted([old.severity(a, b) for a, b in zip(q, g, strict=True)], reverse=True)[
            :k
        ],
        1.0,
    ):
        assert path == "unconstrained" and np.array_equal(p, g)
    elif path == "equal_cap":
        assert np.array_equal(p, casewise)
    else:
        assert path == "general"
    work = rec["work"]
    check_values(
        work,
        intended_rows=len(q),
        repair_steps=cert["repair_steps"],
        issued_joint_rows=len(q),
        post_issue_state_bytes=0,
    )
    assert (
        cert["primal_lower"] <= rec["objective"] + 2e-11
        and rec["objective"] <= cert["primal_upper"] + 2e-11
    )
    assert (
        abs(cert["primal"] - rec["objective"]) < 2e-11
        and rec["gap_bound"] == cert["gap_bound"]
    )
    assert (
        abs(cert["budget"] - k * EPS) < 1e-15
        and abs(cert["budget_slack"] - (k * EPS - proof["topk"])) < 2e-11
    )
    assert cert["gap_target"] == 1e-9 + len(q) * 1e-10 and cert["tolerance_met"] == (
        cert["gap_bound"] <= cert["gap_target"]
    )
    assert (
        cert["repair_steps"] >= 0
        and cert["repair_objective_cost"] >= 0
        and cert["iterations"]
        == work.get("threshold_steps", 0) + work.get("dual_steps", 0)
    )
    assert proof["gap_upper"] <= cert["gap_target"], (path, proof, cert)
    if path in ("neutral", "unconstrained"):
        assert rec["gap_bound"] == proof["gap_upper"] == 0 and cert["iterations"] == 0
    # Granted bound and the separately evaluated dual both certify the same incumbent.
    assert (
        cert["lower_bound"] <= cert["primal_lower"]
        and cert["primal_upper"] - cert["lower_bound"] >= 0
    )
    assert math.isclose(
        cert["roundoff_allowance"],
        max(
            abs(cert["primal"] - cert["primal_lower"]),
            abs(cert["primal"] - cert["primal_upper"]),
        ),
        rel_tol=0,
        abs_tol=0,
    )
    assert rec["work"].get("primal_log_enclosures", 0) >= 0
    if cert["repair_steps"] == 0:
        assert cert["repair_objective_cost"] == 0
    elif 0 < cert["repair_steps"] <= 3 and not cert["fallback_reason"]:
        upper = p.copy()
        for _ in range(cert["repair_steps"]):
            upper = np.nextafter(upper, g)
        possible = precise_gain(g, upper, p)
        assert 0 <= cert["repair_objective_cost"] <= float(possible) + 1e-20
    if path == "equal_cap":
        gradients = []
        for base, growth in zip(q, g, strict=True):
            a, b = (
                (fraction(base), fraction(growth))
                if growth <= base
                else (1 - fraction(base), 1 - fraction(growth))
            )
            gradients.append(max(0, (a / CAP - b) / (1 - a / CAP)))
        lam = sum(gradients) / k
        # Endpoints with exactly d=e have h=0 for self-valued growth; counts
        # on them still fill tied risk slots. No epsilon is needed in this test.
        assert max(gradients) <= lam and cert.get("equal_cap_kkt", True) is True
    cost_low, cost_high = objective_interval(p, g)
    assert (
        Decimal.from_float(cert["primal_lower"])
        <= cost_low
        <= cost_high
        <= Decimal.from_float(cert["primal_upper"])
    )
    if path == "equal_cap":
        _, actual = equal_cap_gap(p, q, g)
        assert actual <= Decimal.from_float(rec["gap_bound"]), (
            actual,
            rec["gap_bound"],
        )
        proof["exact_equal_cap_gap_upper"] = float(actual)
    assert work.get("exact_risk_rows", 0) % len(q) == 0
    return proof


def field_outcomes(name, site, directory, assessment, original):
    ARMS = ALL_ARMS
    SIDE = site.peers
    SCENARIOS = prev.SCENARIOS
    DESIGNS = prev.DESIGNS
    v.configure(site)
    meta = read(directory / "results.json")
    source_dir = (
        (PRIOR if name == "broadway_2019" else old.PRIOR) / "source" / site.name
    )
    native = (
        PRIOR / name / "native" if name == "broadway_2019" else old.PRIOR / site.name
    )
    check_values(
        meta,
        site=name,
        arms=list(ALL_ARMS),
        field_ids=list(site.peers),
        comparisons=276,
        primary="allocator_vs_menu",
        cohort="retrospective",
        originals_rechecked=22,
        field_protocol_sha256=digest(HERE / "OUTCOMES_PROTOCOL.md"),
        source_assessment_sha256=digest(source_dir / "assessment.csv.gz"),
        source_feedback_sha256=digest(source_dir / "feedback.csv.gz"),
        native_panel_sha256=digest(native / "panels.csv.gz"),
        r26_protected_panel_sha256=digest(PRIOR / name / "transformed.csv.gz"),
        allocated_sha256=digest(directory / "allocated.csv.gz"),
    )
    for fn, rec in meta["artifacts"].items():
        assert rec["sha256"] == digest(directory / fn)
    with gzip.open(directory / "score_groups.json.gz", "rt") as f:
        R = json.load(f)
    with gzip.open(PRIOR / name / "score_groups.json.gz", "rt") as f:
        prior_groups = json.load(f)["scenarios"]["permanent"]["clocks"]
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
                loss = old.stable_excess(m["allocator"], m["menu"])[:, [0, 1, 0, 1]]
                ja, jb = q["allocator"], q["menu"]
                diff = ja - jb
                near = np.abs(diff) < 0.5 * jb
                joint = np.log(ja) - np.log(jb)
                joint[near] = np.log1p(diff[near] / jb[near])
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
                            payoff(ac[k, "allocator"], k) - payoff(ac[k, "menu"], k),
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
                    old_rec = (
                        prior_groups[c][tag][key] if key else prior_groups[c]["all"]
                    )
                    assert (
                        rec["budget"] == old_rec["budget"]
                        and rec["availability"] == old_rec["availability"]
                    )
                    for pair, data in old_rec["comparisons"].items():
                        assert data == rec["comparisons"][pair]
                    for a0, block0 in old_rec["arms"].items():
                        current = rec["arms"][a0]
                        assert all(
                            current[label] == block0[label]
                            for label in ("joint", "schedules", "calibration")
                        )
                        for sample, fields in block0["a"].items():
                            assert all(
                                current["a"][sample][k0] == v0
                                for k0, v0 in fields.items()
                                if k0 != "rank"
                            )
                    stats["preserved_r26_within_view_pairs"] += len(
                        old_rec["comparisons"]
                    )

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
                        report["all"]["comparisons"]["allocator_vs_" + k]["a"][
                            "withheld"
                        ]
                    )
                    for k in ARMS[1:]
                }
        assert all(next(rr, None) is None for rr in (selections, ties, witness))
    price = read(directory / "schedule_costs.json")
    assert price["allocated_sha256"] == meta["allocated_sha256"]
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
        assert (
            z["primary"] == whole["comparisons"]["allocator_vs_menu"]
            and z["allocator"] == whole["arms"]["allocator"]
            and z["menu"] == whole["arms"]["menu"]
        )
        q, m, _ = stored["permanent", c]
        same = m["allocator"] == m["menu"]
        joint = np.all(q["allocator"] == q["menu"], axis=1)
        check_values(
            z,
            exact_forecast_ties_total=int(same.sum()),
            exact_joint_ties_total=int(joint.sum()),
            exact_forecast_ties_valid_held=int((hold & (y[:, 0] >= 0) & same).sum()),
        )
    return dict(counts=stats, a_withheld_gains=prim)


def precise_gain(g, first, second):
    from decimal import Decimal, localcontext

    with localcontext() as ctx:
        ctx.prec = 80
        value = Decimal(0)
        for (b, p, q), count in Counter(zip(g, first, second, strict=True)).items():
            if p == q:
                continue
            p, q, b = (Decimal.from_float(float(z)) for z in (p, q, b))
            value += count * (b * (p / q).ln() + (1 - b) * ((1 - p) / (1 - q)).ln())
        return value


def verify_valuations(table, risks, c, t, phase, mo, n, k, j, m, archive, recs):
    from decimal import Decimal

    tag = dict(clock=c, block=t, phase=phase, month=mo)
    g = m["domain_direct"]
    p = m["allocator"]
    bank = m["bank"]
    armset = set()
    for _ in ALL_ARMS:
        row = next(table)
        name = row["arm"]
        assert name in ALL_ARMS and name not in armset
        armset.add(name)
        alt = m[name]
        number_fields(
            row,
            tag
            | dict(
                n=n,
                candidate_valued_nats=cross_entropy(alt, g),
                candidate_valued_gain_of_allocator_nats=valued(p, alt, g),
                candidate_valued_gain_vs_bank_nats=-valued(bank, alt, g),
                exact_allocator_disagreements=int((p != alt).sum()),
                material_allocator_disagreements=int((abs(p - alt) > 1e-12).sum()),
            ),
            3e-11,
        )
    precise = precise_gain(g, m["allocator"], m["menu"])
    for a, rec in zip(NEW, recs, strict=True):
        row = next(risks)
        delta = old.stable_excess(bank, m[a])
        cost = delta.max(axis=1)
        top = fsum(sorted(cost, reverse=True)[:k])
        win = rec["menu_choice"]
        other = "casewise" if win == "subset_common" else "subset_common"
        margin = precise_gain(g, m[win], m[other])
        number_fields(
            row,
            tag
            | dict(
                arm=a,
                menu_choice=win,
                path=rec["path"],
                N=n,
                K=k,
                top_K_nats=top,
                max_singleton_nats=max(cost),
                nominal_budget=k * EPS,
                actual_budget_residual=top - k * EPS,
                objective=cross_entropy(m[a], g),
                reported_gap_bound=rec["gap_bound"],
                primary_valued_gain_nats=valued(m["allocator"], m["menu"], g),
                subtraction_of_large_objectives_nats=rec[
                    "menu_minus_allocator_objective_nats"
                ],
                max_case_reconstruction_error=float(np.max(abs(cost - archive[a]))),
                joint_identical=np.array_equal(j["menu"], j["allocator"]),
                identical=int((m["menu"] == m["allocator"]).sum()),
                materially_changed=int((abs(m["menu"] - m["allocator"]) > 1e-12).sum()),
            ),
            3e-11,
        )
        assert (
            json.loads(row["work"]) == rec["work"]
            and json.loads(row["certificate"]) == rec["certificate"]
        )
        assert abs(
            Decimal(row["primary_valued_gain_decimal_nats"]) - precise
        ) < Decimal("1e-35") and abs(
            Decimal(row["menu_winning_margin_decimal_nats"]) - margin
        ) < Decimal("1e-35")
        assert margin >= -Decimal("1e-12")


def classes(audit, y, q, g):
    all_ = np.ones(len(y), bool)
    known = y >= 0
    diff = q != g
    return dict(
        all_intended=all_,
        all_known=known,
        all_missing=~known,
        all_busy=y == 1,
        all_quiet=y == 0,
        audit_intended=audit,
        audit_valid=audit & known,
        audit_missing=audit & ~known,
        audit_busy=audit & (y == 1),
        audit_quiet=audit & (y == 0),
        non_audit_valid=~audit & known,
        all_moved=diff,
        all_unchanged=~diff,
        audit_moved=audit & diff,
        audit_moved_known=audit & diff & known,
        audit_moved_missing=audit & diff & ~known,
        audit_unchanged_known=audit & ~diff & known,
        audit_unchanged_missing=audit & ~diff & ~known,
    )


def envelopes(name, site, assessment, combined):
    base = HERE / name
    stats = Counter()
    card_summary = {}
    with ExitStack() as stack:
        rr = {
            key: r20.table_reader(stack, base, key + ".csv.gz")
            for key in (
                "same_set_budgets",
                "exposure",
                "size_envelopes",
                "missing_cardinality",
            )
        }
        for clock in CLOCKS:
            subsets = []
            for t, block in enumerate(assessment[WARM:], WARM):
                joint, ms = combined["permanent", clock][t]
                q = ms["bank"]
                g = ms["domain_direct"]
                y = block.y[:, 0]
                p = ms["allocator"]
                menu = ms["menu"]
                n = len(y)
                k = max(1, n // 10)
                st = [d.isoformat() for d in block.dates]
                keys = v.datekeys(site.peers, st)
                audit = np.asarray([day(site, d) for d in block.dates])
                s = classes(audit, y, q, g)
                masks = dict(s)
                for a in ALL_ARMS:
                    for design in prev.DESIGNS:
                        sk = v.plan(design, joint[a], ms[a], st, keys)[0] >= 0
                        assert sk.sum() == n // 10
                        masks[f"schedule/{design}/{a}"] = sk
                for a, b in (NEW, (NEW[0], "bank"), (NEW[1], "bank")):
                    for design in prev.DESIGNS:
                        x, z = (masks[f"schedule/{design}/{item}"] for item in (a, b))
                        for what, mask in [
                            ("union", x | z),
                            ("intersection", x & z),
                            ("first_only", x & ~z),
                            ("second_only", z & ~x),
                        ]:
                            masks[f"{what}/{design}/{a}_vs_{b}"] = mask
                dpm = old.stable_excess(p, menu)
                raw = old.stable_excess(q, g)
                chg = menu != p
                for a in NEW:
                    hdr = dict(
                        site=name,
                        clock=clock,
                        block=t,
                        month=st[0][:7],
                        arm=a,
                        N=n,
                        K_protection=k,
                        K_shifts=n // 10,
                    )
                    f = ms[a]
                    order, _ = old.risk_order(q, f, st, keys)
                    d = old.stable_excess(q, f)
                    worst = d.max(axis=1)
                    sortedcost = sorted(worst, reverse=True)
                    top = np.zeros(n, bool)
                    top[order[:k]] = True
                    for j in range(n + 1):
                        row = next(rr["size_envelopes"])
                        high = fsum(sortedcost[:j])
                        low = fsum(sortedcost[n - j :])
                        number_fields(
                            row,
                            hdr
                            | dict(
                                m=j,
                                smallest_fixed_set_worst_nats=low,
                                largest_fixed_set_worst_nats=high,
                                worst_mean=high / j if j else None,
                                allowance_nats=j * EPS,
                                guarantee_from_size=j >= k,
                            ),
                            2e-10,
                        )
                        stats["sharp_size_envelopes"] += 1
                    targets = masks | dict(top_K_worst_emitted=top)
                    seen = set()
                    for _ in targets:
                        row = next(rr["same_set_budgets"])
                        label = row["subset"]
                        assert label not in seen
                        seen.add(label)
                        z = old.fixed_set_stats(
                            y, targets[label], d, worst, sortedcost, k, "subset_common"
                        )
                        number_fields(row, hdr | z, 4e-10)
                        stats["sharp_fixed_set_bounds"] += 1
                    for label, select in s.items():
                        row = next(rr["exposure"])
                        assert row["subset"] == label
                        known = select & (y >= 0)
                        ix = np.flatnonzero(known)
                        bad = select & (y < 0)
                        moved = select & (g != q)
                        raw_gain = -fsum(raw[ix, y[ix]])
                        own = -fsum(d[ix, y[ix]])
                        primary = fsum(dpm[ix, y[ix]])
                        count = int(known.sum())
                        z = dict(
                            n=int(select.sum()),
                            known=count,
                            busy=int((select & (y == 1)).sum()),
                            quiet=int((select & (y == 0)).sum()),
                            q_equals_g=int((select & (q == g)).sum()),
                            growth_up=int((select & (g > q)).sum()),
                            growth_down=int((select & (g < q)).sum()),
                            full_growth=int((moved & (f == g)).sum()),
                            partial_growth=int((moved & (f != g) & (f != q)).sum()),
                            zero_growth=int((moved & (f == q)).sum()),
                            allocator_menu_changed=int((select & chg).sum()),
                            allocator_menu_materially_changed=int(
                                (select & (abs(p - menu) > 1e-12)).sum()
                            ),
                            raw_gain_vs_bank_nats=raw_gain if count else None,
                            issued_gain_vs_bank_nats=own if count else None,
                            primary_measured_gain_nats=primary if count else None,
                            primary_additive_gain_nats=primary,
                            primary_full_lower_nats=fsum(
                                [primary, *dpm[bad].min(axis=1)]
                            ),
                            primary_full_upper_nats=fsum(
                                [primary, *dpm[bad].max(axis=1)]
                            ),
                            own_worst_excess_nats=fsum(worst[select]),
                            raw_worst_excess_nats=fsum(raw[select].max(axis=1)),
                            candidate_valued_gain_vs_bank_nats=-valued(
                                q[select], f[select], g[select]
                            ),
                        )
                        number_fields(row, hdr | z, 7e-10)
                        stats["priced_exposure_strata"] += 1
                subsets.append((y, audit, q != g, chg, dpm, st))
            y, audit, mov, chg, dm = (
                np.concatenate([item[j] for item in subsets], axis=0) for j in range(5)
            )
            stamps = list(itertools.chain.from_iterable(item[5] for item in subsets))
            unknown = audit & (y < 0)
            valid = np.flatnonzero(audit & (y >= 0))
            observed = fsum(dm[valid, y[valid]])
            control = fsum([observed, *dm[unknown, 0]])
            masks = {"all_missing_audit": unknown}
            if name == "broadway_2019":
                masks["original_moved_missing_audit"] = unknown & mov
                assert int((unknown & mov).sum()) == 455
            for label, mask in masks.items():
                increments = sorted(dm[mask, 1] - dm[mask, 0])
                n = len(increments)
                for j in range(n + 1):
                    row = next(rr["missing_cardinality"])
                    number_fields(
                        row,
                        dict(
                            clock=clock,
                            subset=label,
                            unknown_in_stratum=n,
                            other_unknown_fixed_quiet=int((unknown & ~mask).sum()),
                            exactly_busy=j,
                            measured_nats=observed if len(valid) else None,
                            all_unknown_quiet_gain_nats=control,
                            delta_changed_unknown=int((mask & chg).sum()),
                            full_audit_gain_lower_nats=fsum([control, *increments[:j]]),
                            full_audit_gain_upper_nats=fsum(
                                [control, *increments[n - j :]]
                            ),
                        ),
                        2e-10,
                    )
                    stats["sharp_exact_busy_count_ranges"] += 1
                card_summary[clock + "/" + label] = dict(
                    unknown=n,
                    changed_unknown=int((mask & chg).sum()),
                    changed_total=int(chg.sum()),
                    changed_measured_held=int(chg[valid].sum()),
                    first_changed_unknown=next(
                        (
                            stamp
                            for stamp, yes in zip(stamps, mask & chg, strict=True)
                            if yes
                        ),
                        None,
                    ),
                    sorted_stamp_sha256=hashlib.sha256(
                        (
                            "\n".join(
                                stamp
                                for stamp, ok in zip(stamps, mask, strict=True)
                                if ok
                            )
                            + "\n"
                        ).encode()
                    ).hexdigest(),
                    measured_gain=observed,
                    unrestricted_lower=fsum(
                        [control, *[x for x in increments if x < 0]]
                    ),
                    unrestricted_upper=fsum(
                        [control, *[x for x in increments if x > 0]]
                    ),
                )
        assert all(next(rd, None) is None for rd in rr.values())
    return dict(counts=stats, missing=card_summary)


def custody(name, site, native, assessment, results, clean):
    d = HERE / name
    prior = PRIOR / name
    rec = read(d / "allocation_receipt.json")
    hashes = lambda b, fn: digest(b / fn)
    check_values(
        rec,
        site=name,
        status="passed",
        issues=96,
        arm_issues=192,
        native_panel_sha256=hashes(native, "panels.csv.gz"),
        transformed_sha256=hashes(prior, "transformed.csv.gz"),
        native_receipt_sha256=hashes(native, "execution_receipt.json"),
        prior_transform_receipt_sha256=hashes(prior, "transform_receipt.json"),
        prior_transform_issues_sha256=hashes(prior, "transform_issues.jsonl.gz"),
        native_commitments_sha256=hashes(native, "commitments.jsonl.gz"),
        implementation_lock_sha256=digest(HERE / "implementation_lock.json"),
        protocol_lock_sha256=digest(HERE / "protocol_lock.json"),
    )
    old.check_file_map(d, rec["sha256"])
    assert datetime.fromisoformat(
        read(prior / "transform_receipt.json")["finished_utc"]
    ) < datetime.fromisoformat(rec["started_utc"])
    allowed = {"issue_inputs.csv.gz", "forecast_signatures.json"}
    bound = old.isolation(
        read(d / "allocation_boundary.json"), name, "allocator_issue", allowed
    )
    inc = read(d / "incremental_costs.json")
    full = read(d / "allocation_costs.json")
    nativecost = read(native / "standalone_costs.json")
    pricing = old.isolation(inc["boundary"], name, "allocator_price", allowed)
    assert not any(
        "oracle" in path or path.endswith("/assess.py")
        for path in bound["inputs"] + pricing["inputs"]
    )
    assert inc["allocation_receipt_sha256"] == digest(d / "allocation_receipt.json")
    check_values(
        full,
        site=name,
        native_cost_sha256=digest(native / "standalone_costs.json"),
        prior_protected_cost_sha256=digest(prior / "transform_costs.json"),
        incremental_cost_sha256=digest(d / "incremental_costs.json"),
    )
    checks = Counter()
    for c in CLOCKS:
        z = nativecost["clocks"][c]["domain_direct"]
        for a in NEW:
            for ph, bs in [("warm", assessment[:WARM]), ("scored", assessment[WARM:])]:
                measured = inc["clocks"][c][a][ph]
                s = sum(len(b.y) for b in bs)
                check_values(measured, issues=len(bs), rows=s)
                for col, grp in [
                    ("wall_ns", "median_us_per_hour"),
                    ("cpu_ns", "median_cpu_us_per_hour"),
                ]:
                    assert len(measured[col]) == 3 and min(measured[col]) > 0
                    assert math.isclose(
                        measured[grp],
                        statistics.median(measured[col]) / (1000 * s),
                        rel_tol=3e-16,
                    )
                assert measured["peak_traced_bytes"] > 0
                checks["phase_clock_arm_prices"] += 1
            i = inc["clocks"][c][a]["scored"]
            f = full["clocks"][c][a]
            check_values(
                f,
                incremental_us_per_hour=i["median_us_per_hour"],
                incremental_cpu_us_per_hour=i["median_cpu_us_per_hour"],
                native_standalone_issue_us_per_hour=z[
                    "median_scored_issue_us_per_hour"
                ],
                component_sum_issue_us_per_hour=z["median_scored_issue_us_per_hour"]
                + i["median_us_per_hour"],
                native_release_us_per_hour=z["median_scored_release_us_per_hour"],
                incremental_peak_traced_bytes=i["peak_traced_bytes"],
                native_traced_peak_bytes=z["trace"]["total_traced_bytes"],
                peak_traced_sum_upper_estimate_bytes=z["trace"]["total_traced_bytes"]
                + i["peak_traced_bytes"],
                persistent_transform_state_bytes=0,
            )
    original_log = read(PRIOR / "verification.json")["sites"][name]["custody"]
    assert (
        original_log["transform_receipt_sha256"]
        == rec["prior_transform_receipt_sha256"]
        and original_log["native_receipt_sha256"] == rec["native_receipt_sha256"]
    )
    data = dict(
        counts=checks,
        issuer=bound,
        pricing=pricing,
        allocation_sha256=digest(d / "allocation_receipt.json"),
        original_r26_sha256=digest(PRIOR / "verification.json"),
        price_sha256=digest(d / "allocation_costs.json"),
        results_sha256=digest(d / "results.json"),
    )
    if clean:
        rep = read(d / "reproduction.json")
        files = {"results.json", *rec["sha256"], *results["artifacts"]}
        assert (
            rep["verified"]
            and rep["site"] == name
            and set(rep["sha256"]) == files
            and rep["byte_identical_files"] == old.check_file_map(d, rep["sha256"])
        )
        data.update(
            reproduction_sha256=digest(d / "reproduction.json"), clean_files=len(files)
        )
    return data


def fixture_custody():
    path = HERE / "independent_fixture_lock.json"
    assert (
        digest(path)
        == "98634f64ad35f3732587cd8301cc483ae681fc07df6c78d860987964f6a77cfb"
    )
    f = read(path)
    assert f["solver_sha256"] == digest(HERE / "verify_optimum.py")
    result = fixtures()
    for key, r in result.items():
        assert (
            r["k"] == f["observations"][key]["k"]
            and r["n"] == f["observations"][key]["n"]
        )
        assert abs(r["gain"] - f["observations"][key]["gain"]) < 1e-9
    return dict(lock_sha256=digest(path), fixtures=result)


def verify_site(name):
    site, assess, proof, source_path, native = source(name)
    v.configure(site)
    combined, issued = forecast_trace(name, site, assess, native)
    prices = field_outcomes(name, site, HERE / name, assess, combined)
    exposure = envelopes(name, site, assess, combined)
    from types import FunctionType

    # Reuse only the independent export auditor with this round's report path and arm catalogue.
    normalized = FunctionType(
        old.reported_bounds.__code__,
        old.reported_bounds.__globals__ | dict(HERE=HERE, ALL_ARMS=ALL_ARMS),
    )
    export_bounds = normalized(name, site, assess, combined)
    return dict(
        source=proof,
        issuance=issued,
        scored=prices,
        protection=exposure,
        independent_export_bounds=export_bounds,
        custody=custody(
            name, site, native, assess, read(HERE / name / "results.json"), True
        ),
    )


def verify():
    from concurrent.futures import ProcessPoolExecutor

    fx = fixture_custody()
    with ProcessPoolExecutor(max_workers=3) as pool:
        r = dict(zip(COHORTS, pool.map(verify_site, COHORTS), strict=True))
    locks = {}
    for n in (
        "protocol_lock.json",
        "source/source_lock.json",
        "source/implementation_lock.json",
        "implementation_lock.json",
        "outcomes_lock.json",
        "../prototype/model_lock.json",
    ):
        doc = read(HERE / n)
        base = ROOT
        if all(k.startswith("round_") for k in doc["sha256"]):
            base = HERE.parents[1]
        old.check_file_map(base, doc["sha256"])
        locks[n] = digest(HERE / n)
    index = read(HERE / "reproduction.json")
    assert index["verified"] and set(index["sites"]) == set(r)
    for name, site in r.items():
        rr = index["sites"][name]
        assert (
            rr["receipt_sha256"] == site["custody"]["reproduction_sha256"]
            and rr["byte_identical_artifacts"] == site["custody"]["clean_files"]
        )
        assert set(rr["separately_rebuilt_exports"]) == {
            "policy_scores.csv.gz",
            "paired_gains.csv.gz",
            "primary_by_period.csv",
            "shift_comparisons.csv.gz",
            "absolute_class_bounds.csv.gz",
            "budget_totals.csv.gz",
        }
        old.check_file_map(HERE / name, rr["separately_rebuilt_exports"])
    return dict(
        verified=True,
        verifier_sha256=digest(__file__),
        independent_solver_sha256=digest(HERE / "verify_optimum.py"),
        fixture=fx,
        site_seals=locks,
        r26_verification_sha256=digest(PRIOR / "verification.json"),
        reproduction_sha256=digest(HERE / "reproduction.json"),
        sites=r,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--fixtures",
        action="store_true",
        help="Check fabricated panels without opening any physical history.",
    )
    p.add_argument(
        "--output", type=Path, help="Write the verification JSON at this path."
    )
    args = p.parse_args()
    doc = (
        json.dumps(
            fixture_custody() if args.fixtures else verify(),
            sort_keys=True,
            indent=2,
            allow_nan=False,
        )
        + "\n"
    )
    if args.output:
        args.output.write_text(doc)
    else:
        print(doc, end="")
