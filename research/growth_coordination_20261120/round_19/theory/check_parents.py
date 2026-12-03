"""Reprice actual gated split nominations and their first service from original archives."""

import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime
from math import log
from pathlib import Path

import numpy as np


ROUND = Path(__file__).resolve().parents[1]
GRID = np.array([-1.5, -1, -0.5, -0.25, -0.125, 0, 0.125, 0.25, 0.5, 1, 1.5])
STATES = ("00", "10", "01", "11")
SEEDS = list(range(91900, 91924))
TOL = 3e-8


def near(x, y, tol=TOL):
    assert np.max(abs(np.asarray(x) - np.asarray(y)), initial=0.0) <= tol, (x, y)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def offsets(tree, x):
    if tree[0] == 0:
        return np.full(len(x), GRID[tree[1]])
    return np.where(x[:, tree[1]], offsets(tree[3], x), offsets(tree[2], x))


def predict(tree, block):
    q, x, _ = block
    v = offsets(tree, x)
    e = np.exp(v)
    d = q[:, 1] + q[:, 2]
    z = q[:, 1] * e + q[:, 2]
    return np.column_stack((q[:, 0], d * q[:, 1] * e / z, d * q[:, 2] / z, q[:, 3]))


def losses(p, y, marginal):
    ok = (y >= 0).all(axis=1)
    n, s = y[ok].astype(bool).T
    q = p[ok]
    state = n.astype(int) + 2 * s.astype(int)
    joint = -np.log(q[np.arange(len(q)), state]).sum()
    if marginal:
        pn = np.where(n, q[:, 1] + q[:, 3], q[:, 0] + q[:, 2])
        ps = np.where(s, q[:, 2] + q[:, 3], q[:, 0] + q[:, 1])
        value = -0.5 * (np.log(pn) + np.log(ps)).sum()
    else:
        discord = n != s
        qp = q[discord]
        value = -np.log(qp[np.arange(len(qp)), state[discord]] / (qp[:, 1] + qp[:, 2])).sum()
    return float(value), float(joint)


def replace(tree, path, k):
    if not path:
        assert tree[0] == 0
        return [0, k]
    node = list(tree)
    child = 2 + path[0]
    node[child] = replace(node[child], path[1:], k)
    return node


def historical_parent(rank, data, marginal):
    blocks = [data[b] for b in rank["history_block_ids"]]
    joined = tuple(np.concatenate(x) for x in zip(*blocks))
    old = rank["incumbent_tree"]
    contenders = [replace(old, rank["path"], k) for k in range(len(GRID))]
    vals = [losses(predict(t, joined), joined[2], marginal)[0] for t in contenders]
    new = contenders.index(rank["parent_tree"])
    near(vals[new], rank["parent_history_loss"])
    near(vals[new], min(vals))
    rounded = np.round(vals, 10)
    stay = contenders.index(old)
    winner = stay if rounded[stay] == min(rounded) else int(np.argmin(rounded))
    return new != winner  # surfaces near-ties that differ only across numerical summation orders


def score_triplet(original, trees, block, marginal):
    values, joints = [], []
    for p, t in zip(original, trees, strict=True):
        expected = predict(t, block)
        if p is None:
            p = expected
        else:
            near(p, expected, 2e-13)
        v, j = losses(p, block[2], marginal)
        values.append(v)
        joints.append(j)
    if not marginal:
        near(np.diff(values), np.diff(joints))
    return np.array(values)


