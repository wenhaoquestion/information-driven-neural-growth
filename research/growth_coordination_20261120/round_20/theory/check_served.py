"""Price frozen R20 service on its issued hours and on the balanced generator."""

import argparse
import gzip
import hashlib
import json
from itertools import product
from pathlib import Path

import numpy as np

from channels import GRID, channel, expected_losses, registered


OUT = Path(__file__).resolve().parents[1] / "prototype/results"
ARMS = (
    "base",
    "warm_root",
    "warm_tree",
    "cc",
    "co",
    "oc",
    "oo",
    "root_cc",
    "root_oo",
    "immediate_oo",
)
FIELDS = (
    "mean_b",
    "mean_projection",
    "projection_match",
    "nonzero",
    "true_b_match",
    "correct_sign",
    "wrong_direction",
    "tied_direction",
    "bias",
    "absolute_error",
    "fit",
    "capacity",
    "regret",
    "aggregate",
    "base_gain",
    "population_fit",
    "population_capacity",
)
FEATURES = np.arange(4096, dtype=np.int16)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def best(values):
    idx = np.argmin(np.round(values, 12))
    return 5 if round(values[idx] - values[5], 12) == 0 else idx


def projections(law, mask):
    name = "heterogeneous" if law == "hetero" else law
    theta, _, h, a = registered(name)
    kernel = channel("outage" if mask == "random" else mask)
    allrisk = [expected_losses(theta, registered(name, b)[1], kernel) for b in GRID]
    vals = {
        obj: np.array([u[obj] for u in allrisk]) for obj in ("complete_only", "observed", "latent")
    }
    truth = a if law == "hetero" else np.zeros_like(a)
    matched = np.array([np.flatnonzero(GRID == v)[0] for v in truth])
    vals["latent"] -= vals["latent"][
        matched, np.arange(len(a))
    ]  # remove best common-aggregate risk
    out = {}
    for nh, na in product((-1, 0, 1), repeat=2):
        which = ((nh == 0) | (h == nh)) & ((na == 0) | (a == na))
        risk = {k: v[:, which].mean(axis=1) for k, v in vals.items()}
        out[nh, na] = (best(risk["complete_only"]), best(risk["observed"]), risk["latent"])
    return out


def leaf_tables(tree, coordinates, pop):
    table = np.empty((4, len(FEATURES)), dtype=np.uint8)
    risk = np.zeros(2)
    count = 0

    def walk(node, path):
        nonlocal count
        if node[0] == 1:
            j = node[1]
            assert j not in path
            walk(node[2], dict(path) | {j: -1})
            walk(node[3], dict(path) | {j: 1})
            return
        selected = np.ones(len(FEATURES), dtype=bool)
        for j, sign in path.items():
            selected &= ((FEATURES >> j) & 1) == (sign == 1)
        cc, oo, latent = pop[path.get(coordinates["H"], 0), path.get(coordinates["A"], 0)]
        k = node[1]
        table[:, selected] = np.array((k, count, cc, oo), dtype=np.uint8)[:, None]
        weight = 2.0 ** -len(path)
        risk[:] += weight * np.array((latent[k] - min(latent), min(latent)))
        count += 1

    walk(tree, {})
    assert 1 <= count <= 4 and min(risk) > -1e-12
    return table, risk


def fixed_design(grid, leaves):
    """Exact grid optimum for the fixed issued partitions on their 64 covariate rows."""
    total = np.zeros(leaves.shape[:-1])
    for leaf in range(4):
        in_leaf = leaves == leaf
        sums = np.einsum("gbi,dabi->gdab", grid, in_leaf, optimize=True)
        total += sums.min(axis=0)
    return total


