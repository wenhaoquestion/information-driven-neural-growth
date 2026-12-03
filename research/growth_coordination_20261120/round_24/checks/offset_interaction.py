"""Reprice the selected R24 crossed residual against a constrained four-cell historical fit."""

import argparse
from collections import Counter, defaultdict
from itertools import product
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "prototype" / "results"
PIN = "742e97446179fa68eb113ca61afeedf58321793bb317b05dd4222f9dbcbc948d"
GRID = np.array([-1.5, -1.0, -0.5, -0.25, -0.125, 0.0, 0.125, 0.25, 0.5, 1.0, 1.5])
EIGHTHS = (8 * GRID).astype(int)
PREF = tuple(sorted(range(11), key=lambda j: (abs(GRID[j]), GRID[j])))
ALL = tuple(
    t
    for t in product(PREF, repeat=4)
    if EIGHTHS[t[0]] - EIGHTHS[t[1]] - EIGHTHS[t[2]] + EIGHTHS[t[3]] == 0
)
OPTIONS = np.array(ALL)
LABELS = (
    "zero",
    "constant",
    "first_only",
    "second_only",
    "additive_both",
    "nonadditive",
)
FIELDS = (
    "assessment_mask",
    "labels",
    "released_labels",
    "true_a",
    "bank_a",
    "a_probabilities",
    "feature_masks",
    "history_block_ids",
    "residual_state_ids",
    "forecast_hash",
)
METRICS = ("held", "quiet", "busy", "expected")
SEEDS = range(92400, 92424)


def sha(p):
    with p.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def canon(st):
    return tuple(st[0]), tuple(st[1])


def surface(state):
    axes, k = state
    d = EIGHTHS[np.array(k)]
    if len(axes) == 0:
        d = np.repeat(d, 4)
    elif len(axes) == 1:
        d = np.repeat(d, 2)
    a, b, c, e = map(int, d)
    D = a - b - c + e
    if a == b == c == e:
        return ("zero" if a == 0 else "constant"), D
    if a == b and c == e:
        return "first_only", D
    if a == c and b == e:
        return "second_only", D
    return ("additive_both" if D == 0 else "nonadditive"), D


def cells(features, axes):
    ids = np.zeros(features.shape, dtype=int)
    for j in axes:
        ids = 2 * ids + ((features >> j) & 1)
    return ids


def probability(b, d):
    # Work in odds while preserving the zero-offset original bank exactly.
    num = b * np.exp(d)
    return np.where(d == 0.0, b, num / ((1.0 - b) + num))


def loss_components(p, y, theta, keep):
    p = p[keep]
    y = y[keep]
    theta = theta[keep]
    hi = -np.log(p)
    lo = -np.log1p(-p)
    a = float(lo[y == 0].sum())
    b = float(hi[y == 1].sum())
    return np.array([a + b, a, b, float(np.sum((1 - theta) * lo + theta * hi))])


def constrain(b, x, y, state):
    axes, k = state
    use = y >= 0
    ids = cells(x[use], axes)
    known = y[use]
    probs = probability(b[use, None], GRID[None, :])
    ll = np.where(known[:, None], -np.log(probs), -np.log1p(-probs))
    counts = np.bincount(ids, minlength=4)
    cost = np.empty((4, 11))
    for i in range(4):
        leaf = ll[ids == i]
        cost[i] = [math.fsum(leaf[:, j]) + float(GRID[j] ** 2) / 2 for j in range(11)]
    # The candidate table is already sorted by the registered tie rule.
    obj = np.array([math.fsum(v) for v in cost[np.arange(4), OPTIONS]])
    winner = ALL[int(np.argmin(obj))]
    factual = math.fsum(cost[np.arange(4), k])
    if surface(state)[1] == 0 and factual == float(obj.min()):
        winner = k
    assert factual <= float(obj.min()) + 1e-8 and surface((axes, winner))[1] == 0
    return (axes, winner), float(obj.min()), factual, counts.tolist()


def fixture():
    def byoff(ds):
        return ((0, 1), tuple(int(np.flatnonzero(GRID == v)[0]) for v in ds))

    for ds, lab, D in [
        ((0, 0, 0, 0), "zero", 0),
        ((0.5,) * 4, "constant", 0),
        ((0, 0, 1, 1), "first_only", 0),
        ((0, 1, 0, 1), "second_only", 0),
        ((-0.5, 0, 0, 0.5), "additive_both", 0),
        ((1, -1, -1, 1), "nonadditive", 32),
    ]:
        assert surface(byoff(ds)) == (lab, D)
    assert len(set(ALL)) == len(ALL) and ALL[0] == (5, 5, 5, 5)
    b = np.array([0.27, 0.32, 0.77, 0.5])
    assert np.array_equal(probability(b, np.zeros(4)), b)
    # Four cells with all held out: all leaves pay shrinkage and zero is unique.
    out, minimum, actual, n = constrain(b, np.arange(4), np.full(4, -1), byoff([0] * 4))
    assert minimum == actual == 0 and n == [0] * 4 and out == byoff([0] * 4)
    # Distinguish a four-cell penalty from an intercept penalty with identical data.
    d = 0.5
    assert sum(z * z / 2 for z in (d,) * 4) == 0.5 and d * d / 2 == 0.125
    c = np.repeat(np.arange(4), 20)
    case = np.tile(np.arange(20), 4)
    y = np.where((c == 0) | (c == 3), case < 19, case < 1).astype(int)
    trial = byoff([1.5, -1.5, -1.5, 1.5])
    best, objective, factual, _ = constrain(np.full(80, 0.5), c, y, trial)
    assert best == byoff([0] * 4) and factual < objective
    assert abs(objective - 80 * math.log(2)) < 1e-10
    return dict(status="PASS", reachable_tuples=len(ALL), unrestricted=11**4)


