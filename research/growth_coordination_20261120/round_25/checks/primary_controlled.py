"""Independent pricing of the original R25 controlled forecasts and certified affine states."""

from collections import Counter
from functools import lru_cache
import gzip
import hashlib
import json
import math
from pathlib import Path
import random

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "prototype" / "results"
SEEDS = tuple(range(92500, 92524))
COHORT = (("band", 2), ("band", 1), ("threshold", 2), ("stationary", 2))
GRID = np.array([-1.5, -1, -0.5, -0.25, -0.125, 0, 0.125, 0.25, 0.5, 1, 1.5])
EIGHTHS = (8 * GRID).astype(int)
MODES = (
    "base",
    "root",
    "immediate",
    "guarded",
    "unguarded",
    "bank",
    "pooled",
    "rolling",
    "global",
    "staged",
    "direct",
    "fixed_stump",
    "fixed_pair",
    "domain_staged",
    "domain_direct",
    "domain_pair",
    "band",
    "truth",
)
FIELDS = (
    "true_a",
    "true_probabilities",
    "base_a",
    "bases",
    "a_uniforms",
    "b_uniforms",
    "assessment_mask",
    "native_valid",
    "experiment_mask",
    "labels",
    "released_labels",
    "feature_masks",
    "probabilities",
    "a_probabilities",
    "bank_a",
    "forecast_hash",
    "residual_state_ids",
)
METRICS = ("held", "quiet", "busy", "expected", "expected_quiet", "expected_busy")
WINDOWS = {
    "full": (24, 216),
    "stable": (24, 56),
    "changed": (56, 216),
    "early": (56, 72),
    "late": (72, 216),
}


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def digest(a):
    return hashlib.sha256(np.ascontiguousarray(a).view(np.uint8)).hexdigest()


@lru_cache(maxsize=24)
def inputs(seed):
    rng = random.Random(seed)
    features = np.zeros((216, 64), dtype=np.uint16)
    ua = np.empty((216, 64))
    ub = np.empty_like(ua)
    held = np.zeros_like(ua, dtype=bool)
    for block in range(216):
        region = [(0, 0)] * 16 + [(1, 0)] * 32 + [(1, 1)] * 16
        rng.shuffle(region)
        for hour, (x, z) in enumerate(region):
            distractors = sum(rng.randrange(2) << j for j in range(2, 12))
            features[block, hour] = distractors | (z << 1) | x
            ua[block, hour] = rng.random()
            ub[block, hour] = rng.random()
            if block >= 24:
                tag = "R25-A|{}|{}|{}".format(seed, block, hour)
                held[block, hour] = hashlib.sha256(tag.encode("utf8")).digest()[0] < 64
    return features, ua, ub, held


def check_truth(seed, law, a):
    x, u, v, held = inputs(seed)
    f = (x & 1).astype(bool)
    z = (x & 2) != 0
    assert (
        not np.any(z & ~f)
        and np.all(f.sum(axis=1) == 48)
        and np.all(z.sum(axis=1) == 16)
    )
    true = np.full((216, 64), 0.5)
    if law != "stationary":
        if law == "threshold":
            positive = f[56:]
            size = 1.0
        else:
            assert law == "band"
            positive = (f & ~z)[56:]
            size = 1.5
        true[56:] = np.where(
            positive, 1 / (1 + math.exp(-size)), 1 / (1 + math.exp(size))
        )
    joint = np.stack(
        [0.5 * (1 - true), 0.5 * true, 0.5 * (1 - true), 0.5 * true], axis=-1
    )
    labels = np.stack((u < true, v < 0.5), axis=-1).astype(np.int8)
    visible = np.ones(labels.shape, bool)
    visible[..., 0] = ~held
    visible[24:, :, 1] = False
    rel = np.where(visible, labels, -1)
    for k, w in [
        ("feature_masks", x),
        ("a_uniforms", u),
        ("b_uniforms", v),
        ("assessment_mask", held),
        ("true_a", true),
        ("true_probabilities", joint),
        ("labels", labels),
        ("experiment_mask", visible),
        ("released_labels", rel),
    ]:
        assert np.array_equal(a[k], w), k
    assert (
        a["native_valid"].all()
        and np.all(a["base_a"] == 0.5)
        and np.all(a["bases"] == 0.25)
    )
    assert np.array_equal(a["a_probabilities"][MODES.index("truth")], true)
    assert np.array_equal(a["a_probabilities"][MODES.index("bank")], a["bank_a"])
    return labels[..., 0], true, held