def analyze(get, event, manifest, pop):
    sel = slice(56, 216)
    law = event["law"]
    pidx = [manifest["policies"].index(a) for a in ARMS]
    q, theta, features, truth_b = (
        get(k)[sel] for k in ("bases", "true_probabilities", "feature_masks", "true_offsets")
    )
    probs, ids = get("probabilities")[:, pidx, sel], get("tree_ids")[:, pidx, sel]
    expected = get("expected_losses")[:, pidx, sel]
    np.testing.assert_allclose(expected, -(theta * np.log(probs)).sum(axis=-1), rtol=0, atol=3e-13)
    unique, local = np.unique(ids, return_inverse=True)
    local = local.reshape(ids.shape)
    assert min(unique) >= 0
    catalog = event["tree_catalog"]
    tables, risk = zip(*(leaf_tables(catalog[int(i)], event["coordinates"], pop) for i in unique))
    tables = np.array(tables)

    def gather(col):
        return tables[local[..., None], col, features]

    idx, leaves, pc, po = (gather(j) for j in range(4))
    # pc/po here are post-change population targets even for warm-commissioned controls.
    use_obs = np.array([a in ("oc", "oo", "root_oo", "immediate_oo") for a in ARMS])[
        None, :, None, None
    ]
    target = np.where(use_obs, po, pc)
    b, tgt = GRID[idx], GRID[target]
    d = theta[..., 1] + theta[..., 2]
    s = theta[..., 1] / d
    pred = probs[..., 1] / (probs[..., 1] + probs[..., 2])
    odds = q[..., 1] / q[..., 2]
    grid_s = 1 / (1 + 1 / (odds[None] * np.exp(GRID)[:, None, None]))
    block = np.arange(len(q))[:, None]
    row = np.arange(q.shape[1])
    wanted = (
        2 * ((features >> event["coordinates"]["A"]) & 1).astype(int) - 1
        if law == "hetero"
        else np.zeros_like(truth_b)
    )
    np.testing.assert_array_equal(truth_b, wanted)
    np.testing.assert_allclose(s, 1 / (1 + 1 / (odds * np.exp(truth_b))), rtol=0, atol=7e-15)
    np.testing.assert_allclose(pred, grid_s[idx, block, row], rtol=0, atol=7e-15)
    np.testing.assert_allclose(
        probs[..., [0, 3]],
        np.broadcast_to(q[..., [0, 3]], probs[..., [0, 3]].shape),
        rtol=0,
        atol=2e-15,
    )
    direction_risk = d * (s * np.log(s / grid_s) + (1 - s) * np.log((1 - s) / (1 - grid_s)))
    reg = direction_risk[idx, block, row].sum(axis=-1)
    cap = fixed_design(direction_risk, leaves) if law == "hetero" else np.zeros_like(reg)
    fit = reg - cap
    assert cap.min() > -1e-10 and fit.min() > -1e-10
    agg = ((theta * np.log(theta)).sum(axis=-1) + expected[:, 0] - direction_risk[5]).sum(axis=-1)
    np.testing.assert_allclose(
        expected.sum(axis=-1) + (theta * np.log(theta)).sum(axis=(-1, -2)),
        reg + agg[:, None],
        rtol=0,
        atol=1e-12,
    )
    pop_risk = np.array(risk)[local] * 64
    fav = np.sign(s - 0.5)
    mean = lambda x: x.mean(axis=(-1, -2))
    out = (
        mean(b),
        mean(tgt),
        mean(idx == target),
        mean(b != 0),
        mean(b == truth_b),
        mean(b * truth_b > 0),
        mean(fav * (pred - 0.5) < -1e-12),
        mean(abs(pred - 0.5) < 1e-12),
        mean(d * (pred - s)) / d.mean(),
        mean(d * abs(pred - s)) / d.mean(),
        fit.mean(axis=-1),
        cap.mean(axis=-1),
        reg.mean(axis=-1),
        np.broadcast_to(agg.mean(axis=-1)[:, None], reg.shape[:2]),
        (direction_risk[5].sum(axis=-1) - reg).mean(axis=-1),
        pop_risk[..., 0].mean(axis=-1),
        pop_risk[..., 1].mean(axis=-1),
    )
    return {field: value for field, value in zip(FIELDS, out, strict=True)}


def fixture():
    coord = {"H": 0, "A": 1}
    pop = projections("hetero", "random")
    correct = [1, 1, [0, 1], [0, 9]]
    t, r = leaf_tables(correct, coord, pop)
    assert max(abs(r)) < 1e-12
    assert np.array_equal(t[0], t[2]) and np.array_equal(t[0], t[3])
    _, loss = leaf_tables([0, 5], coord, pop)
    assert loss[0] < 1e-12 and 3.35 < 64 * loss[1] < 3.36
    grid = np.array([[[1.0, 0.0, 2.0]], [[0.0, 3.0, 1.0]]])
    masks = np.array([[[[0, 1, 0]]]])
    assert fixed_design(grid, masks).item() == 1
    for mask in ("random", "complete", "observed_north", "hidden_south"):
        for law in ("stationary", "volume"):
            for _, _, risks in projections(law, mask).values():
                assert np.argmin(risks) == 5


def label_counts(v):
    return "/".join(map(str, ((v < -1e-8).sum(), (abs(v) <= 1e-8).sum(), (v > 1e-8).sum())))


def run():
    receipt = json.loads((OUT / "runtime.json").read_text())
    manifest = json.loads((OUT / "controlled.json").read_text())
    assert receipt["exit_code"] == 0 and receipt["controlled_sha256"] == sha(
        OUT / "controlled.json"
    )
    assert receipt["freeze_sha256"] == sha(OUT.parent / "freeze.json") == manifest["freeze_sha256"]
    assert manifest["seeds"] == list(range(92000, 92024)) and manifest["delays"] == [2, 1]
    assert manifest["phase_ranges"]["changed"] == [56, 216]
    np.testing.assert_array_equal(GRID, manifest["leaf_offsets"])
    print(
        "law",
        "mask",
        "delay",
        "arm",
        *FIELDS,
        "paired_oo_minus_cc_regret_lower/tie/higher",
        sep="\t",
        flush=True,
    )
    for stem, item in manifest["conditions"].items():
        law, mask = item["law"], item["scenario"]
        pop = projections(law, mask)
        arr, events = OUT / item["archive"], OUT / item["events"]
        assert (
            sha(arr) == manifest["ledgers"][arr.name]
            and sha(events) == manifest["event_ledgers"][events.name]
        )
        perseed = []
        with np.load(arr, allow_pickle=False) as npz, gzip.open(events, "rt") as f:
            for seed, line in zip(manifest["seeds"], f, strict=True):
                event = json.loads(line)
                assert (event["seed"], event["law"], event["scenario"]) == (seed, law, mask)
                vals = analyze(lambda k: npz[f"seed_{seed}_{k}"], event, manifest, pop)
                perseed.append(vals)
        v = {field: np.array([s[field] for s in perseed]) for field in FIELDS}
        for j, delay in enumerate(manifest["delays"]):
            df = v["regret"][:, j, ARMS.index("oo")] - v["regret"][:, j, ARMS.index("cc")]
            for i, arm in enumerate(ARMS):
                print(
                    law,
                    mask,
                    delay,
                    arm,
                    *(f"{v[field][:, j, i].mean():.7f}" for field in FIELDS),
                    label_counts(df) if arm == "oo" else "-",
                    sep="\t",
                )
        print("", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", action="store_true")
    args = parser.parse_args()
    fixture()
    if not args.fixture:
        run()