def empty_scores():
    return {
        k: np.zeros(4)
        for k in ("bank_to_factual", "bank_to_additive", "additive_to_factual")
    }


def price_span(bank, factual, additive, y, theta, mask):
    losses = [loss_components(p, y, theta, mask) for p in (bank, additive, factual)]
    return {
        k: v
        for k, v in zip(
            ("bank_to_factual", "bank_to_additive", "additive_to_factual"),
            (losses[0] - losses[2], losses[0] - losses[1], losses[1] - losses[2]),
            strict=True,
        )
    }


def inspect(a, rec, manifest, mode):
    mi = manifest["policies"].index(mode)
    ri = manifest["residual_policies"].index(mode)
    ev = rec["policies"][mode]
    states = [canon(s) for s in rec["residual_states"]]
    sid = a["residual_state_ids"][ri]
    served = a["a_probabilities"][mi]
    y = a["labels"][..., 0]
    feedback = a["released_labels"][..., 0]
    mask = a["assessment_mask"].astype(bool)
    assert np.array_equal(mask[24:], feedback[24:] < 0) and not mask[:24].any()
    bank = a["bank_a"]
    x = a["feature_masks"]
    truth = a["true_a"]
    controls = served.copy()
    opens = {r["block_id"]: r for r in ev["openings"]}
    reviews = {r["review_origin"]: r for r in ev["reviews"]}
    service = {
        s["effective_issue"]: s
        for s in ev["first_service"]
        if s.get("installed_role") in ("R", "T")
    }
    shifts = np.flatnonzero(sid[25:] != sid[24:-1]) + 25
    assert set(shifts.tolist()) == set(service)
    starts = [24] + shifts.tolist()
    spans = []
    exposures = Counter()
    crossed_exposures = Counter()
    admissions = Counter()
    effective = Counter()
    work = Counter()
    for start, stop in zip(starts, starts[1:] + [216], strict=True):
        state = states[sid[start]]
        axes, k = state
        assert np.all(sid[start:stop] == sid[start])
        category, D = surface(state)
        exposures[category] += stop - start
        if len(axes) < 2:
            continue
        crossed_exposures[category] += stop - start
        s = service[start]
        o = s["review_origin"]
        role = s["installed_role"]
        v = reviews[o]
        assert not v["terminal"] and v["installed"] and v["installed_role"] == role
        assert canon(v["role_states"][role]) == state and canon(s["state"]) == state
        assert s["forecast_hash"] == a["forecast_hash"][mi, start].tobytes().hex()
        h = np.array(opens[o]["history_block_ids"])
        assert (
            len(h) == 4
            and np.array_equal(h, a["history_block_ids"][o])
            and h.max() <= o - rec["delay"]
        )
        shadow, Jadd, Jfull, n = constrain(
            bank[h].ravel(), x[h].ravel(), feedback[h].ravel(), state
        )
        control_lab, _ = surface(shadow)
        ids = cells(x[start:stop], axes)
        check = probability(bank[start:stop], GRID[np.array(k)][ids])
        maxerr = float(np.max(np.abs(check - served[start:stop])))
        assert maxerr < 2e-15
        controls[start:stop] = probability(
            bank[start:stop], GRID[np.array(shadow[1])][ids]
        )
        if shadow == state:
            controls[start:stop] = served[start:stop]
        actual_parent = states[sid[start - 1]]
        first = len(actual_parent[0]) < 2
        if first:
            admissions[category] += 1
        effective[category] += 1
        segments = {}
        for tag, ends in (("first", (start, start + 1)), ("span", (start, stop))):
            lo, hi = ends
            sl = slice(lo, hi)
            segments[tag] = {
                k: v.tolist()
                for k, v in price_span(
                    bank[sl], served[sl], controls[sl], y[sl], truth[sl], mask[sl]
                ).items()
            }
        work["lookup_tuples"] += len(ALL)
        work["historical_known_A"] += sum(n)
        work["row_offset_losses"] += 11 * sum(n)
        work["crossed_blocks"] += stop - start
        work["crossed_held"] += int(mask[start:stop].sum())
        spans.append(
            dict(
                start=start,
                stop=stop,
                origin=o,
                first_admission=first,
                role=role,
                pair=axes,
                offset_indices=k,
                constrained_indices=shadow[1],
                surface=category,
                constrained_surface=control_lab,
                delta_eighths=D,
                history=h.tolist(),
                cell_n=n,
                original_objective=Jfull,
                constrained_objective=Jadd,
                held=int(mask[start:stop].sum()),
                first_service_digest=s["forecast_hash"],
                max_probability_error=maxerr,
                gains=segments,
            )
        )
    total = price_span(
        bank[24:], served[24:], controls[24:], y[24:], truth[24:], mask[24:]
    )
    inc = (
        np.sum([s["gains"]["span"]["additive_to_factual"] for s in spans], axis=0)
        if spans
        else np.zeros(4)
    )
    assert np.allclose(total["additive_to_factual"], inc, atol=1e-9, rtol=0)
    assert np.allclose(
        total["bank_to_additive"] + total["additive_to_factual"],
        total["bank_to_factual"],
        atol=1e-9,
        rtol=0,
    )
    return dict(
        seed=rec["seed"],
        denominator=int(mask.sum()),
        quiet=int(np.count_nonzero(mask & (y == 0))),
        busy=int(np.count_nonzero(mask & (y == 1))),
        gains={k: v.tolist() for k, v in total.items()},
        all_served_blocks=exposures,
        crossed_served_blocks=crossed_exposures,
        structural_pair_admissions=admissions,
        effective_pair_states=effective,
        spans=spans,
        work=work,
    )


