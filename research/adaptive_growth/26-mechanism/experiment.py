"""Reproducible tune -> issue -> score pipeline. Use a fresh scratch directory."""
import argparse
import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path
from time import process_time

import numpy as np

import policy as model

ROOT = Path(__file__).resolve().parent
SOURCE = ("PROTOCOL.md", "policy.py", "experiment.py", "analytical.json")
LAWS = ("nominal", "null", "weak", "compressed")
DEV, TEST = range(10, 18), range(1000, 1064)
TASKS, REQUESTS = 512, 16
TOL = 1e-12
FIELDS = ("buy", "mode", "route", "gains", "milli")
INPUTS = ("index", "potential", "calibration", "activation")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_text())


def write_json(path, obj):
    with path.open("x") as f:
        json.dump(obj, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")


def csv_out(path, rows):
    with path.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def hashes(folder, names):
    return {k: hashlib.sha256((folder/k).read_bytes()).hexdigest() for k in names}


def tables(law):
    q = Fraction(62 if law == "weak" else 72, 100)
    start = process_time()
    table = model.compile_tables(q)
    elapsed = process_time() - start
    size = sum(a.nbytes for a in (*table[0].values(), *table[1:]))
    return table, {"cpu_seconds": elapsed, "bytes": size}


def draw(law, seeds, channel, kind, *dims):
    def one(seed):
        rng = np.random.default_rng([20261228, 1, 26, LAWS.index(law), seed, channel])
        size = (TASKS, *dims)
        if kind == "uniform":
            return rng.random(size)
        if kind == "normal":
            return rng.standard_normal(size)
        if kind == "index":
            return rng.integers(0, 99, size=size, dtype=np.int16)
        if kind == "sign":
            return rng.integers(0, 2, size=size, dtype=np.int8) * 2 - 1
        raise ValueError(kind)
    return np.stack([one(seed) for seed in seeds])


def latent(law, seeds):
    index = draw(law, seeds, 0, "index")
    p = (index + 1) / 100
    if law == "compressed":
        p = 0.5 + 0.4 * (p - 0.5)
    h = np.where(draw(law, seeds, 1, "uniform") < p, 1, -1).astype(np.int8)
    a = draw(law, seeds, 3, "normal")
    return index, h, np.stack([a, h*a], axis=-1)


def inputs(law, seeds):
    index, h, signal = latent(law, seeds)
    q = {"null": 0.5, "weak": 0.62}.get(law, 0.72)
    potential = np.where(draw(law, seeds, 2, "uniform") < q, h, -h)
    z = signal + draw(law, seeds, 4, "normal", 2)
    x = draw(law, seeds, 5, "sign", REQUESTS)
    return index, potential, z, x


def service(law, seeds, x):
    """Only the development scorer and the post-seal test scorer call this."""
    _, _, signal = latent(law, seeds)
    return (x[..., None] * signal[:, :, None, :]
            + draw(law, seeds, 6, "normal", REQUESTS, 2))


def simulate(rule, schedule, table, observations):
    # The harness mediates access. No policy receives the potential vector.
    index, potential, z, _ = observations
    buy = model.request(schedule, index, table)
    answer = np.where(buy, potential, 0)
    r, mode = model.install(rule, index, answer, table)
    gains, route = model.refit(rule, r, mode, z)
    milli = model.price_milli(rule, buy, route)
    check(np.isfinite(gains).all() and (milli >= 0).all(), "invalid issue")
    return buy, mode, route, gains, milli


def evaluate(panel, x, y):
    buy, _, route, gains, milli = panel
    predictions = gains[:, :, None, :] * x[..., None]
    mse = ((predictions - y) ** 2).mean(axis=(1, 2, 3))
    check(np.isfinite(mse).all(), "nonfinite loss")
    return mse, buy.sum(1), (route != 0).sum(1), milli.sum(1)


def tune(folder):
    folder.mkdir()
    law = "nominal"
    obs = inputs(law, DEV)
    table, setup = tables(law)
    y = service(law, DEV, obs[-1])
    rows, choices, bills, cpu = [], {}, {}, {}
    for rule in model.FAMILIES:
        best = float("inf")
        bills[rule] = 0
        start = process_time()
        for schedule in model.SCHEDULES:
            panel = simulate(rule, schedule, table, obs)
            mse, buys, routes, costs = evaluate(panel, obs[-1], y)
            price = mse + costs / (1000*TASKS)
            for i, seed in enumerate(DEV):
                rows.append(dict(rule=rule, schedule=schedule, seed=seed, mse=mse[i],
                                 buys=buys[i], signs=routes[i], milli=costs[i], price=price[i]))
            bills[rule] += int(costs.sum())
            if price.mean() < best:
                best, choices[rule] = price.mean(), schedule
        cpu[rule] = process_time() - start
    csv_out(folder/"development.csv", rows)
    write_json(folder/"lock.json", dict(source=hashes(ROOT, SOURCE), schedules=choices,
                                       tuning_milli=bills, dev=hashes(folder, ["development.csv"])))
    write_json(folder/"dev_time.json", dict(including_scoring=cpu, setup=setup))
    print("Development lock", choices, bills)


def get_lock(folder):
    locked = read_json(folder/"lock.json")
    check(locked["source"] == hashes(ROOT, SOURCE), "code or protocol changed")
    check(locked["dev"] == hashes(folder, ["development.csv"]), "development changed")
    return locked


def file_keys():
    return ["lock.json"] + [f"{law}_{key}.npy" for law in LAWS for key in INPUTS + FIELDS]


def issue(folder):
    lock = get_lock(folder)
    timings = {}
    for law in LAWS:
        obs = inputs(law, TEST)
        table, setup = tables(law)
        costs, panels = {}, []
        for name in model.METHODS:
            rule, schedule = model.strategy(name, lock["schedules"])
            start = process_time()
            panel = simulate(rule, schedule, table, obs)
            costs[name] = process_time() - start
            if schedule == "hard" and panels:
                check(np.array_equal(panel[0], panels[0][0]), "purchase mismatch")
            if rule == "mirror":
                check(np.array_equal(panel[3], panels[0][3]), "mirror mismatch")
            panels.append(panel)
        timings[law] = dict(cpu_seconds=costs, setup=setup)
        arrays = obs + tuple(np.stack(column) for column in zip(*panels))
        for key, array in zip(INPUTS + FIELDS, arrays, strict=True):
            with (folder/f"{law}_{key}.npy").open("xb") as f:
                np.save(f, array, allow_pickle=False)
    write_json(folder/"issue_time.json", timings)
    write_json(folder/"seal.json", dict(files=hashes(folder, file_keys()), source=lock["source"],
                                         arm_order=model.METHODS, seeds=list(TEST), laws=LAWS))
    print("Issued", hashes(folder, ["seal.json"]))


def band(diff):
    avg = diff.mean()
    se = diff.std(ddof=1) / np.sqrt(len(diff))
    return dict(mean=avg, se=se, lo=avg-3*se, hi=avg+3*se,
                wins=int((diff > TOL).sum()), ties=int((abs(diff) <= TOL).sum()),
                losses=int((diff < -TOL).sum()))


def verdict(b):
    if b["lo"] > TOL:
        return "supported"
    if b["hi"] < -TOL or b["ties"] == len(TEST):
        return "defeated"
    return "inconclusive"


def verify(folder):
    locked = get_lock(folder)
    seal = read_json(folder/"seal.json")
    check(seal == dict(files=hashes(folder, file_keys()), source=locked["source"],
                       arm_order=list(model.METHODS), seeds=list(TEST), laws=list(LAWS)), "seal")
    return locked


def score(folder):
    locked = verify(folder)
    rows, all_laws, target = [], {}, {}
    for law in LAWS:
        def load(key):
            return np.load(folder/f"{law}_{key}.npy", allow_pickle=False)
        for key, generated in zip(INPUTS, inputs(law, TEST), strict=True):
            check(np.array_equal(generated, load(key)), "input replay")
        x = load("activation")
        y = service(law, TEST, x)
        check(y.shape == (len(TEST), TASKS, REQUESTS, 2), "coverage")
        target[law] = hashlib.sha256(y.tobytes()).hexdigest()
        panels = list(zip(*(load(key) for key in FIELDS), strict=True))
        summaries, paid = {}, {}
        for name, panel in zip(model.METHODS, panels, strict=True):
            rule, _ = model.strategy(name, locked["schedules"])
            mse, buys, signs, costs = evaluate(panel, x, y)
            dev = locked["tuning_milli"][rule] if name.endswith("_tuned") else 0
            adjust = dev / (1000 * TASKS * len(TEST))
            deployed = mse + costs / (1000 * TASKS)
            paid[name] = deployed + adjust
            if name == "hard":
                base_mse, base_pre = mse, deployed
            paired = band(paid[name] - paid["hard"])
            summaries[name] = dict(mse=mse.mean(), deploy=deployed.mean(), tuning=adjust,
                                   price=paid[name].mean(), purchases=buys.mean(), signs=signs.mean(),
                                   gains=2*TASKS-signs.mean(), raw=band(mse - base_mse),
                                   deployed=band(deployed-base_pre), paid=paired, verdict=verdict(paired))
            for i, seed in enumerate(TEST):
                rows.append(dict(law=law, method=name, seed=seed, mse=mse[i], buys=buys[i],
                                 signs=signs[i], gains=2*TASKS-signs[i], milli=costs[i],
                                 deploy=deployed[i], tuning=adjust, price=paid[name][i]))
        decisions = {summaries[k]["verdict"] for k in model.METHODS[1:]}
        decision = ("defeated" if "defeated" in decisions else
                    "supported" if decisions == {"supported"} else "inconclusive")
        fraction = summaries["hard"]["purchases"] / TASKS
        cross = 0.02 + summaries["skip"]["paid"]["mean"] / fraction if fraction else None
        all_laws[law] = dict(arms=summaries, joint=decision, break_even=cross,
                             linear_gain=band(paid["linear_skip"]-paid["linear"]))
        print(law, decision, "break-even", cross)
    csv_out(folder/"paired.csv", rows)
    write_json(folder/"summary.json", all_laws)
    write_json(folder/"receipt.json", dict(service_sha256=target, files=hashes(
        folder, ["seal.json", "paired.csv", "summary.json"])))


if __name__ == "__main__":
    stages = {"tune": tune, "issue": issue, "score": score}
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=stages)
    cli.add_argument("directory", type=Path)
    args = cli.parse_args()
    stages[args.stage](args.directory)