def audit_arm(law, seed, delay, arm, data, metadata, shadows, service_panels):
    marginal = arm == "marginal"
    rank = {r["block_id"]: r for r in metadata["rankings"]}
    progress = defaultdict(list)
    for r in metadata["progress"]:
        progress[r["origin"]].append(r)
    services = {s["origin"]: s for s in metadata["split_service"] if s["source"] == "confirmed"}
    rows = []
    for review in metadata["reviews"]:
        if review["edit"] != "split":
            continue
        origin = review["origin"]
        ranks = rank[origin]
        old, fit, split = [review[key] for key in ("incumbent_tree", "parent_tree", "nominee_tree")]
        assert (old, fit, split) == (
            ranks["incumbent_tree"],
            ranks["parent_tree"],
            ranks["winner_tree"],
        )
        qualified = review["reason"] == "upper"
        installed = qualified and not review["terminal"]
        assert (qualified, installed) == (review["qualified"], review["installed"])
        conf = np.zeros(3)
        used = []
        for record in progress[origin]:
            b = record["block_id"]
            if not record["used"]:
                assert record["discarded"] and b in review["discarded_issue_ids"]
                continue
            assert not record["discarded"]
            used.append(b)
            losses3 = score_triplet(shadows(origin, b), (old, fit, split), data[b], marginal)
            near(losses3, [record["incumbent_loss"], record["parent_loss"], record["nominee_loss"]])
            conf += losses3
        assert used == list(range(origin, origin + review["panels_used"]))
        near(conf, [review["incumbent_loss"], review["parent_loss"], review["nominee_loss"]])
        near(conf[0] - conf[2], review["cumulative_gain"])
        near(conf[1] - conf[2], review["split_gain_over_parent"])
        tie = historical_parent(ranks, data, marginal) if qualified else False
        service = None
        if installed:
            b = review["effective_issue_id"]
            rec = services.pop(origin)
            assert b == rec["block_id"] == review["block_id"] + delay
            assert (rec["tree"], rec["parent_tree"]) == (split, fit)
            pfit, psplit = service_panels(origin, b)
            service = score_triplet((None, pfit, psplit), (old, fit, split), data[b], marginal)
            near(service[1:], [rec["parent_loss"], rec["tree_loss"]])
            near(service[1] - service[2], rec["gain_over_parent"])
        else:
            assert review["effective_issue_id"] is None
        rows.append(
            dict(
                law=law,
                seed=seed,
                delay=delay,
                arm=arm,
                origin=origin,
                used=used,
                close=review["block_id"],
                effective=review["effective_issue_id"],
                reason=review["reason"],
                terminal=review["terminal"],
                qualified=qualified,
                installed=installed,
                conf=conf,
                service=service,
                historical_rounding=tie,
            )
        )
    assert not services
    return rows


def controlled():
    folder = ROUND / "prototype/results"
    manifest = json.loads((folder / "controlled.json").read_text())
    runtime = json.loads((folder / "runtime.json").read_text())
    assert (
        runtime["exit_code"] == 0
        and digest(folder / "controlled.json") == runtime["controlled_sha256"]
    )
    assert manifest["seeds"] == SEEDS and manifest["delays"] == [2, 1]
    allrows = []
    for law in manifest["laws"]:
        c = manifest["conditions"][law]
        for name, key in ((c["archive"], "ledgers"), (c["events"], "event_ledgers")):
            assert digest(folder / name) == manifest[key][name]
        with (
            np.load(folder / c["archive"], allow_pickle=False) as a,
            gzip.open(folder / c["events"], "rt") as logstream,
        ):
            for seed, line in zip(SEEDS, logstream, strict=True):
                event = json.loads(line)
                assert event["seed"] == seed

                def get(k):
                    return a[f"seed_{seed}_{k}"]

                q, y, mask = get("bases"), get("labels"), get("feature_masks")
                x = ((mask[..., None] >> np.arange(12)) & 1).astype(bool)
                data = list(zip(q, x, y))
                probs = get("probabilities")
                inc, nom, par, servpar = (
                    get(k)
                    for k in (
                        "shadow_incumbent_probabilities",
                        "shadow_probabilities",
                        "parent_probabilities",
                        "split_service_parent_probabilities",
                    )
                )
                ids, origins = get("split_service_parent_tree_ids"), get("review_origins")
                for di, d in enumerate(manifest["delays"]):
                    meta = event["clocks"][str(d)]["policies"]
                    for key in ("root", "marginal_root", "topology"):
                        assert all(r["edit"] != "split" for r in meta[key]["reviews"])
                    for arm in ("conditional", "marginal", "named"):
                        gi = manifest["search_policies"].index(arm)
                        mi = manifest["policies"].index(arm)

                        def shadows(o, b):
                            assert origins[di, gi, b] == o
                            near(inc[di, gi, b], probs[di, mi, b], 2e-13)
                            return inc[di, gi, b], par[di, gi, b], nom[di, gi, b]

                        def service(o, b):
                            assert ids[di, gi, b] >= 0
                            return servpar[di, gi, b], probs[di, mi, b]

                        allrows.extend(
                            audit_arm(law, seed, d, arm, data, meta[arm], shadows, service)
                        )
    return allrows