def forecast_commit(t, q, p):
    h = hashlib.sha256(b"forecast\0" + t.to_bytes(4, "little", signed=True))
    for v in (q, p):
        h.update(np.asarray(v, dtype="<f8", order="C").tobytes())
    return h.digest()


def prices(pred, y, theta, held):
    quiet = -np.log1p(-pred)
    busy = -np.log(pred)
    one = busy * (held & y.astype(bool))
    zero = quiet * (held & (y == 0))
    bone = busy * (theta * held)
    bzero = quiet * ((1 - theta) * held)
    z, b, ez, eb = [v.sum(axis=-1) for v in (zero, one, bzero, bone)]
    return np.stack((z + b, z, b, ez + eb, ez, eb), axis=-1)


def domain_pairs():
    # The certificate is a grammar, independent of every sampled feature row.
    packed = np.array(
        [u for u in range(1 << 12) if ((u >> 1) & 1) <= (u & 1)], dtype=np.uint16
    )
    assert len(packed) == 3072
    return {
        (j, k): tuple(
            map(int, np.unique(2 * ((packed >> j) & 1) + ((packed >> k) & 1)))
        )
        for j in range(12)
        for k in range(j + 1, 12)
    }


def affine_states(a, record, residuals, certificate, held):
    result = {}
    for ri, mode in enumerate(residuals):
        ids = a["residual_state_ids"][ri]
        pi = MODES.index(mode)
        p = a["a_probabilities"][pi]
        stats = Counter()
        spans = []
        first_pair_seen = False
        for sid in dict.fromkeys(ids[24:].tolist()):
            axes, offset_inds = record["residual_states"][sid]
            sel = np.flatnonzero((ids == sid) & (np.arange(216) >= 24))
            if len(axes) < 2:
                stats["global_blocks" if not axes else "stump_blocks"] += len(sel)
                continue
            j, k = axes
            projected = certificate[j, k]
            kind = "planted" if axes == [0, 1] else "other"
            stats[kind + "_pair_blocks"] += len(sel)
            stats[kind + "_pair_held"] += int(held[sel].sum())
            if not first_pair_seen:
                stats["first_pair_" + kind] += 1
                first_pair_seen = True
            if len(projected) == 4:
                stats["four_cell_pair_blocks"] += len(sel)
                continue
            assert projected == (0, 2, 3) and (j, k) == (0, 1) and offset_inds[1] == 5
            d = EIGHTHS[np.asarray(offset_inds)]
            intercept = int(d[0])
            beta = int(d[2] - d[0])
            gamma = int(d[3] - d[2])
            pattern = tuple(
                intercept + beta * (code >> 1) + gamma * (code & 1)
                for code in projected
            )
            assert pattern == tuple(d[q] for q in projected)
            raw = a["feature_masks"][sel]
            x = ((raw >> j) & 1).astype(int)
            z = ((raw >> k) & 1).astype(int)
            cell = 2 * x + z
            assert not (cell == 1).any()
            affine = intercept + beta * x + gamma * z
            assert np.array_equal(affine, d[cell])
            b = a["bank_a"][sel]
            num = b * np.exp(affine / 8.0)
            q = np.where(affine == 0, b, num / ((1.0 - b) + num))
            err = float(np.max(np.abs(q - p[sel])))
            # The affine form also prices the same observations as the lookup table.
            affine_loss = prices(
                q, a["labels"][sel, :, 0], a["true_a"][sel], held[sel]
            ).sum(axis=0)
            native_loss = prices(
                p[sel], a["labels"][sel, :, 0], a["true_a"][sel], held[sel]
            ).sum(axis=0)
            assert np.max(np.abs(affine_loss - native_loss)) < 1e-10
            stats["three_cell_blocks"] += len(sel)
            stats["three_cell_rows"] += q.size
            stats["three_cell_held"] += int(held[sel].sum())
            stats["exact_binary64_probabilities"] += int((q == p[sel]).sum())
            assert err < 2e-15
            stats["states_outside_three_coefficient_grid"] += int(
                any(t not in EIGHTHS for t in (intercept, beta, gamma))
            )
            stats["states_fourth_offset_outside_grid"] += int(
                intercept + gamma not in EIGHTHS
            )
            spans.append(
                dict(
                    state_id=sid,
                    features=axes,
                    reachable_offsets_eighths=pattern,
                    affine_eighths=[intercept, beta, gamma],
                    issued_blocks=sel.tolist(),
                    exposed_hours=q.size,
                    held=int(held[sel].sum()),
                    max_abs_error=err,
                    native_minus_affine=(native_loss - affine_loss).tolist(),
                    native_held_loss=native_loss.tolist(),
                )
            )
        result[mode] = dict(counts=dict(stats), states=spans)
    return result


