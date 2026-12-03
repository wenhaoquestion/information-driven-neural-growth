"""Compare gate decisions in independent episodes with real four-block nominations."""

from collections import Counter, defaultdict
import importlib.util
import math
from pathlib import Path
import sys

import numpy as np


ROUND14 = Path(__file__).resolve().parents[2] / "round_14" / "theory"
spec = importlib.util.spec_from_file_location("r14_selection", ROUND14 / "check_selection.py")
selection = importlib.util.module_from_spec(spec)
spec.loader.exec_module(selection)
geom = selection.geometry
sys.path.insert(0, str(ROUND14.parents[1] / "round_15" / "prototype"))
from gate_head import gate_branch
U, V = selection.U, selection.V
HALF_V = geom.ENTRIES.index((geom.V, -.5))
UV = selection.BOTH
WEAK = tuple(sorted((U, HALF_V)))

POLICIES = ("standard", "strict", "increment", "fallback")
SCENARIOS = (
    ("retired, four new", UV, ("V",) * 4, "V", "V"),
    ("retired, two new", UV, ("UV", "UV", "V", "V"), "V", "V"),
    ("coexist, repair half", WEAK, ("UV",) * 4, "UV", "UV"),
    ("repair then retire newer", WEAK, ("UV",) * 4, "UV", "U"),
)


def gate_choices(states, parent, history, fresh):
    rounded = np.round(history, 10)
    row = np.arange(len(history))
    best = rounded.argmin(axis=1)
    opened = rounded[row, best] < rounded[:, parent]
    winner = np.where(opened, best, parent)
    shared = [tuple(sorted(set(s).intersection(states[parent]))) for s in states]
    state_ids = {s: i for i, s in enumerate(states)}
    cut = np.array([state_ids[s] for s in shared])[winner]
    replacement = (cut != parent) & (cut != winner)
    d = fresh[:, parent] - fresh[row, cut]
    a = fresh[row, cut] - fresh[row, winner]
    g = fresh[:, parent] - fresh[row, winner]
    np.testing.assert_allclose(d + a, g, rtol=0., atol=2e-14)
    ordinary = opened & (g >= math.log(10))
    strict = ordinary & (~replacement | (g >= math.log(20)))
    increment = strict & (~replacement | (a >= math.log(10)))
    fallback = replacement & ~increment & (d >= math.log(20))
    choices = [np.where(test, winner, parent) for test in (ordinary, strict, increment)]
    choices.append(np.where(fallback, cut, choices[-1]))
    modes = ("joint", "strict_joint", "separate_no_fallback", "separate")
    for i in row[opened]:
        action = "replace" if replacement[i] else "insert" if cut[i] == parent else "delete"
        ids = {"S": parent, "K": cut[i], "T": winner[i]}
        for mode, chosen in zip(modes, choices):
            branch, _ = gate_branch(mode, action, 64, g[i], d[i], a[i])
            assert ids[branch] == chosen[i]
    return opened, replacement, fallback, choices


def run(draws=8192, batch_size=32):
    rng = np.random.default_rng(151431)
    grids, _ = geom.reduced_risks()
    true_state = {"U": (U,), "UV": UV, "V": (V,)}
    left, right = np.asarray(selection.PAIRS).T
    tables = defaultdict(Counter)
    for start in range(0, draws, batch_size):
        n = min(batch_size, draws-start)
        z = 2*rng.integers(2, size=(n, 5, 64, 12), dtype=np.int8)-1
        h = .65*z[..., 0] + .4*(2*rng.integers(2, size=(n, 5, 64))-1)
        features = z[..., left]*z[..., right]
        u = features[...,geom.EDGE[U]-1]
        v = -features[...,geom.EDGE[V]-1]
        uniform = rng.random(size=h.shape)
        labels = {law: uniform < geom.sigmoid(eta)
                  for law, eta in (("UV", h+u+v), ("V", h+v))}
        scores = {inc: selection.block_offsets(h, features, labels, inc) for inc in (UV, WEAK)}
        if start == 0:
            for inc, (states, losses) in scores.items():
                for law in labels:
                    selection.native_history(z[0], h[0], labels[law][0], inc, states, losses[law][0])
        for name, incumbent, hist_laws, law, service_law in SCENARIOS:
            states, losses = scores[incumbent]
            parent = states.index(incumbent)
            history = sum(losses[p][:, b] for b, p in enumerate(hist_laws))
            opened, repl, fall, choices = gate_choices(states, parent, history, losses[law][:, 4])
            risk = 64*selection.population_risk(grids, service_law, states)
            # The independent service inputs and labels have been integrated out.
            # Count whole-function matches separately from unrelated physical pairs.
            target = true_state[service_law]
            edges = set(geom.EDGE[list(target)])
            foreign = np.array([any(geom.EDGE[e] not in edges for e in s) for s in states])
            exact = np.array([s == target for s in states])
            for policy, chosen in zip(POLICIES, choices):
                paired = risk[choices[0]]-risk[chosen]
                c = tables[(name, policy)]
                c.update(n=n, opens=int(opened.sum()), replacements=int(repl.sum()),
                         cut=int(fall.sum()) if policy=="fallback" else 0,
                         change=int((chosen!=parent).sum()),
                         exact=int(exact[chosen].sum()),
                         foreign=int(foreign[chosen].sum()), gross=(risk[parent]-risk[chosen]).sum(),
                         paired=paired.sum(), paired_sq=np.dot(paired, paired))
    for (name, policy), c in tables.items():
        assert 0 <= c["cut"] <= c["replacements"] <= c["opens"] <= c["n"] == draws
        mean = c["paired"]/draws
        se = math.sqrt(max(0., c["paired_sq"]-draws*mean*mean)/(draws*(draws-1)))
        print(f'{name:25} {policy:9} {c["opens"]:5} {c["replacements"]:5} {c["cut"]:5}'
              f' {c["change"]:5} {c["exact"]:5} {c["foreign"]:5}'
              f' {c["gross"]/draws:9.5f} {mean:9.5f} {se:8.5f}')
    for name in (s[0] for s in SCENARIOS):
        std, strict, inc, fb = [tables[name, p] for p in POLICIES]
        assert std["change"] >= strict["change"] >= inc["change"]
        assert fb["change"] == inc["change"]+fb["cut"]
    for policy in POLICIES:
        a, b = [tables[(SCENARIOS[i][0], policy)] for i in (2, 3)]
        assert all(a[key] == b[key] for key in ("opens","replacements","cut","change"))
    return tables


if __name__ == "__main__":
    print("Counts over 8192 episodes per row. Nats saved on an independent 64-row service block.")
    print("scenario policy opens replacements fallback changed exact foreign saved-from-S saved-vs-standard paired-MC-SE")
    run()