def public():
    folder = ROUND / "evaluation"
    if not (folder / "execution_receipt.json").is_file():
        folder = folder / "results"
    receipt = json.loads((folder / "execution_receipt.json").read_text())
    assert receipt["status"] == "passed"
    for file in ("panels.csv.gz", "shadows.csv.gz", "split_service.csv.gz", "issues.jsonl.gz"):
        assert digest(folder / file) == receipt["sha256"][file]
    modes = {"grow": "conditional", "marg_grow": "marginal"}
    data, stamps, served = {}, {}, {}
    byblock = defaultdict(list)
    with gzip.open(folder / "panels.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            t = datetime.fromisoformat(r["timestamp"])
            x = [t.hour >= h for h in range(1, 24)] + [
                t.weekday() < 5,
                t.weekday() == 5,
                t.weekday() == 6,
            ]
            key = (r["clock"], int(r["block"]))
            y = [int(r[n]) if r[n] else -1 for n in ("y_north", "y_south")]
            issued = [[float(r[f"p_{arm}_{s}"]) for s in STATES] for arm in modes]
            byblock[key].append(
                ([float(r[f"p_base_{s}"]) for s in STATES], x, y, r["timestamp"], issued)
            )
    for key, rows in byblock.items():
        q, x, y, t, issued = zip(*rows)
        data[key] = np.array(q), np.array(x), np.array(y)
        stamps[key] = list(t)
        for j, arm in enumerate(modes):
            served[key[0], arm, key[1]] = np.array(issued)[:, j]
    del byblock
    shadow, service = {}, {}
    for filename, columns, store in (
        ("shadows.csv.gz", ("inc", "parent", "nom"), shadow),
        ("split_service.csv.gz", ("parent", "tree"), service),
    ):
        groups = defaultdict(list)
        with gzip.open(folder / filename, "rt") as f:
            for r in csv.DictReader(f):
                if (
                    r["arm"] not in modes
                    or r.get("source", "confirmed") != "confirmed"
                    or not r["parent_00"]
                ):
                    continue
                key = r["clock"], r["arm"], int(r["origin"]), int(r["block"])
                groups[key].append(
                    (r["timestamp"], [[float(r[f"{col}_{s}"]) for s in STATES] for col in columns])
                )
        for key, rows in groups.items():
            ts, probs = zip(*rows)
            assert list(ts) == stamps[key[0], key[3]]
            store[key] = np.array(probs).transpose(1, 0, 2)
            near(store[key][0 if store is shadow else 1], served[key[0], key[1], key[3]], 2e-13)
    paths = defaultdict(lambda: defaultdict(list))
    with gzip.open(folder / "issues.jsonl.gz", "rt") as f:
        for line in f:
            r = json.loads(line)
            for arm in modes:
                m = paths[r["clock"], arm]
                if r["kind"] == "issue" and r["arms"][arm]["ranking"]:
                    m["rankings"].append(r["arms"][arm]["ranking"])
                rel = r["release"].get(arm)
                if rel:
                    for key in ("progress", "review"):
                        if rel[key]:
                            m["reviews" if key == "review" else key].append(rel[key])
                    m["split_service"].extend(rel["split_service"])
            for arm in ("root", "marg_root", "topology"):
                rel = r["release"].get(arm)
                assert not rel or not rel["review"] or rel["review"]["edit"] != "split"
    out = []
    for (clock, arm), meta in paths.items():
        delay = {"delayed": 2, "prompt": 1}[clock]
        blocks = {b: v for (c, b), v in data.items() if c == clock}
        out.extend(
            audit_arm(
                "public",
                0,
                delay,
                modes[arm],
                blocks,
                meta,
                lambda o, b: shadow[clock, arm, o, b],
                lambda o, b: service[clock, arm, o, b],
            )
        )
    return out


def fixture():
    x = np.array([[False], [True], [False], [True]])
    q = np.tile([0.15, 0.3, 0.25, 0.3], (4, 1))
    y = np.array([[0, 1], [1, 0], [0, 0], [-1, 1]])
    panel = q, x, y
    trees = [[0, 5], [0, 6], [1, 0, [0, 1], [0, 9]]]
    for marginal in (False, True):
        p = [predict(t, panel) for t in trees]
        for v in p:
            near(v.sum(axis=1), 1)
        v = score_triplet(p, trees, panel, marginal)
        near(v[0] - v[2], (v[0] - v[1]) + (v[1] - v[2]))
        assert v[1] > v[2]
        good = np.array([True, True, True, False])
        near(losses(p[2][good], y[good], marginal), losses(p[2], y, marginal))


def gain(v):
    s, p, t = v
    return np.array((s - p, p - t, s - t))


def line(*items):
    print("| " + " | ".join(map(str, items)) + " |")


def signs(values):
    v = np.asarray(values)
    positive = int((v > 1e-8).sum())
    negative = int((v < -1e-8).sum())
    return f"{positive}/{len(v) - positive - negative}/{negative}"


def formatted(values):
    return " / ".join(f"{v:.2f}" for v in values)


def stats(rows, field, seeds):
    totals = {}
    for seed in seeds:
        matching = [r[field] for r in rows if r["seed"] == seed and r[field] is not None]
        totals[seed] = np.sum(matching, axis=0) if matching else np.zeros(3)
    total = sum(totals.values(), np.zeros(3))
    seed_gains = np.array([gain(v) for v in totals.values()]).T
    return formatted(total), formatted(gain(total)), " · ".join(signs(v) for v in seed_gains)


def summary(rows, public_only):
    laws = (
        ["public"] if public_only else ["hetero", "uniform", "interaction", "volume", "stationary"]
    )
    arms = ("conditional", "marginal") if public_only else ("conditional", "marginal", "named")
    seeds = [0] if public_only else SEEDS
    sections = []
    for arm in arms:
        for law in laws:
            for delay in (2, 1):
                path = [r for r in rows if (r["law"], r["arm"], r["delay"]) == (law, arm, delay)]
                counts = Counter(r["reason"] for r in path)
                assert set(counts) <= set(("upper", "horizon", "lower", "terminal_censored"))
                approved = [r for r in path if r["qualified"]]
                deployed = [r for r in approved if r["installed"]]
                seedcount = len({r["seed"] for r in deployed})
                confirm = [gain(r["conf"])[1] for r in approved]
                service = [gain(r["service"])[1] for r in deployed]
                sections.append((f"{law} {delay} {arm}", path, approved, deployed))
                line(
                    law,
                    delay,
                    arm,
                    len(path),
                    len(approved),
                    len(deployed),
                    seedcount,
                    sum(r["terminal"] for r in path),
                    counts["terminal_censored"],
                    sum(x <= 1e-8 for x in confirm),
                    sum(x >= log(10) for x in confirm),
                    sum(x <= 1e-8 for x in service),
                )
    print()
    for name, path, approved, deployed in sections:
        for label, field in (("confirm", "conf"), ("service", "service")):
            raw, diff, seed_signs = stats(approved, field, seeds)
            line(name, label, raw, diff, seed_signs)
    if public_only:

        def month(b):
            return f"{2018 + b // 12}-{b % 12 + 1:02d}"

        print()
        for name, path, approved, deployed in sections:
            for r in approved:
                used = ", ".join(month(b) for b in r["used"])
                service = r["service"]
                line(
                    r["delay"],
                    r["arm"],
                    used,
                    month(r["effective"]) if service is not None else "—",
                    formatted(r["conf"]),
                    formatted(gain(r["conf"])),
                    formatted(service) if service is not None else "—",
                    formatted(gain(service)) if service is not None else "—",
                )
    print("History-selection rounding differences:", sum(r["historical_rounding"] for r in rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scope", choices=("both", "controlled", "public", "fixture"), default="both"
    )
    scope = parser.parse_args().scope
    fixture()
    if scope in ("both", "controlled"):
        summary(controlled(), False)
    if scope in ("both", "public"):
        summary(public(), True)
