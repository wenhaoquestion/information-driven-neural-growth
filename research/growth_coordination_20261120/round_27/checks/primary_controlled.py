"""Verify native Round 27 controlled offers, their feasible labels and the original tie claim."""

from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
import csv
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
R27 = HERE.parent / "prototype" / "results"
ROOT = HERE.parents[1]
fn = ROOT / "round_26" / "checks" / "primary_controlled.py"
spec = importlib.util.spec_from_file_location("r26_price_reader", fn)
prev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
R25, R26 = prev.R25, prev.R26
SEEDS, STRATA, PHASE = prev.SEEDS, prev.STRATA, prev.PHASE
NATIVE, OLDER = prev.NATIVES, list(prev.MODES)
ARMS = NATIVE + OLDER + ["menu", "allocator", "oracle"]
SCALE = prev.SCALE
K = 6
QL = 1 << 40


def read(path):
    return json.loads(path.read_bytes())


def sha_array(a):
    return hashlib.sha256(np.ascontiguousarray(a).view("u1")).hexdigest()


def stamp(tag, t, *a):
    h = hashlib.sha256(
        tag.encode("ascii") + b"\0" + int(t).to_bytes(4, "little", signed=True)
    )
    for v in a:
        h.update(np.ascontiguousarray(v).tobytes())
    return h.digest()


def certify(q, g):
    """Compute an integer lower bound on sum(v) and an upper bound on K max(v)."""
    bank, grown = prev.as_int(q), prev.as_int(g)
    out = []
    for qb, gb in zip(bank, grown, strict=True):
        if np.array_equal(qb, gb):
            out.append(("neutral", 0.0, 0))
            continue
        a = np.where(gb > qb, SCALE - qb, qb)
        b = np.where(gb > qb, SCALE - gb, gb)
        # v = positive_part((20a - 21b)/(21 - 20a)), in exact original dyadics.
        vs = [
            (max(0, 20 * int(x) - 21 * int(y)), 21 * SCALE - 20 * int(x))
            for x, y in zip(a, b, strict=True)
        ]
        nonzero = sum(n > 0 for n, d in vs)
        if not nonzero:
            out.append(("full", 0.0, 0))
            continue
        lb = sum(n * QL // d for n, d in vs) - K * max(
            (n * QL + d - 1) // d for n, d in vs
        )
        if lb >= 0:
            out.append(("equal_cap", lb / QL, nonzero))
            continue
        slopes = [Fraction(n, d) for n, d in vs]
        exact = sum(slopes) - K * max(slopes)
        assert exact >= 0, ("casewise not certified", exact)
        out.append(("equal_cap", float(exact), nonzero))
    return out


def joint(q, base, p):
    j = base.copy()
    change = p != q
    j[change, 0] = j[change, 2] = 0.5 * (1 - p[change])
    j[change, 1] = j[change, 3] = 0.5 * p[change]
    return j


def recover(q, qj, p, e0, e1, hashes):
    """Recover original probabilities, with both label prices resolving inverse-rounding ties."""
    p = p.copy()
    for t in range(len(q)):

        def check():
            return (
                stamp("forecast", t, joint(q[t], qj[t], p[t]), p[t])
                == hashes[t].tobytes()
            )

        if check():
            continue
        p[t] = q[t] + q[t] * np.expm1(-e1[t])
        if check():
            continue
        vals = [p[t]]
        low = high = p[t]
        for _ in range(4):
            low = np.nextafter(low, 0.0)
            high = np.nextafter(high, 1.0)
            vals.extend((low, high))
        vals = np.stack(vals)
        lo, hi = prev.endpoints(q[t], vals)
        dist = np.maximum(abs(lo - e0[t]), abs(hi - e1[t]))
        p[t] = np.take_along_axis(vals, dist.argmin(axis=0)[None, :], axis=0)[0]
        assert check(), ("unrecovered native forecast", t)
    z, o = prev.endpoints(q, p)
    assert max(float(np.max(abs(z - e0))), float(np.max(abs(o - e1)))) < 3e-14
    return p