def estimate(values, n):
    x = np.asarray(values, dtype=float)
    mean = float(x.mean())
    half = float(1.96 * x.std(ddof=1) / np.sqrt(len(x)))
    return dict(
        mean=mean,
        interval=[mean - half, mean + half],
        positive=int((x > 1e-8).sum()),
        tie=int((abs(x) <= 1e-8).sum()),
        negative=int((x < -1e-8).sum()),
        min_median_max=np.quantile(x, [0, 0.5, 1]).tolist(),
        nats_per_original_held=float(x.sum() / n) if n else None,
    )


def summarize(rows):
    out = {}
    for w in WINDOWS:
        n = sum(r["windows"][w]["n"] for r in rows)
        subset = {}
        for m in MODES:
            rel = np.array(
                [
                    np.subtract(
                        r["windows"][w]["losses"][m],
                        r["windows"][w]["losses"]["domain_direct"],
                    )
                    for r in rows
                ]
            )
            abs_losses = np.array([r["windows"][w]["losses"][m] for r in rows])
            subset[m] = dict(
                absolute={
                    k: estimate(abs_losses[:, i], n) for i, k in enumerate(METRICS)
                },
                minus_domain_direct={
                    k: estimate(rel[:, i], n) for i, k in enumerate(METRICS)
                },
            )
        primary_seed_gains = {
            r["seed"]: np.subtract(
                r["windows"][w]["losses"]["direct"],
                r["windows"][w]["losses"]["domain_direct"],
            ).tolist()
            for r in rows
        }
        out[w] = dict(
            held=n,
            quiet=sum(r["windows"][w]["quiet"] for r in rows),
            busy=sum(r["windows"][w]["busy"] for r in rows),
            arms=subset,
            primary_seed_gains=primary_seed_gains,
            rank=sorted(MODES, key=lambda m: subset[m]["absolute"]["held"]["mean"]),
        )
    aff = {
        m: dict(sum((Counter(r["affine"][m]["counts"]) for r in rows), Counter()))
        for m in rows[0]["affine"]
    }
    return dict(
        windows=out,
        affine=aff,
        seeds_with_identical_direct_and_domain_direct=[
            r["seed"] for r in rows if r["direct_equals_domain_direct"]
        ],
    )


