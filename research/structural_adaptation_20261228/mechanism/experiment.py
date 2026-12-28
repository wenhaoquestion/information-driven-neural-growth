"""Run tune, issue and score in separate processes. Use a fresh directory."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import time

import numpy as np

from neuron import (DIRECT, METHODS, REPEATS, TASKS, VIRTUAL, WARM, WIDTH,
                    X, grid, issue, price, resources)

LAWS = ("drift", "stationary", "rapid", "stable", "null", "parity")
DEV, CONF = range(100, 108), range(1000, 1048)
ROOT = Path(__file__).resolve().parent
SOURCES = ("PROTOCOL.md", "neuron.py", "experiment.py")
EPS = 1e-12


def require(ok, why):
    if not ok:
        raise ValueError(why)


def rng(law, seed, channel):
    return np.random.default_rng([13, LAWS.index(law), seed, channel])


def signal(law, seed):
    random = rng(law, seed, 0)
    probability = {"stationary": 0., "rapid": 1.}.get(law, 1 / 16)
    out = []
    for t in range(WARM + TASKS):
        if t == 0 or random.random() < probability:
            d = random.standard_normal(3)
            if random.random() < 0.5:
                d[random.choice(3, size=2, replace=False)] *= 0.12
            d /= np.linalg.norm(d)
        sign = 1 if law == "stable" else random.choice([-1, 1])
        out.append(sign * (X @ d))
        if law == "null":
            out[-1] = np.zeros(8)
        elif law == "parity":
            out[-1] = sign * X.prod(1)
    return np.array(out)


def inputs(law, seeds):
    return np.stack([signal(law, seed) + rng(law, seed, 1).standard_normal((WARM + TASKS, 8))
                     for seed in seeds])


def outcomes(law, seeds):
    return np.stack([signal(law, seed)[WARM:, None, :]
                     + rng(law, seed, 2).standard_normal((TASKS, REPEATS, 8))
                     for seed in seeds])


def loss(pred, truth):
    return ((pred[:, :, None, :] - truth) ** 2).mean(axis=(1, 2, 3))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hashes(directory, names):
    return {name: digest(directory / name) for name in names}


def write(path, data):
    with path.open("x") as out:
        json.dump(data, out, indent=2, sort_keys=True, allow_nan=False)
        out.write("\n")


def read(path):
    return json.loads(path.read_text())


def write_rows(path, rows):
    with path.open("x", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def timed_issue(method, config, data, times):
    start = time.process_time()
    choice, pred, fits = issue(method, config, data)
    counts = resources(method, choice, fits)
    times[method] = times.get(method, 0) + time.process_time() - start
    require(pred.shape == (len(data), TASKS, 8) and np.isfinite(pred).all(), "bad prediction")
    require((counts >= 0).all() and fits <= 127 * (WARM + TASKS), "bad resource count")
    return choice, pred, counts


def tune(folder):
    folder.mkdir()
    times, trials, selected, costs = {}, [], {}, {}
    calibration = inputs("drift", DEV)
    truth = outcomes("drift", DEV)
    for method in METHODS:
        scores = []
        total = np.zeros(3, dtype=int)
        for cfg in grid(method):
            _, pred, counts = timed_issue(method, cfg, calibration, times)
            total += counts.sum(axis=0)
            risk = loss(pred, truth).mean()
            scores.append(risk + price(counts).mean())
            trials.append(dict(method=method, a=cfg[0], blend=cfg[1], shrink=cfg[2],
                               mse=risk, score=scores[-1], reads=counts[:, 0].sum(),
                               edits=counts[:, 1].sum(), fits=counts[:, 2].sum()))
        require(np.isfinite(scores).all(), "bad tuning scores")
        best = grid(method)[np.argmin(scores)]
        selected[method] = selected["wire"] if method in VIRTUAL else best
        costs[method] = total.tolist()
    write_rows(folder / "tuning.csv", trials)
    write(folder / "lock.json", dict(source=hashes(ROOT, SOURCES), config=selected, costs=costs,
                                     tuning=digest(folder / "tuning.csv")))
    write(folder / "tuning_cpu.json", times)
    print("Locked", digest(folder / "lock.json"), selected)


def lock(folder):
    data = read(folder / "lock.json")
    require(data["source"] == hashes(ROOT, SOURCES), "source or protocol changed")
    require(data["tuning"] == digest(folder / "tuning.csv"), "tuning changed")
    return data


def panel_files():
    return ["lock.json"] + [f"{law}_{key}.npy" for law in LAWS
                            for key in ("calibration", "choices", "predictions", "resources")]


def commit_panel(folder):
    locked = lock(folder)
    times = {}
    for law in LAWS:
        calibration = inputs(law, CONF)
        rows = [timed_issue(m, locked["config"][m], calibration, times) for m in METHODS]
        choices, predictions, counts = (np.stack(column) for column in zip(*rows))
        for other in VIRTUAL:
            index = METHODS.index(other)
            require(np.array_equal(predictions[0], predictions[index])
                    and np.array_equal(choices[0], choices[index]), f"{other} mismatch")
        for key, values in zip(("calibration", "choices", "predictions", "resources"),
                               (calibration, choices, predictions, counts)):
            with (folder / f"{law}_{key}.npy").open("xb") as out:
                np.save(out, values, allow_pickle=False)
    write(folder / "issue_cpu.json", times)
    write(folder / "seal.json", dict(source=locked["source"], files=hashes(folder, panel_files()),
                                     methods=METHODS, seeds=list(CONF)))
    print("Sealed", digest(folder / "seal.json"))


def contrast(delta):
    mean = delta.mean()
    se = delta.std(ddof=1) / np.sqrt(len(delta))
    return dict(mean=mean, se=se, lower=mean - 3 * se, upper=mean + 3 * se,
                wins=int(sum(delta > EPS)), ties=int(sum(abs(delta) <= EPS)),
                losses=int(sum(delta < -EPS)))


def decision(summary, names):
    if all(summary[m]["paid"]["lower"] > EPS for m in names):
        return "supported"
    if any(summary[m]["paid"]["upper"] < -EPS for m in names):
        return "defeated"
    return "inconclusive"


def check_seal(folder):
    sealed = read(folder / "seal.json")
    require(sealed["source"] == hashes(ROOT, SOURCES)
            and sealed["files"] == hashes(folder, panel_files())
            and sealed["methods"] == list(METHODS) and sealed["seeds"] == list(CONF),
            "panel does not match seal")


def score(folder):
    locked = lock(folder)
    check_seal(folder)
    rows, report, labels = [], {}, {}
    for law in LAWS:
        choice, predictions, work = [np.load(folder / f"{law}_{k}.npy", allow_pickle=False)
                                     for k in ("choices", "predictions", "resources")]
        require(np.array_equal(inputs(law, CONF), np.load(folder / f"{law}_calibration.npy")),
                "calibration mismatch")
        truth = outcomes(law, CONF)
        labels[law] = hashlib.sha256(truth.tobytes()).hexdigest()
        results = {}
        for m, method in enumerate(METHODS):
            mse = loss(predictions[m], truth)
            tuning = price(np.array(locked["costs"][method])) / len(CONF)
            pre = mse + price(work[m])
            paid = pre + tuning
            require(len(paid) == len(CONF) and np.isfinite(paid).all(), "missing or invalid score")
            if method == "wire":
                base = (mse, pre, paid)
            results[method] = dict(mse=mse.mean(), pre=pre.mean(), score=paid.mean(), tuning=tuning,
                                   work=work[m].mean(0).tolist(), raw=contrast(mse - base[0]),
                                   deployed=contrast(pre - base[1]), paid=contrast(paid - base[2]))
            for i, seed in enumerate(CONF):
                reads, edits, fits = work[m, i]
                rows.append(dict(law=law, method=method, seed=seed, mse=mse[i], reads=reads,
                                 edits=edits, fits=fits, before_tuning=pre[i], score=paid[i]))
        wires = choice[0]
        usage = np.bincount(WIDTH[wires].ravel(), minlength=4)[1:]
        report[law] = dict(results=results, widths=usage.tolist(),
                           events=np.bincount(wires.ravel(), minlength=25).tolist(),
                           direct=decision(results, DIRECT), moment=decision(results, ["mean"]),
                           address=decision(results, ["axis", "indexed"]))
        print(law, *(report[law][k] for k in ("direct", "moment", "address")))
    write_rows(folder / "paired.csv", rows)
    write(folder / "summary.json", report)
    write(folder / "receipt.json", dict(files=hashes(folder, ["seal.json", "paired.csv", "summary.json"]),
                                        service_float64_sha256=labels))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("tune", "issue", "score"))
    cli.add_argument("directory", type=Path)
    args = cli.parse_args()
    {"tune": tune, "issue": commit_panel, "score": score}[args.stage](args.directory)