def representation(q, g, p):
    """Bound CE regret from roundoff on the certified real-valued optimum."""
    base, target, served = map(prev.as_int, (q, g, p))
    diff, mass = prev.ratio_parts(base, target)
    limited = diff > mass // 21
    assert np.array_equal(served[~limited], target[~limited])
    actual = np.abs(served - base)
    assert np.all(actual[limited] <= mass[limited] // 21)
    rem = np.zeros_like(actual)
    rem[limited] = mass[limited] - 21 * actual[limited]
    distance = rem.astype(float) / (21 * SCALE)
    # The absolute CE gradient is at most 1/min(p,1-p) along the short segment.
    upper = (distance / (np.minimum(p, 1 - p) - distance)).sum(axis=1)
    return dict(
        scored_nonneutral=int((q[24:] != g[24:]).sum()),
        scored_cap_strictly_interior_due_to_rounding=int((rem[24:] != 0).sum()),
        max_probability_roundoff=float(distance.max()),
        max_issue_valuation_regret_upper=float(upper.max()),
    )


def strict_preference(g, c, s):
    """Sign of CE_g(subset)-CE_g(casewise), relative to emitted binary64 values."""
    if np.array_equal(c, s):
        return "identical", 0.0, "equal_vectors"
    z, o = prev.endpoints(c, s)
    gain = math.fsum((1 - g) * z + g * o)
    G = prev.as_int(g).tolist()
    C = prev.as_int(c).tolist()
    S = prev.as_int(s).tolist()

    def tangent(p0, p1):
        # CE(p1)-CE(p0) >= CE'(p0)(p1-p0). Each dyadic term is rounded downward.
        return sum(
            (a - b) * (v - a) * QL // (a * (SCALE - a))
            for v, a, b in zip(G, p0, p1, strict=True)
        )

    if tangent(C, S) > 0:
        assert gain > 0
        return "case_strict", gain, "positive_rational_tangent"
    if tangent(S, C) > 0:
        assert gain < 0
        return "subset_strict", gain, "positive_rational_tangent"

    # Decimal log ratios avoid the subtraction of two ~40-nat objectives.
    # Bound each rounded division and correctly rounded logarithm on this interior data.
    with localcontext() as ctx:
        ctx.prec = 80
        D = Decimal.from_float
        terms = []
        for gt, ct, st in zip(g, c, s, strict=True):
            if ct == st:
                continue
            G, C, S = map(D, map(float, (gt, ct, st)))
            terms.append((1 - G) * ((1 - C) / (1 - S)).ln() + G * (C / S).ln())
        result = sum(terms)
        assert abs(result) > Decimal("1e-70"), ("unresolved objective ordering", result)
        return (
            ("case_strict" if result > 0 else "subset_strict"),
            float(result),
            "decimal_log_interval",
        )


def log_ratio_bounds(a, b):
    """Enclose log(a/b) for these integer adverse masses using the positive atanh series."""
    move = a != b
    if not move.all():
        low = np.zeros(a.shape)
        high = np.zeros(a.shape)
        if move.any():
            low[move], high[move] = log_ratio_bounds(a[move], b[move])
        return low, high

    def down(x):
        return np.nextafter(x, -np.inf)

    def up(x):
        return np.nextafter(x, np.inf)

    n = a - b
    den = a + b
    assert (n >= 0).all() and (den > 0).all()
    lo = np.maximum(0.0, down(down(n.astype(float)) / up(den.astype(float))))
    hi = up(up(n.astype(float)) / down(den.astype(float)))
    assert np.max(hi) < 0.75
    zl = np.maximum(0.0, down(lo * lo))
    zh = up(hi * hi)
    pl = lo
    ph = hi
    low = np.zeros_like(lo)
    high = np.zeros_like(hi)
    for k in range(1, 100, 2):
        low = down(low + down(pl / k))
        high = up(high + up(ph / k))
        pl = np.maximum(0.0, down(pl * zl))
        ph = up(ph * zh)
    # After degree 99, the remaining unscaled series is at most z^101/[101(1-z²)].
    upper = up(2 * up(high + up(ph / down(101 * down(1 - zh)))))
    return np.where(n, np.maximum(0, down(2 * low)), 0), np.where(n, upper, 0)


def oracle_upper(q, g, p, theta, lambdas):
    """Bound further possible true-law improvement on the whole issue at each served oracle."""
    bank, target, served, truth = map(prev.as_int, (q, g, p, theta))

    def up(x):
        return np.nextafter(x, np.inf)

    def down(x):
        return np.nextafter(x, -np.inf)

    upward = target > bank
    a = np.where(upward, SCALE - bank, bank)
    b = np.where(upward, SCALE - target, target)
    h = np.where(upward, SCALE - served, served)
    _, d = log_ratio_bounds(a, b)
    cl, ch = log_ratio_bounds(a, h)
    num = np.where(upward, truth - served, served - truth)
    den = SCALE - h
    absn = np.abs(num).astype(float)
    abslo = np.maximum(0.0, down(down(absn) / up(den.astype(float))))
    abshi = up(up(absn) / down(den.astype(float)))
    vl = np.where(num >= 0, abslo, -abshi)
    vh = np.where(num >= 0, abshi, -abslo)
    # Convexity bounds the improvement by max v.(x-c), x in [0,d], topK(x)<=K*epsilon.
    # For *any* lambda>=0, relax its budget. At a level t of x, eligible rows have d>=t.
    # Maximum level value is max(sum (v-lambda)+, sum v+ - K*lambda, 0).
    # Using upper endpoints in that relaxation preserves an upper bound.
    order = np.argsort(d, axis=1)
    ds = np.take_along_axis(d, order, axis=1)
    vv = np.maximum(0.0, np.take_along_axis(vh, order, axis=1))
    lam = np.asarray(lambdas, dtype=float)[:, None]
    assert np.all(np.isfinite(lam) & (lam >= 0))

    def prefix_hi(x):
        # Each nonnegative sequential sum here uses at most 64 binary64 additions.
        return up(
            np.cumsum(x[:, ::-1], axis=1)[:, ::-1] * (1 + 128 * np.finfo(float).eps)
        )

    v_sum = prefix_hi(vv)
    excess_sum = prefix_hi(np.maximum(0.0, up(vv - lam)))
    level = np.maximum(excess_sum, up(v_sum - down(K * lam)))
    width = up(ds - np.pad(ds[:, :-1], ((0, 0), (1, 0))))
    integral = prefix_hi(up(level * width))[:, 0]
    prod = down(vl * np.where(vl >= 0.0, cl, ch))
    base = down(
        prod.sum(axis=1) - up(128 * np.finfo(float).eps * np.abs(prod).sum(axis=1))
    )
    _, ebound = log_ratio_bounds(np.array([21]), np.array([20]))
    result = up(up(up(up(lam[:, 0] * K) * ebound[0]) + integral) - base)
    return np.maximum(0.0, result)


def objective_round_status(g, c, s):
    def objective(p):
        return math.fsum(-g * np.log(p) - (1 - g) * np.log1p(-p))

    a, b = objective(c), objective(s)
    return "rounded_tie" if a == b else ("case" if a < b else "subset")


def resources():
    runtime = read(R27 / "issue_runtime.json")
    assert runtime["issuance_sha256"] == prev.sha(R27 / "issuance.json")
    old = {}
    with (R25 / "seed_resources.csv").open() as f:
        for row in csv.DictReader(f):
            if row["policy"] == "domain_direct":
                old[row["law"], int(row["delay"]), int(row["seed"])] = int(
                    row["standalone_call_ns"]
                )
    costs = {}
    for stem in STRATA:
        law, ds = stem.split("_d")
        delay = int(ds)
        streams = [
            r for r in runtime["streams"] if r["law"] == law and r["delay"] == delay
        ]
        assert len(streams) == 24
        rec = {}
        for mode in ("menu", "allocator", "prior_reconstruction"):
            warm = tot = cpu = 0
            for r in streams:
                p = r["policies"][mode]
                warm += sum(p["issue_time_ns"][:24])
                tot += sum(p["issue_time_ns"][24:])
                cpu += sum(p["cpu_time_ns"][24:])
            stack = sum(old[law, delay, s] for s in SEEDS)
            rec[mode] = dict(
                warm_incremental_ns=warm,
                scored_incremental_ns=tot,
                scored_cpu_ns=cpu,
                scored_incremental_ns_per_intended_hour=tot / (24 * 192 * 64),
                underlying_full_bank_and_growth_ns=stack
                if mode != "prior_reconstruction"
                else None,
                full_standalone_ns=stack + warm + tot
                if mode != "prior_reconstruction"
                else None,
            )
        costs[stem] = rec
    return costs


def compact_summary(rows):
    out = {}
    for phase in PHASE:
        rs = [r["phases"][phase] for r in rows]
        n = sum(s["n"] for s in rs)

        def diffs(a, b):
            return {
                m: prev.interval([s["scores"][a][j] - s["scores"][b][j] for s in rs], n)
                for j, m in enumerate(prev.SCORE)
            }

        sc = {c: diffs(c, "allocator") for c in ARMS}
        bank = sc["bank"]["loss"]["mean"]
        raw = bank - sc["domain_direct"]["loss"]["mean"]
        out[phase] = dict(
            n=n,
            quiet=sum(s["quiet"] for s in rs),
            busy=sum(s["busy"] for s in rs),
            other_minus_allocator=sc,
            bank_minus_oracle=diffs("bank", "oracle"),
            mean_growth_retained=bank / raw if raw else None,
            mean_native_bank_advantage=raw,
            mean_extra_fraction=sc["menu"]["loss"]["mean"] / raw if raw else None,
        )
    return out


def counts(certs, pref, rd, choice, path, mask):
    r = Counter()
    for t in mask:
        c, v, n = certs[t]
        r["certificate_" + c] += 1
        r["real_cost_" + pref[t]] += 1
        r["ordinary_binary64_" + rd[t]] += 1
        r["native_menu_" + choice[t]] += 1
        r["native_allocator_" + path[t]] += 1
        r["strict_objectives_rounded_equal"] += int(
            pref[t] != "identical" and rd[t] == "rounded_tie"
        )
    return dict(r)


def tape(path, names):
    with np.load(path, allow_pickle=False) as z:
        return {k: z[k] for k in names}


def original(stem, prior_meta, meta, oracle_spec):
    opath = R25 / (stem + ".npz")
    oldpath = R26 / prior_meta["file"]
    path = R27 / meta["file"]
    assert (
        prev.sha(opath)
        == prior_meta["source_file_sha256"]
        == meta["source_file_sha256"]
    )
    assert prev.sha(oldpath) == meta["prior_file_sha256"] == prior_meta["sha256"]
    assert prev.sha(path) == meta["sha256"]
    old = tape(
        oldpath,
        [
            "effective_weights",
            "excess_zero",
            "excess_one",
            "forecast_hash",
            "source_hash",
        ],
    )
    names = [
        "source_hash",
        "prior_hash",
        "forecast_hash",
        "detail_hash",
        "schedule_mask",
        "schedule_hash",
        "excess_zero",
        "excess_one",
        "worst_order",
        "menu_choice",
        "path",
        "certificate_json",
        "work_json",
        "objective",
        "gap_bound",
    ]
    new = tape(path, names)
    for k, v in new.items():
        assert sha_array(v) == meta["array_sha256"][k]
    assert np.array_equal(old["forecast_hash"], new["prior_hash"])
    assert np.array_equal(old["source_hash"], new["source_hash"])
    oracle_path = R27 / oracle_spec["file"]
    assert prev.sha(oracle_path) == oracle_spec["sha256"]
    oracle = tape(
        oracle_path,
        [
            "forecast_hash",
            "excess_zero",
            "excess_one",
            "gap_bound",
            "objective",
            "path",
            "certificate_json",
        ],
    )
    for k, v in oracle.items():
        assert sha_array(v) == oracle_spec["array_sha256"][k]
    oracle = {k: v[:, 0] for k, v in oracle.items()}
    rows = []
    with np.load(opath, allow_pickle=False) as z:
        for i, seed in enumerate(SEEDS):

            def get(name):
                return z[f"seed_{seed}_{name}"]

            raw = get("a_probabilities")
            bank = NATIVE.index("bank")
            grow = NATIVE.index("domain_direct")
            q, g = raw[[bank, grow]]
            qj = get("probabilities")[bank]
            oh = get("forecast_hash")[[bank, grow]]
            assert np.array_equal(oh, old["source_hash"][i])
            cert = certify(q, g)
            oi = []
            for j, arm in enumerate(OLDER):
                w = old["effective_weights"][i, j]
                p = np.where(w == 1, g, q + w * (g - q))
                oi.append(
                    recover(
                        q,
                        qj,
                        p,
                        old["excess_zero"][i, j],
                        old["excess_one"][i, j],
                        old["forecast_hash"][i, j],
                    )
                )
            case, subset = oi[1], oi[3]
            com = [strict_preference(g[t], case[t], subset[t]) for t in range(216)]
            pref = [d[0] for d in com]
            rd = [objective_round_status(g[t], case[t], subset[t]) for t in range(216)]
            choice = new["menu_choice"][i, 0].tolist()
            pathcodes = new["path"][i, 1].tolist()
            guesses = [
                np.where((np.array(choice) == "casewise")[:, None], case, subset),
                case,
            ]
            received = []
            for j, arm in enumerate(("menu", "allocator")):
                e0, e1 = new["excess_zero"][i, j], new["excess_one"][i, j]
                p = recover(q, qj, guesses[j], e0, e1, new["forecast_hash"][i, j])
                assert np.array_equal(p, guesses[j]), (
                    "nonidentical issued probabilities",
                    stem,
                    seed,
                    arm,
                )
                prev.exact_caps(q, p, "common_subset")
                self_objective = -(g * np.log(p) + (1 - g) * np.log1p(-p)).sum(axis=1)
                assert np.max(np.abs(self_objective - new["objective"][i, j])) < 2e-12
                for t in range(216):
                    ranked = np.argsort(-p[t], kind="stable")[:K]
                    bitmask = sum(1 << int(v) for v in ranked)
                    assert int(new["schedule_mask"][i, 4 + j, t]) == bitmask
                    mask = np.array([bitmask], dtype="<u8")
                    assert (
                        stamp("schedule", t, mask)
                        == new["schedule_hash"][i, j, t].tobytes()
                    )
                    joined = (
                        new["certificate_json"][i, j, t]
                        + "\0"
                        + new["work_json"][i, j, t]
                    ).encode()
                    pieces = [
                        e0[t],
                        e1[t],
                        np.maximum(e0[t], e1[t]),
                        new["worst_order"][i, j, t].astype("u1"),
                        mask,
                        np.frombuffer(joined, "u1"),
                    ]
                    assert (
                        stamp("allocation", t, *pieces)
                        == new["detail_hash"][i, j, t].tobytes()
                    )
                received.append(p)
            menu, alloc = received
            assert np.array_equal(menu, alloc), (
                "native menu and allocator differed",
                stem,
                seed,
            )
            for t in range(216):
                if pref[t] == "identical":
                    assert choice[t] == "casewise"
                elif (
                    "casewise" if pref[t] == "case_strict" else "common_subset"
                ) != choice[t]:
                    assert rd[t] == "rounded_tie" and abs(com[t][1]) < 1e-12
            e0, e1 = oracle["excess_zero"][i], oracle["excess_one"][i]
            oracle_p = recover(q, qj, case, e0, e1, oracle["forecast_hash"][i])
            prev.exact_caps(q, oracle_p, "common_subset")
            assert np.all(oracle_p >= np.minimum(q, g)) and np.all(
                oracle_p <= np.maximum(q, g)
            )
            held = get("assessment_mask") & get("native_valid")[:, :, 0]
            theta = get("true_a")
            y = get("labels")[:, :, 0].astype(bool)

            def known(p):
                return -(theta * np.log(p) + (1 - theta) * np.log1p(-p)).sum(axis=1)

            oracle_loss = known(oracle_p)
            assert np.max(np.abs(oracle_loss - oracle["objective"][i])) < 2e-12
            for feasible in (q, *oi, menu, alloc):
                assert np.all(
                    oracle_loss - known(feasible) <= oracle["gap_bound"][i] + 2e-12
                )
            all_intended_oracle_gain = known(alloc) - oracle_loss
            multipliers = [
                json.loads(x)["dual_lambda"] for x in oracle["certificate_json"][i]
            ]
            audit_oracle_gap = oracle_upper(q, g, oracle_p, theta, multipliers)
            scored = prev.price(
                np.stack([*raw, *oi, menu, alloc, oracle_p]), y, theta, held
            )
            phases = {}
            for tag, (lo, hi) in PHASE.items():
                totals = scored[:, lo:hi].sum(axis=1)
                phases[tag] = dict(
                    n=int(held[lo:hi].sum()),
                    quiet=int((held[lo:hi] & ~y[lo:hi]).sum()),
                    busy=int((held[lo:hi] & y[lo:hi]).sum()),
                    all_intended_expected_allocator_minus_oracle=float(
                        all_intended_oracle_gain[lo:hi].sum()
                    ),
                    scores=dict(zip(ARMS, totals.tolist(), strict=True)),
                )
            r = range(24, 216)
            mismatch = [
                t for t in r if pref[t] != "identical" and rd[t] == "rounded_tie"
            ]
            rows.append(
                dict(
                    seed=seed,
                    menu_preference_proofs=dict(Counter(d[2] for d in com[24:])),
                    representation=representation(q, g, case),
                    scored=counts(cert, pref, rd, choice, pathcodes, r),
                    warm=counts(cert, pref, rd, choice, pathcodes, range(24)),
                    certified_strict_gradient_slack_lower_min=min(
                        (v for c, v, n in cert[24:] if n), default=None
                    ),
                    roundoff_ties=[[t, com[t][1], choice[t]] for t in mismatch],
                    menu_subset_min_positive_gap=min(
                        (v for _, v, _ in com[24:] if v > 0), default=None
                    ),
                    max_native_gap_bound=float(np.max(new["gap_bound"][i, 1, 24:])),
                    max_oracle_gap_bound=float(np.max(oracle["gap_bound"][i, 24:])),
                    independent_oracle_max_all_issue_optimality_bound_nats=float(
                        audit_oracle_gap.max()
                    ),
                    independent_oracle_sum_scored_optimality_bound_nats=float(
                        audit_oracle_gap[24:].sum()
                    ),
                    oracle_paths=dict(Counter(oracle["path"][i, 24:].tolist())),
                    minimum_all_intended_expected_allocator_minus_oracle=float(
                        np.min(all_intended_oracle_gain[24:])
                    ),
                    case_forecast_hash=sha_array(old["forecast_hash"][i, 1]),
                    protected_forecast_hash=sha_array(new["forecast_hash"][i]),
                    feasible_endpoint_hashes=[
                        sha_array(new[k][i]) for k in ("excess_zero", "excess_one")
                    ],
                    oracle_forecast_hash=sha_array(oracle["forecast_hash"][i]),
                    phases=phases,
                )
            )
    return rows


def main():
    old = read(R26 / "issuance.json")
    im = read(R27 / "issuance.json")
    ap = read(R27 / "assessment.json")
    assert ap["issuance_sha256"] == prev.sha(R27 / "issuance.json")
    assert im["prior_issuance_sha256"] == prev.sha(R26 / "issuance.json")
    archive = ap["oracle"]
    data = {}
    summary = {}
    cc = {}
    for stem in STRATA:
        rows = original(stem, old["stems"][stem], im["stems"][stem], archive[stem])
        data[stem] = rows
        summary[stem] = compact_summary(rows)
        cc[stem] = {
            key: dict(sum((Counter(r[key]) for r in rows), Counter()))
            for key in ("warm", "scored")
        }
        print(
            stem,
            cc[stem]["scored"],
            summary[stem]["full"]["other_minus_allocator"]["oracle"]["expected"],
            flush=True,
        )
    costs = resources()
    score_file = R27 / "seed_scores.csv.gz"
    assert prev.sha(score_file) == ap["assessed_exports"][score_file.name]
    checked = 0
    err = 0.0
    with gzip.open(score_file, "rt", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["frame"] != "held":
                continue
            stem = row["law"] + "_d" + row["delay"]
            phase = data[stem][int(row["seed"]) - SEEDS[0]]["phases"][row["window"]]
            assert (int(row["n"]), int(row["zero_n"]), int(row["one_n"])) == (
                phase["n"],
                phase["quiet"],
                phase["busy"],
            )
            cols = (
                "a_loss",
                "zero_loss",
                "one_loss",
                "expected_a_loss",
                "expected_zero_loss",
                "expected_one_loss",
            )
            err = max(
                err,
                *[
                    abs(float(row[col]) - v)
                    for col, v in zip(cols, phase["scores"][row["policy"]], strict=True)
                ],
            )
            checked += 1
    assert err < 1e-9 and checked == len(ARMS) * len(SEEDS) * len(PHASE) * len(STRATA)
    deliver = dict(
        code_sha256=prev.sha(Path(__file__)),
        r26_price_helper_sha256=prev.sha(fn),
        original_source_sha256=prev.sha(R25 / "controlled.json"),
        prior_issuance_sha256=prev.sha(R26 / "issuance.json"),
        issuance_sha256=prev.sha(R27 / "issuance.json"),
        assessment_sha256=prev.sha(R27 / "assessment.json"),
        policies=ARMS,
        score_columns=prev.SCORE,
        score_crosscheck=dict(
            rows=checked, max_abs_error=err, sha256=prev.sha(score_file)
        ),
        source_resources_sha256=prev.sha(R25 / "seed_resources.csv"),
        cost_scope="Full standalone adds one original bank and growth stack across warm, scored and terminal releases to one new protected issuing path. Prior reconstruction and the assessor-only oracle are excluded.",
        method="Integer-enclosed gradient sum verifies optimality of the mathematical casewise cap. The two original emitted vectors, both feasible outcome prices, strict menu comparison, schedule and joint/direct commitments are checked independently. Loss uses untouched original held membership.",
        counts=cc,
        summary=summary,
        per_seed=data,
        costs=costs,
    )
    (HERE / "primary_controlled.json").write_text(
        json.dumps(deliver, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