def main():
    mf = SOURCE / "controlled.json"
    doc = json.loads(mf.read_bytes())
    assert (
        sha(mf)
        == json.loads((SOURCE / "runtime.json").read_bytes())["controlled_sha256"]
    )
    assert (
        doc["seeds"] == list(SEEDS)
        and doc["policies"] == list(MODES)
        and doc["grid"] == GRID.tolist()
    )
    cert = domain_pairs()
    assert Counter(map(len, cert.values())) == {4: 65, 3: 1}
    domain = np.array(
        [
            [(u >> j) & 1 for j in range(12)]
            for u in range(4096)
            if ((u >> 1) & 1) <= (u & 1)
        ],
        dtype="u1",
    )
    assert doc["domain_sha256"] == digest(domain)
    cases = {}
    sums = {}
    hashes = {}
    for law, d in COHORT:
        stem = f"{law}_d{d}"
        info = doc["conditions"][stem]
        archive = SOURCE / info["archive"]
        events = SOURCE / info["events"]
        for p, field in ((archive, "ledgers"), (events, "event_ledgers")):
            hashes[p.name] = sha(p)
            assert hashes[p.name] == doc[field][p.name]
        rows = []
        with np.load(archive, allow_pickle=False) as z, gzip.open(events, "rt") as ev:
            for seed, sample, line in zip(SEEDS, info["seeds"], ev, strict=True):
                record = json.loads(line)
                assert (
                    record["seed"] == seed
                    and record["array_sha256"] == sample["array_sha256"]
                )
                a = {k: z[f"seed_{seed}_{k}"] for k in FIELDS}
                assert record["domain_sha256"] == doc["domain_sha256"]
                for entry in record["domain_catalog"]:
                    key = tuple(entry["features"])
                    if len(key) == 2:
                        assert tuple(entry["reachable_cells"]) == cert[key]
                for k, v in a.items():
                    assert digest(v) == sample["array_sha256"][k]
                y, theta, held = check_truth(seed, law, a)
                for pi, pred in enumerate(a["a_probabilities"]):
                    for t in range(24, 216):
                        assert (
                            forecast_commit(t, a["probabilities"][pi, t], pred[t])
                            == a["forecast_hash"][pi, t].tobytes()
                        )
                affine = affine_states(a, record, doc["residual_policies"], cert, held)
                score = prices(a["a_probabilities"], y, theta, held)
                win = {}
                for w, (lo, hi) in WINDOWS.items():
                    keep = held[lo:hi]
                    ss = score[:, lo:hi].sum(axis=1)
                    n = int(keep.sum())
                    high = int((y[lo:hi] * keep).sum())
                    win[w] = dict(
                        n=n,
                        quiet=n - high,
                        busy=high,
                        losses={m: v.tolist() for m, v in zip(MODES, ss, strict=True)},
                    )
                rows.append(
                    dict(
                        seed=seed,
                        split_mask_sha256=digest(held),
                        labels_sha256=digest(a["labels"]),
                        truth_a_sha256=digest(theta),
                        direct_equals_domain_direct=np.array_equal(
                            a["a_probabilities"][MODES.index("direct"), 24:],
                            a["a_probabilities"][MODES.index("domain_direct"), 24:],
                        ),
                        windows=win,
                        affine=affine,
                    )
                )
        s = summarize(rows)
        cases[stem] = rows
        sums[stem] = s
        pr = s["windows"]["full"]["arms"]["direct"]["minus_domain_direct"]
        print(
            stem,
            s["windows"]["full"]["held"],
            pr["held"],
            pr["expected"],
            s["affine"]["domain_direct"],
            flush=True,
        )
    obj = dict(
        code_sha256=sha(Path(__file__)),
        source_sha256=hashes,
        manifest_sha256=sha(mf),
        all_forecast_commitments_checked=4 * 24 * 18 * 192,
        certificate_members=3072,
        three_cell_pairs=[k for k, v in cert.items() if len(v) == 3],
        loss_columns=METRICS,
        seed_sign_tolerance=1e-8,
        rate_denominator="number of original held A hours, including for class contributions",
        interval="paired seed mean plus or minus 1.96 sample standard errors across 24 seeds",
        schedule="synthetic issue and hour keys with no civil date; 24 warm, 192 scored, change at issue 56",
        gain="other published arm loss minus domain_direct loss on exactly the same original held rows",
        summary=sums,
        per_seed=cases,
    )
    (HERE / "primary_controlled.json").write_text(
        json.dumps(obj, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
