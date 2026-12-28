"""Create a fresh issue directory, then score against the published seal."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

from policy import (ARMS, BUDGETS, EDIT, END, FIT, H, N, PRICE, READ, REPEATS,
                    TASKS, WARM, WIDTH, X, issue, require)

ROOT = Path(__file__).resolve().parent
LAWS = {"drift": 1 / 16, "rapid": 1.}
NAMES = [arm + str(b) for b in BUDGETS for arm in ARMS]
EPS = 1e-12


def rng(law, seed, channel):
    return np.random.default_rng([20261228, 22, list(LAWS).index(law), seed, channel])


def teacher(law, seed):
    random = rng(law, seed, 0)
    out = []
    for t in range(END + 1):
        if t == 0 or random.random() < LAWS[law]:
            d = random.standard_normal(3)
            if random.random() < .5:
                d[random.choice(3, size=2, replace=False)] *= .12
            d /= np.linalg.norm(d)
        out.append(random.choice([-1, 1]) * (X @ d))
    return np.array(out)


def inputs(law):
    signal = np.stack([teacher(law, i) for i in range(N)])
    current = signal + np.stack([rng(law, i, 1).standard_normal((END + 1, 8))
                                 for i in range(N)])
    extra = signal[:, :END, None] + np.stack([
        rng(law, i, 2).standard_normal((END, 4, 8)) for i in range(N)])
    return signal, current, extra


def outcomes(law, signal):
    return signal[:, WARM:, None] + np.stack([
        rng(law, i, 3).standard_normal((TASKS, REPEATS, 8)) for i in range(N)])


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save_json(path, data):
    with path.open("x") as out:
        json.dump(data, out, indent=2, sort_keys=True, allow_nan=False)
        out.write("\n")


def save_rows(path, rows):
    with path.open("x", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def check_mirror(data):
    for b in BUDGETS:
        w, f = (NAMES.index(arm + str(b)) for arm in ("W", "F"))
        for array in data[:2]:
            require(np.array_equal(array[w], array[f]), "mirror mismatch")


def receipt(out):
    sources = ["PROTOCOL.md", "policy.py", "study.py"]
    record = dict(sources={s: digest((ROOT / s).read_bytes()) for s in sources},
                  numpy=np.__version__, python=list(sys.version_info[:2]), arms=NAMES,
                  costs=["reads", "edits", "fits", "labels", "adds", "divisions"])
    for law in LAWS:
        record[law] = {key: digest((out / f"{law}-{key}.npy").read_bytes())
                       for key in ("current", "extra", "ids", "pred", "counts")}
    return record


def install(out):
    out.mkdir()
    for law in LAWS:
        _, current, extra = inputs(law)
        outputs = [issue(arm, b, current, extra[:, :, :b]) for b in BUDGETS for arm in ARMS]
        arrays = [np.stack(values) for values in zip(*outputs)]
        check_mirror(arrays)
        for key, values in zip(("current", "extra", "ids", "pred", "counts"),
                               (current, extra, *arrays), strict=True):
            np.save(out / f"{law}-{key}.npy", values, allow_pickle=False)
    save_json(out / "seal.json", receipt(out))


def diagnostic(signal, reset):
    # Conditional on the previous direction, integrate over the next reset.
    v = H @ X / 8
    projection = signal[:, WARM - 1:END] @ H.T / 8
    return .96 * ((1 - reset) * projection ** 2 + reset * (v ** 2).sum(1) / 3) - READ * WIDTH


def summary(values):
    require(values.shape == (N,) and np.isfinite(values).all(), "unpaired data")
    mean = values.mean()
    se = values.std(ddof=1) / np.sqrt(N)
    return dict(mean=mean, se=se, low=mean - 3 * se, high=mean + 3 * se,
                wins=int(sum(values > EPS)), ties=int(sum(abs(values) <= EPS)),
                losses=int(sum(values < -EPS)))


def contrasts(law, metrics):
    rows = []

    def compare(label, terms):
        # Terms are ordered pairs (comparator, challenger).
        delta = sum(metrics[first] - metrics[second] for first, second in terms)
        extra = -delta[:, 3]
        require(np.all(extra == extra[0]), "unequal acquisition")
        threshold = delta[:, 1].mean() * TASKS / extra[0] if extra[0] > 0 else ""
        for col, metric in enumerate(("mse", "free", "bill")):
            rows.append(dict(law=law, contrast=label, metric=metric,
                             **summary(delta[:, col]),
                             break_even=threshold if metric == "free" else ""))

    for b in map(str, BUDGETS):
        for arm in "AGMF":
            compare(f"{arm}{b}-W{b}", [(arm + b, "W" + b)])
        if b != "0":
            for a, c in ("AA", "WW", "AW"):
                compare(f"{a}0-{c}{b}", [(a + "0", c + b)])
            compare(f"gainW-gainA{b}", [("W0", "W" + b), ("A" + b, "A0")])
    return rows


def score(out):
    published = json.loads((ROOT / "seal.json").read_text())
    require(receipt(out) == published == json.loads((out / "seal.json").read_text()),
            "seal mismatch")
    rows, tests, hashes = [], [], {}
    for law, reset in LAWS.items():
        ids, pred, counts = (np.load(out / f"{law}-{key}.npy", allow_pickle=False)
                             for key in ("ids", "pred", "counts"))
        check_mirror((ids, pred))
        signal, current, extra = inputs(law)
        for key, array in (("current", current), ("extra", extra)):
            require(np.array_equal(array, np.load(out / f"{law}-{key}.npy",
                                                 allow_pickle=False)), "input mismatch")
        truth = outcomes(law, signal)
        hashes[law] = digest(truth.tobytes())
        utility = diagnostic(signal, reset)
        best_axis = utility[:, :, :3].max(2)
        best_full = utility.max(2)
        opportunity = (best_full - best_axis).mean(1)
        metrics = {}
        for name, choices, panel, cost in zip(NAMES, ids, pred, counts, strict=True):
            loss = ((panel[:, :, None] - truth) ** 2).mean(axis=(1, 2, 3))
            reads, edits, fits, labels, adds, divisions = cost.T
            free = loss + READ * reads / (TASKS * REPEATS * 8) + (EDIT * edits + FIT * fits) / TASKS
            bill = free + PRICE * labels / TASKS
            metrics[name] = np.column_stack((loss, free, bill, labels))
            chosen = np.take_along_axis(utility, choices[:, :, None], axis=2)[:, :, 0]
            best = best_axis if name[0] in "AG" else best_full
            gap = (best - chosen).mean(1)
            for i in range(N):
                wide = int(sum(WIDTH[choices[i]] > 1))
                rows.append(dict(law=law, seed=i, arm=name, mse=loss[i], free=free[i],
                                 bill=bill[i], reads=reads[i], edits=edits[i], fits=fits[i],
                                 labels=labels[i], adds=adds[i], divisions=divisions[i],
                                 wide=wide, opportunity=opportunity[i], gap=gap[i]))
        tests.extend(contrasts(law, metrics))
    require(len(rows) == N * len(NAMES) * len(LAWS), "missing case")
    criteria = [r for r in tests if r["law"] == "drift" and r["metric"] == "bill"
                and r["contrast"] in ("A1-W1", "A0-W1", "W0-W1")]
    require(len(criteria) == 3, "wrong endpoint")
    decision = ("supported" if all(r["low"] > EPS for r in criteria)
                else "defeated" if any(r["high"] < -EPS for r in criteria)
                else "unresolved")
    save_rows(out / "accounts.csv", rows)
    save_rows(out / "contrasts.csv", tests)
    save_json(out / "result.json", dict(decision=decision, primary=criteria,
                                        service_float64_sha256=hashes))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("issue", "score"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    require(sys.version_info[:2] == (3, 12) and np.__version__ == "2.3.5", "environment")
    (install if args.stage == "issue" else score)(args.directory)