def estimate(vals):
    vals = np.array(vals)
    m = float(vals.mean())
    half = float(1.96 * vals.std(ddof=1) / np.sqrt(len(vals)))
    return dict(
        mean=m,
        interval=[m - half, m + half],
        positive=int((vals > 1e-8).sum()),
        tie=int((abs(vals) <= 1e-8).sum()),
        negative=int((vals < -1e-8).sum()),
    )


def reduce_rows(rows):
    assert [r["seed"] for r in rows] == list(SEEDS)
    result = {
        k: sum((Counter(r[k]) for r in rows), Counter())
        for k in (
            "work",
            "all_served_blocks",
            "crossed_served_blocks",
            "structural_pair_admissions",
            "effective_pair_states",
        )
    }
    result["original_held"] = sum(r["denominator"] for r in rows)
    result["zero_crossed_seeds"] = sum(not r["spans"] for r in rows)
    results = {}
    for k in rows[0]["gains"]:
        x = np.array([r["gains"][k] for r in rows])
        results[k] = {m: estimate(x[:, j]) for j, m in enumerate(METRICS)}
        results[k]["held_per_original"] = float(x[:, 0].sum() / result["original_held"])
        n = result["work"]["crossed_held"]
        if k == "additive_to_factual":
            results[k]["held_per_exposed"] = float(x[:, 0].sum() / n) if n else None
    result["gains"] = results
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixture", action="store_true")
    args = parser.parse_args()
    assert sha(HERE / "offset_interaction.md") == PIN
    fc = fixture()
    if args.fixture:
        print(fc)
        return
    mf = SOURCE / "controlled.json"
    manifest = json.loads(mf.read_bytes())
    assert json.loads((SOURCE / "runtime.json").read_bytes())[
        "controlled_sha256"
    ] == sha(mf)
    assert manifest["seeds"] == list(SEEDS) and list(GRID) == manifest["grid"]
    summary = {}
    cases = {}
    hashes = {}
    for stem in ("interaction_d2", "interaction_d1", "main_effect_d2", "stationary_d2"):
        info = manifest["conditions"][stem]
        npz = SOURCE / info["archive"]
        events = SOURCE / info["events"]
        for file, field in ((npz, "ledgers"), (events, "event_ledgers")):
            hashes[file.name] = sha(file)
            assert hashes[file.name] == manifest[field][file.name]
        rows = defaultdict(list)
        with np.load(npz, allow_pickle=False) as z, gzip.open(events, "rt") as fp:
            for seed, header, line in zip(SEEDS, info["seeds"], fp, strict=True):
                rec = json.loads(line)
                assert (
                    rec["seed"] == seed
                    and rec["array_sha256"] == header["array_sha256"]
                )
                a = {k: z[f"seed_{seed}_{k}"] for k in FIELDS}
                for k, v in a.items():
                    assert (
                        hashlib.sha256(np.ascontiguousarray(v).view("u1")).hexdigest()
                        == header["array_sha256"][k]
                    )
                for mode in ("direct", "staged"):
                    rows[mode].append(inspect(a, rec, manifest, mode))
        for mode, r in rows.items():
            k = stem + "_" + mode
            cases[k] = r
            summary[k] = reduce_rows(r)
            print(
                k,
                summary[k]["gains"]["additive_to_factual"]["held"],
                summary[k]["work"],
                flush=True,
            )
    obj = dict(
        preregistration_sha256=PIN,
        code_sha256=sha(Path(__file__)),
        manifest_sha256=sha(mf),
        source_sha256=hashes,
        fixture=fc,
        gain_order=METRICS,
        grid=GRID.tolist(),
        summary=summary,
        seed_outcomes=cases,
    )
    (HERE / "offset_interaction.json").write_text(
        json.dumps(obj, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
