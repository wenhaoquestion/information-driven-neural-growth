"""Paired second-stage optimization of a width-one to width-two split."""
import argparse
import csv
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import resource
from statistics import mean, median, stdev
import sys
import time

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / "neuron" / "run.py"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("immediate_pilot", REFERENCE)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
np = base.np
X = base.X
HALF = 200


def optimize(initial, counts, ones, state=None):
    """Advance one 200-step segment; explicit states allow a continuous baseline."""
    params = initial.copy()
    if state is None:
        m, s, start = np.zeros_like(params), np.zeros_like(params), 0
    else:
        prev_m, prev_s, start = state
        m, s = prev_m.copy(), prev_s.copy()
    n = counts.sum()
    for step in range(start + 1, start + HALF + 1):
        mid = np.tanh(X @ params[:-2])
        logits = mid @ params[-2] + params[-1, 0]
        residual = (counts * base.logistic(logits) - ones) / n
        grad = np.zeros_like(params)
        grad[:-2] = X.T @ (residual[:, None] * params[-2] * (1.-mid**2))
        grad[-2] = residual @ mid
        grad[-1, 0] = residual.sum()
        m = .9 * m + .1 * grad
        s = .999 * s + .001 * grad**2
        params -= .025 * (m / (1.-.9**step)) / (np.sqrt(s / (1.-.999**step)) + 1e-8)
    return params, (m, s, start + HALF)


def children(parent, direction, amplitude):
    result = np.repeat(parent, 2, axis=1)
    result[:-2, 0] += amplitude * direction
    result[:-2, 1] -= amplitude * direction
    result[-2] *= .5
    return result


def experiment(seed, smoke):
    streams = np.random.SeedSequence([20261120, 1, seed]).spawn(4)
    fit_rng, parent_rng, wide_rng, random_rng = map(np.random.default_rng, streams)
    oracle = np.array([1.6, 0., 0., 0., 0., .35, 4., -.2])[:, None]
    teacher = base.split(oracle, np.eye(X.shape[1])[1], 2.4)
    p = base.logistic(teacher)
    counts, ones = base.histogram(*base.sample(fit_rng, p, base.FIT_N))
    assert counts.sum() == 1024
    risk = lambda model: base.loss(base.forward(model), p).mean()
    parent, _ = optimize(base.make_init(parent_rng, 1), counts, ones)
    mid = np.tanh(X @ parent[:-2, 0])
    residual = (counts * base.logistic(base.forward(parent)) - ones) / counts.sum()
    weights = residual * parent[-2, 0] * (-2. * mid * (1. - mid**2))
    eigen, v = np.linalg.eigh(X.T @ (weights[:,None] * X))
    noise = random_rng.normal(size=X.shape[1])
    noise /= np.linalg.norm(noise)
    row = dict(seed=seed, n_labels=int(counts.sum()), n_positive=int(ones.sum()),
               bayes=base.loss(teacher, p).mean(), lambda_min=eigen[0], parent_200=risk(parent))
    for method, direction, amp in (("spectral", v[:, 0], .8), ("random", noise, .8), ("clone", noise, 0.)):
        split = children(parent, direction, amp)
        assert np.array_equal(base.forward(split), base.split(parent, direction, amp))
        row[f"{method}_immediate"] = risk(split)
        fitted, _ = optimize(split, counts, ones)
        row[f"{method}_final"] = risk(fitted)
        if method == "clone":
            assert abs(row["clone_immediate"]-row["parent_200"]) < 1e-13
            assert np.allclose(fitted[:-1,0], fitted[:-1,1], atol=1e-12, rtol=0.)
    narrow, _ = optimize(parent, counts, ones)
    row["narrow_reset_final"] = risk(narrow)
    wide_init = base.make_init(wide_rng, 2)
    wide_200, wide_state = optimize(wide_init, counts, ones)
    wide_continuous, _ = optimize(wide_200, counts, ones, state=wide_state)
    wide_reset, _ = optimize(wide_200, counts, ones)
    row["wide_200"] = risk(wide_200)
    row["wide_continuous_final"] = risk(wide_continuous)
    row["wide_reset_final"] = risk(wide_reset)
    if smoke:
        reference = base.train(wide_init, counts, ones)
        assert np.array_equal(reference, wide_continuous)
        assert np.allclose(p, base.logistic(
            2.*(np.tanh(1.6*X[:,0]+.35+2.4*X[:,1])+np.tanh(1.6*X[:,0]+.35-2.4*X[:,1]))-.2))
    assert min(v for k,v in row.items() if k.endswith(("immediate","final","200"))) >= row["bayes"] - 2e-14
    return row


def compare(rows, first, second):
    differences = [float(r[first]-r[second]) for r in rows]
    avg = mean(differences)
    se = stdev(differences) / len(differences)**.5
    return dict(first=first, second=second, mean=avg, paired_mc_se=se, median=median(differences),
                descriptive_95_t31=[avg-2.039513446396408*se, avg+2.039513446396408*se],
                negative=sum(d < 0 for d in differences), positive=sum(d > 0 for d in differences),
                ties=sum(d == 0 for d in differences))


def summarize(rows):
    assert [r["seed"] for r in rows] == list(range(40000,40032))
    other = ["wide_continuous_final", "random_final", "wide_reset_final", "clone_final", "narrow_reset_final"]
    comps = {"spectral_minus_"+key:compare(rows,"spectral_final",key) for key in other}
    comps["spectral_immediate_minus_final"] = compare(rows,"spectral_immediate","spectral_final")
    comps["wide_reset_minus_continuous"] = compare(rows,"wide_reset_final","wide_continuous_final")
    return dict(n=len(rows), means={key:mean(r[key] for r in rows) for key in rows[0] if key not in ("seed","n_positive","n_labels")},
                paired=comps)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["smoke","run"])
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    smoke = args.stage == "smoke"
    start = time.perf_counter()
    with base.LOCK.open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        seeds = [50117] if smoke else range(40000, 40032)
        rows = [experiment(seed, smoke) for seed in seeds]
        if not smoke:
            with (args.out/"per_seed.csv").open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
            (args.out/"summary.json").write_text(json.dumps(summarize(rows), indent=2)+"\n")
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024**2 if sys.platform == "darwin" else 1024)
        seconds = time.perf_counter() - start
        receipt = dict(stage=args.stage, seeds=len(rows), seconds=seconds, peak_rss_mib=peak,
                       python=platform.python_version(), numpy=np.__version__,
                       sha256={f.name if f != REFERENCE else "previous_pilot_run.py":
                            hashlib.sha256(f.read_bytes()).hexdigest() for f in (HERE/"DESIGN.md",Path(__file__),REFERENCE)})
        (args.out/f"{args.stage}_receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
        print(json.dumps(receipt))
        assert peak <= 128 and seconds <= (30 if smoke else 270)


if __name__ == "__main__":
    main()
