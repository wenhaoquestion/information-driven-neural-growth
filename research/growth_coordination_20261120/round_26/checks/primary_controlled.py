"""Independently price archived binary marginals and certify their emitted risk budgets."""

import csv
import gzip
import hashlib
import json
import math
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
R25 = HERE.parents[1] / "round_25" / "prototype" / "results"
R26 = HERE.parent / "prototype" / "results"
SEEDS = list(range(92500, 92524))
STRATA = ("band_d2", "band_d1", "threshold_d2", "stationary_d2")
MODES = ("uniform", "casewise", "common_hour", "common_subset")
PHASE = dict(
    full=(24, 216),
    stable=(24, 56),
    changed=(56, 216),
    early_changed=(56, 72),
    post_early=(72, 216),
    late=(120, 216),
)
SCORE = ("loss", "quiet", "busy", "expected", "expected_quiet", "expected_busy")
E = math.log1p(1 / 20)
SCALE = 1 << 62
K = 6
R25_MANIFEST = json.loads((R25 / "controlled.json").read_bytes())
NATIVES = R25_MANIFEST["policies"]
POLICIES = list(MODES) + NATIVES
BOOK = HERE / "primary_controlled.json"


def sha(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def as_int(p):
    """Original synthetic probabilities are dyadics represented exactly on this lattice."""
    f = np.ldexp(p, 62)
    a = f.astype(np.int64)
    assert np.array_equal(a.astype(float), f) and (a > 0).all() and (a < SCALE).all()
    return a


def ratio_parts(b, p):
    change = p - b
    return np.abs(change), np.where(change > 0, SCALE - b, b)


def top_indices(delta, mass, k):
    """Choose the largest exact ratios. Resolve all near-cutoff comparisons as fractions."""
    approximation = delta / mass
    cut = np.partition(approximation, -k)[-k]
    # Conversion of the two 62-bit integers and their division have <4 epsilon relative error.
    radius = 8 * np.finfo(float).eps * cut
    above = np.flatnonzero(approximation > cut + radius)
    near = np.flatnonzero(np.abs(approximation - cut) <= radius)
    tied = sorted(
        near, key=lambda i: Fraction(int(delta[i]), int(mass[i])), reverse=True
    )
    return [*above, *tied[: k - len(above)]]


def exact_top_ok(delta, mass, k):
    if np.all(delta <= mass // 21):
        return True
    ii = top_indices(delta, mass, k)
    return 21**k * math.prod(int(mass[i] - delta[i]) for i in ii) >= 20**k * math.prod(
        int(mass[i]) for i in ii
    )


def exact_caps(q, p, mode):
    delta, mass = ratio_parts(as_int(q), as_int(p))
    within = delta <= mass // 21
    if mode != "common_subset":
        assert within.all(), mode
    else:
        for t in np.flatnonzero(~within.all(axis=1)):
            assert exact_top_ok(delta[t], mass[t], K), (mode, t)
    return within


def transform(q, g):
    """Floating scalar root independent of the native implementation, then a dyadic feasibility check."""
    diff = g - q
    bi = as_int(q)
    gi = as_int(g)
    d, mass = ratio_parts(bi, gi)
    s = d / mass
    individual = np.ones_like(q)
    np.divide(1 / 21, s, out=individual, where=s > 1 / 21)
    peak = s.max(axis=1)
    hour = np.ones(len(q))
    np.divide(1 / 21, peak, out=hour, where=peak > 1 / 21)
    top = np.sort(s, axis=1)[:, -K:]
    full = (-np.log1p(-top)).sum(axis=1) <= K * E
    lo = full.astype(float)
    hi = np.ones_like(lo)
    for _ in range(60):
        mid = (lo + hi) * 0.5
        feasible = (-np.log1p(-top * mid[:, None])).sum(axis=1) <= K * E
        lo = np.where(feasible, mid, lo)
        hi = np.where(feasible, hi, mid)
    out = []
    for mode, u in zip(
        MODES,
        (np.full_like(q, 1 / 21), individual, hour[:, None], lo[:, None]),
        strict=True,
    ):
        p = np.where(u == 1, g, q + u * diff)
        if mode == "common_subset":
            dd, mm = ratio_parts(bi, as_int(p))
            for t in np.flatnonzero((dd > mm // 21).any(axis=1)):
                for attempt in range(8):
                    if exact_top_ok(dd[t], mm[t], K):
                        break
                    p[t] = np.nextafter(p[t], q[t])
                    dd[t], mm[t] = ratio_parts(bi[t], as_int(p[t]))
                else:
                    raise ArithmeticError(("subset guard", t))
        else:
            for _ in range(8):
                dd, mm = ratio_parts(bi, as_int(p))
                excess = dd > mm // 21
                if not excess.any():
                    break
                p[excess] = np.nextafter(p[excess], q[excess])
            else:
                raise ArithmeticError(("hour guard", mode))
        assert np.array_equal(p[q == g], q[q == g])
        assert (p >= np.minimum(q, g)).all() and (p <= np.maximum(q, g)).all()
        out.append(p)
    return np.stack(out)


def endpoints(q, p):
    d = p - q
    return np.log1p(d / (1 - p)), np.log1p(-d / p)


def price(p, y, theta, held):
    l0 = -np.log1p(-p)
    l1 = -np.log(p)
    c0 = (l0 * (held & ~y)).sum(axis=-1)
    c1 = (l1 * (held & y)).sum(axis=-1)
    e0 = (l0 * (held * (1 - theta))).sum(axis=-1)
    e1 = (l1 * (held * theta)).sum(axis=-1)
    return np.stack((c0 + c1, c0, c1, e0 + e1, e0, e1), axis=-1)


def direction(q, g, u, c, y, theta):
    reversed_ = g < q
    oriented_y = np.where(reversed_, ~y, y)
    oriented_true = np.where(reversed_, 1 - theta, theta)
    # In the grown direction gain on a success is w-b, and on a failure is -b.
    # Compute both via original probabilities; no rounded oriented complement is needed.
    zero, one = endpoints(c, u)
    b = -np.where(reversed_, one, zero)
    w = b + np.where(reversed_, zero, one)
    assert np.min(w) >= -1e-15
    gain = np.where(y, one, zero)
    expected = theta * one + (1 - theta) * zero
    assert np.max(np.abs(gain - (w * oriented_y - b))) < 4e-15
    assert np.max(np.abs(expected - (w * oriented_true - b))) < 4e-15
    return w, b, w * oriented_y, w * oriented_true, gain, expected


DIR_COLUMNS = (
    "held",
    "moved",
    "issues_with_move",
    "weight",
    "weight_times_threshold",
    "weighted_observed",
    "weighted_generating",
    "realized_gain",
    "expected_gain",
)


def direction_rows(terms, mask):
    w, *_ = terms
    use = (w > 0) & mask
    return [
        int(mask.sum()),
        int(use.sum()),
        int(use.any(axis=1).sum()),
        *(float(term[mask].sum()) for term in terms),
    ]


def weighted(x):
    d = dict(zip(DIR_COLUMNS, x, strict=True))
    w = d["weight"]
    for name, num in [
        ("break_even", "weight_times_threshold"),
        ("observed", "weighted_observed"),
        ("generating", "weighted_generating"),
    ]:
        d[name] = d[num] / w if w else None
    d["directional_margin"] = d["observed"] - d["break_even"] if w else None
    d["generating_margin"] = d["generating"] - d["break_even"] if w else None
    assert (
        abs(d["realized_gain"] - (d["weighted_observed"] - d["weight_times_threshold"]))
        < 2e-9
    )
    return d


def budgets(q, g, p, y, held, mode):
    within = exact_caps(q, p, mode)
    e0, e1 = endpoints(q, p)
    worst = np.maximum(e0, e1)
    assert np.all(worst >= 0)
    actual = held.sum(axis=1)
    tot = (worst * held).sum(axis=1)
    realized = (np.where(y, e1, e0) * held).sum(axis=1)
    as_zero = (e0 * held).sum(axis=1)
    as_one = (e1 * held).sum(axis=1)
    upper = np.sort(worst, axis=1)[:, -K:].sum(axis=1)
    assert np.all(upper <= K * E + 4e-15)
    assert np.all(realized <= tot + 1e-14)
    enough = actual >= K
    assert np.all(tot[enough] <= actual[enough] * E + 4e-14)
    move = q != g
    return dict(
        issues=len(q),
        native_moved=int(move.sum()),
        fully_retained=int(((p == g) & move).sum()),
        partially_retained=int(((p != q) & (p != g)).sum()),
        retained_none=int(((p == q) & move).sum()),
        above_hourly=int((~within).sum()),
        max_harm_zero=float(e0.max()),
        max_harm_one=float(e1.max()),
        max_top_k=float(upper.max()),
        max_held_mean=float(
            np.max(np.divide(tot, actual, out=np.zeros_like(tot), where=actual > 0))
        ),
        actual_n=actual.tolist(),
        held_worst=tot.tolist(),
        held_realized=realized.tolist(),
        held_all_zero=as_zero.tolist(),
        held_all_one=as_one.tolist(),
        under_k={
            i + 24: [int(z), float(tot[i])] for i, z in enumerate(actual) if z < K
        },
    )


def interval(x, n):
    a = np.asarray(x, float)
    mu = float(a.mean())
    hw = float(1.96 * a.std(ddof=1) / math.sqrt(len(a)))
    return dict(
        mean=mu,
        interval=[mu - hw, mu + hw],
        wins=int((a > 1e-8).sum()),
        ties=int((abs(a) <= 1e-8).sum()),
        losses=int((a < -1e-8).sum()),
        rate=float(a.sum() / n) if n else None,
    )


def summarize(rows):
    summary = {}
    for tag in PHASE:
        rs = [s["phases"][tag] for s in rows]
        n = sum(r["direction"]["all"][0] for r in rs)

        def calc(left, right):
            return {
                name: interval(
                    [r["scores"][left][i] - r["scores"][right][i] for r in rs], n
                )
                for i, name in enumerate(SCORE)
            }

        summary[tag] = dict(
            held=n,
            primary=calc("uniform", "casewise"),
            secondary=calc("common_hour", "common_subset"),
            versus_casewise={m: calc(m, "casewise") for m in POLICIES},
            direction={
                k: weighted(np.sum([r["direction"][k] for r in rs], axis=0).tolist())
                for k in ("all", "quiet", "busy")
            },
        )
    return summary


def original(stem):
    meta = R25_MANIFEST["conditions"][stem]
    path = R25 / meta["archive"]
    assert sha(path) == R25_MANIFEST["ledgers"][path.name]
    rows = []
    with np.load(path, allow_pickle=False) as data:
        for seed, sm in zip(SEEDS, meta["seeds"], strict=True):

            def get(k):
                arr = data[f"seed_{seed}_{k}"]
                assert (
                    hashlib.sha256(np.ascontiguousarray(arr).view(np.uint8)).hexdigest()
                    == sm["array_sha256"][k]
                )
                return arr

            native = get("a_probabilities")
            q = native[NATIVES.index("bank")]
            g = native[NATIVES.index("domain_direct")]
            changed = transform(q, g)
            y = get("labels")[:, :, 0].astype(bool)
            held = get("assessment_mask")
            theta = get("true_a")
            assert get("native_valid")[:, :, 0].all() and not held[:24].any()
            pred = np.concatenate((changed, native))
            scores = price(pred, y, theta, held)
            terms = direction(q, g, *changed[:2], y, theta)
            phases = {}
            for w, (lo, hi) in PHASE.items():
                sl = slice(lo, hi)
                sets = {
                    "all": held[sl],
                    "quiet": held[sl] & ~y[sl],
                    "busy": held[sl] & y[sl],
                }
                dirrows = {
                    k: direction_rows([v[sl] for v in terms], msk)
                    for k, msk in sets.items()
                }
                score = scores[:, sl].sum(axis=1)
                gain = score[0] - score[1]
                for i, k in enumerate(sets):
                    dd = weighted(dirrows[k])
                    assert abs(dd["realized_gain"] - gain[i]) < 2e-10
                assert abs(dirrows["all"][-1] - gain[3]) < 2e-10
                phases[w] = dict(
                    direction=dirrows,
                    directional_rates={k: weighted(a) for k, a in dirrows.items()},
                    scores=dict(zip(POLICIES, score.tolist(), strict=True)),
                )
            hold = held[24:]
            budget = {
                m: budgets(q[24:], g[24:], p[24:], y[24:], hold, m)
                for m, p in zip(MODES, changed, strict=True)
            }
            rows.append(dict(seed=seed, phases=phases, budgets=budget))
    return rows


def report(data):
    summ = data["summary"]
    primary = summ["band_d2"]["full"]["primary"]
    table = [
        "| Cohort | Uniform minus casewise, nats/seed (95% interval) | Expected | Wins/ties/losses | Observed / break-even | Hourly minus subset |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for stem, ss in summ.items():
        f = ss["full"]
        p = f["primary"]["loss"]
        d = f["direction"]["all"]
        table.append(
            f"| {stem.replace('_d2', ' (delay two)').replace('_d1', ' (delay one)')} | {p['mean']:.3f} ({p['interval'][0]:.3f}, {p['interval'][1]:.3f}) | {f['primary']['expected']['mean']:.3f} | {p['wins']}/{p['ties']}/{p['losses']} | {d['observed']:.4f} / {d['break_even']:.4f} | {f['secondary']['loss']['mean']:.3f} |"
        )
    d = summ["band_d2"]["full"]["direction"]["all"]
    f = summ["band_d2"]["full"]["versus_casewise"]
    bank_gain = f["bank"]["loss"]["mean"]
    growth_edge = -f["domain_direct"]["loss"]["mean"]
    fraction = bank_gain / (growth_edge + bank_gain)
    phases = []
    for tag, label in [
        ("stable", "Stable"),
        ("early_changed", "First 16 changed issues"),
        ("post_early", "Remaining changed issues"),
    ]:
        phase = summ["band_d2"][tag]
        dr = phase["direction"]["all"]

        def fmt(v):
            return "undefined" if v is None else f"{v:.4f}"

        phases.append(
            f"| {label} | {int(dr['held']):,} | {int(dr['moved']):,} | {fmt(dr['observed'])} | {fmt(dr['break_even'])} | {phase['primary']['loss']['mean']:.3f} |"
        )
    panel = data["budgets"]
    lines = [
        "# Independent controlled prices and directional break-even",
        "",
        "Each original seed supplies one paired total. All 24 previously studied seeds contribute to each row. Positive gains indicate lower loss for the second policy. The two band clocks share outcomes. [Registered contrasts](../BRIEF.md) · [Directional identity](directional_protocol.md)",
        "",
        *table,
        "",
        f"The delayed band's {int(d['held']):,} withheld hours yielded {primary['loss']['rate']:.6f} nats per hour. Quiet and busy contributions averaged {primary['quiet']['mean']:.3f} and {primary['busy']['mean']:.3f} nats per seed. Among {int(d['moved']):,} hours in {int(d['issues_with_move']):,} seed-issues with different forecasts, the weighted observed rate exceeded break-even by {d['directional_margin']:.4f}. The generating-law weighted rate was {d['generating']:.4f}. For a positively weighted hour the gain is the log-odds weight times its oriented outcome less its weighted break-even cost. The per-seed, phase and class accounts reconcile to directly priced loss. A zero-weight group has undefined rates.",
        "",
        "| Delayed band phase | Held hours | Differing forecasts | Weighted observed | Break-even | Mean seed gain |",
        "|---|---:|---:|---:|---:|---:|",
        *phases,
        "",
        f"Casewise saved {bank_gain:.2f} nats per seed over the updating bank on delayed band, retaining {fraction:.1%} of the unprotected learner's realized improvement. Its loss exceeded the original direct learner's by {-f['direct']['loss']['mean']:.2f} nats, the immediate exhaustive pair search's by {-f['domain_pair']['loss']['mean']:.2f}, the informed band predictor's by {-f['band']['loss']['mean']:.2f} and the original guarded tree's by {-f['guarded']['loss']['mean']:.2f}. The global-only forecast and the bare bank tied on this cohort.",
        "",
        f"All {panel['original_scored_issues']:,} scored seed-issues used 64 intended hours, a per-hour allowance of log(1.05) = {E:.6f} nats and K=6. Their audit sets ranged from {panel['minimum_held']} to {panel['maximum_held']} hours. There were {panel['issues_below_k']} seed-issues below K, counting reused masks separately across strata. For each issue the receipt records the sharp bound on its actual audit set, both same-label endpoint totals, and realized excess. Integer comparisons verify the individual limit for the first three transforms and the worst six for the fourth. Larger sets inherit the mean guarantee. The subset policy exceeded the individual limit on {panel['subset_above_hourly']:,} intended arm-hours. The two feasible labels can be chosen separately on each row to attain the sharp bound.",
        "",
        "These are retrospective protected reissuances from Round 25. Withheld A and its generating rate enter pricing after the four transforms have been computed on every intended hour. Rates use original withheld hours. The counts of issues with movement count each seed-issue once within its stated group. [Reader](primary_controlled.py) · [Seed, phase, budget and source receipts](primary_controlled.json)",
    ]
    if data.get("published", {}).get("assessment"):
        v = data["published"]
        lines.extend(
            [
                "",
                f"All {v['issue_commitments']:,} transformed native forecast commitments, including warm issues, were recovered independently from the archived effective movements. The greatest absolute difference between the independent protected marginal and the original emitted marginal was {v['max_abs_independent_probability_error']:.2g}. All {v['assessment']['held_score_rows']:,} held seed–phase–policy rows and {v['assessment']['budget_rows']:,} scored issue budgets agree within {max(v['assessment']['max_abs_loss_error'], v['assessment']['max_abs_bound_error']):.2g} nats. Both adverse labels and the exact worst six were checked on the recovered emitted marginals. [Sealed issuance](../prototype/results/issuance.json) · [Assessment receipt](../prototype/results/assessment.json)",
            ]
        )
    (HERE / "primary_controlled.md").write_text("\n".join(lines) + "\n")


def crosscheck(data):
    """Authenticate issuance and recover its native floats from the effective movements."""
    ip = R26 / "issuance.json"
    if not ip.exists():
        data["published"] = {"status": "awaiting sealed issuance"}
        return
    j = json.loads(ip.read_bytes())
    assert (
        j["source_manifest_sha256"] == data["sources"]["r25_manifest"]
        and j["seeds"] == SEEDS
    )
    assert tuple(j["arms"]) == MODES and j["status"] == "ISSUED"
    checks = 0
    largest = 0.0
    exact_above = Counter()
    for stem in STRATA:
        archived = R26 / j["stems"][stem]["file"]
        assert sha(archived) == j["stems"][stem]["sha256"]
        assert (
            j["stems"][stem]["source_file_sha256"]
            == data["sources"]["r25_archives"][stem + ".npz"]
        )
        with (
            np.load(archived, allow_pickle=False) as archive,
            np.load(R25 / (stem + ".npz")) as src,
        ):
            eff, h, z, o = [
                archive[k]
                for k in (
                    "effective_weights",
                    "forecast_hash",
                    "excess_zero",
                    "excess_one",
                )
            ]
            for si, seed in enumerate(SEEDS):
                orig = src[f"seed_{seed}_a_probabilities"]
                q = orig[NATIVES.index("bank")]
                g = orig[NATIVES.index("domain_direct")]
                joint = src[f"seed_{seed}_probabilities"][NATIVES.index("bank")]
                independent = transform(q, g)
                for mi, m in enumerate(MODES):
                    expected_hash = h[si, mi]
                    v = eff[si, mi]
                    native = np.where(v == 1, g, q + v * (g - q))

                    def committed(t):
                        direct = native[t]
                        changed = direct != q[t]
                        lifted = joint[t].copy()
                        lifted[changed, 0] = lifted[changed, 2] = (
                            1 - direct[changed]
                        ) * 0.5
                        lifted[changed, 1] = lifted[changed, 3] = direct[changed] * 0.5
                        hsh = hashlib.sha256(
                            b"forecast\0" + t.to_bytes(4, "little", signed=True)
                        )
                        hsh.update(lifted.astype("<f8", copy=False).tobytes())
                        hsh.update(direct.astype("<f8", copy=False).tobytes())
                        return hsh.digest() == expected_hash[t].tobytes()

                    for t in range(216):
                        if not committed(t):
                            # Rounding of the archived relative movement can move an inverse
                            # to an adjacent binary64. Both signed endpoint prices disambiguate it.
                            later = native[t]
                            nbs = np.stack(
                                (
                                    later,
                                    np.nextafter(later, 0.0),
                                    np.nextafter(later, 1.0),
                                )
                            )
                            a, b = endpoints(q[t], nbs)
                            distance = np.maximum(
                                abs(a - z[si, mi, t]), abs(b - o[si, mi, t])
                            )
                            native[t] = np.take_along_axis(
                                nbs, distance.argmin(axis=0)[None, :], axis=0
                            )[0]
                            assert committed(t), (stem, seed, m, t)
                        checks += 1
                    diff = float(np.max(np.abs(native - independent[mi])))
                    assert diff < 2e-15, (stem, seed, m, diff)
                    largest = max(largest, diff)
                    flags = exact_caps(q, native, m)
                    exact_above[stem] += int((~flags[24:]).sum())
                    zero, one = endpoints(q, native)
                    assert (
                        max(
                            float(np.max(np.abs(zero - z[si, mi]))),
                            float(np.max(np.abs(one - o[si, mi]))),
                        )
                        < 2e-14
                    )
    data["published"] = dict(
        issuance_sha256=sha(ip),
        issue_commitments=checks,
        max_abs_independent_probability_error=largest,
        actual_scored_above_hourly_by_stratum=dict(exact_above),
    )
    ap = R26 / "assessment.json"
    if not ap.exists():
        return
    assessment = json.loads(ap.read_bytes())
    assert assessment["issuance_sha256"] == sha(ip)

    def rows(sheet):
        p = R26 / (sheet + ".csv.gz")
        assert sha(p) == assessment["assessed_exports"][p.name]
        with gzip.open(p, "rt", newline="") as src:
            yield from csv.DictReader(src)

    maximum = 0.0
    count = 0
    for row in rows("seed_scores"):
        if row["frame"] != "held":
            continue
        stem = row["law"] + "_d" + row["delay"]
        r = data["per_seed"][stem][int(row["seed"]) - SEEDS[0]]
        ref = r["phases"][row["window"]]
        assert ref["direction"]["all"][0] == int(row["n"])
        values = [
            float(row[k])
            for k in (
                "a_loss",
                "zero_loss",
                "one_loss",
                "expected_a_loss",
                "expected_zero_loss",
                "expected_one_loss",
            )
        ]
        delta = max(
            abs(x - y)
            for x, y in zip(values, ref["scores"][row["policy"]], strict=True)
        )
        maximum = max(maximum, delta)
        count += 1
    assert maximum < 1e-9 and count == len(STRATA) * len(SEEDS) * len(POLICIES) * len(
        PHASE
    ), (maximum, count)
    bd = 0.0
    bc = 0
    for row in rows("issue_bounds"):
        stem = row["law"] + "_d" + row["delay"]
        r = data["per_seed"][stem][int(row["seed"]) - SEEDS[0]]["budgets"][
            row["policy"]
        ]
        ix = int(row["issue"]) - 24
        assert int(row["held_n"]) == r["actual_n"][ix] and int(row["k"]) == K
        v = abs(float(row["held_bound"]) - r["held_worst"][ix])
        u = abs(float(row["held_realized_excess"]) - r["held_realized"][ix])
        bd = max(bd, u, v)
        bc += 1
    assert bd < 1e-11 and bc == len(STRATA) * len(SEEDS) * len(MODES) * 192, (bd, bc)
    data["published"]["assessment"] = dict(
        assessment_sha256=sha(ap),
        held_score_rows=count,
        max_abs_loss_error=maximum,
        budget_rows=bc,
        max_abs_bound_error=bd,
    )


def main():
    assert (
        sha(R25 / "controlled.json")
        == json.loads((R25 / "runtime.json").read_bytes())["controlled_sha256"]
    )
    cases = {}
    summary = {}
    for stem in STRATA:
        cases[stem] = original(stem)
        summary[stem] = summarize(cases[stem])
        f = summary[stem]["full"]
        print(stem, f["primary"]["loss"], f["direction"]["all"], flush=True)
    bounds = [r["budgets"]["common_subset"] for rr in cases.values() for r in rr]
    hist = Counter(n for b in bounds for n in b["actual_n"])
    data = dict(
        sources={
            "r25_manifest": sha(R25 / "controlled.json"),
            "r25_archives": R25_MANIFEST["ledgers"],
            "brief": sha(HERE.parent / "BRIEF.md"),
            "direction": sha(HERE / "directional_protocol.md"),
        },
        code_sha256=sha(Path(__file__)),
        allowance=E,
        subset_k=K,
        score_columns=SCORE,
        direction_columns=DIR_COLUMNS,
        phases=PHASE,
        budgets=dict(
            original_scored_issues=sum(hist.values()),
            minimum_held=min(hist),
            maximum_held=max(hist),
            audit_size_histogram=dict(hist),
            issues_below_k=sum(v for k, v in hist.items() if k < K),
            subset_above_hourly=sum(b["above_hourly"] for b in bounds),
        ),
        seeds=SEEDS,
        policies=POLICIES,
        summary=summary,
        per_seed=cases,
    )
    crosscheck(data)
    BOOK.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n")
    report(data)


if __name__ == "__main__":
    main()
