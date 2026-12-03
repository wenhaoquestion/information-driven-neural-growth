"""Independent endpoint reconstruction and depth ablation for the locked bank study.

The exploratory additive model uses a fixed three-coordinate FTRL correction
per C route, with intercept and signed parity bits, applied to the same base
logit. Both fits update throughout warm-up and deployment (alpha .2, beta 1,
L1 0, L2 1). The depth ablation commits the original warm C split throughout.
"""
from dataclasses import dataclass
import json
import math
from pathlib import Path
import random
import statistics

import numpy as np


HERE = Path(__file__).resolve().parent
WARM, N = 288, 4096
TOTAL = WARM + N
SEEDS = range(84600, 84624)
LOG2 = math.log(2.)
COARSE = np.arange(-2, 3)
FINE = np.linspace(-2, 2, 33)


class FTRL:
    def __init__(self, size):
        self.n, self.z, self.w = ([0.] * size for _ in range(3))

    def score(self, features):
        return sum(self.w[j] * value for j, value in features)

    def update(self, features, p, y):
        for j, value in features:
            g = (p - y) * value
            new = self.n[j] + g*g
            self.z[j] += g - (math.sqrt(new) - math.sqrt(self.n[j])) / .2 * self.w[j]
            self.n[j] = new
            self.w[j] = -self.z[j] / ((1 + math.sqrt(new)) / .2 + 1)


def stream(seed, condition):
    rng = random.Random(seed)
    base = FTRL(9)
    additive = (FTRL(3), FTRL(3))
    records = []
    additive_loss = 0.
    for k in range(TOTAL):
        if k < WARM:
            c = k % 2
            x = [(k // 2**i) % 2 for i in range(1, 5)]
        else:
            c = rng.getrandbits(1)
            x = [rng.getrandbits(1) for _ in range(4)]
        a, b = x[0] ^ x[1], x[2] ^ x[3]
        active = [(0, 1)] + [(1 + 2*j + v, 1) for j,v in enumerate(x)]
        linear = base.score(active)
        q = 1 / (1 + math.exp(-linear))
        context = [(0, 1), (1, 2*a-1), (2, 2*b-1)]
        p_add = 1 / (1 + math.exp(-linear - additive[c].score(context)))
        if k < WARM:
            y = c if k < 32 else ((k // 32) % 2) ^ c ^ a ^ b
        else:
            g = 2*(a+b-1) if condition == "nested" else 2*a-1 if condition == "one_step" else 0
            eg = math.exp(g)
            y = int(rng.random() < q*eg/(1-q+q*eg))
            additive_loss -= math.log(p_add) if y else math.log1p(-p_add)
        records.append((linear, c, a, b, y, *x))
        base.update(active, q, y)
        additive[c].update(context, p_add, y)
    array = np.asarray(records)
    bits, y = array[:,1:4].astype(int), array[:,4].astype(int)
    def increments(grid):
        return -np.logaddexp(0, (1 - 2*y[:,None])*(array[:,0,None] + grid))
    return bits, increments(COARSE), increments(FINE), additive_loss, array[:,5:].astype(int)


def marginal(scores):
    return np.logaddexp.reduce(scores, axis=-1) - math.log(5)


@dataclass
class Node:
    rows: np.ndarray
    inherited: np.ndarray
    cut: int
    event: tuple | None
    children: list


class Replay:
    def __init__(self, seed, condition):
        self.bits, self.ell, self.fine, self.additive_loss, self.raw = stream(seed, condition)
        self.events = []
        root = self.node("", np.arange(TOTAL), np.zeros(5))
        assert root.event == (32, 0)
        self.routes = root.children

    def main_effect_probe(self):
        # Exploratory detector diagnostic: start a fresh six-candidate test in
        # each fixed C route at the cut. Keep scoring each bit for all visits.
        # The planted law varies within a side, so a crossing is a description
        # of association relative to the fitted q on this path.
        flags = np.zeros(6, dtype=bool)
        threshold = math.log(6 * 2 * 2 * 3 / .05)
        candidates = np.column_stack((self.raw, self.bits[:,1:]))
        for c in (0,1):
            rows = np.flatnonzero(self.bits[WARM:,0] == c) + WARM
            n = np.arange(1, len(rows)+1)
            null = self.fine[rows].cumsum(axis=0).max(axis=1) + n/2048
            for j, bit in enumerate(candidates[rows].T):
                n1 = bit.cumsum()
                eligible = np.minimum(n1, n-n1) >= 16
                score = sum(marginal((self.ell[rows]*(bit == s)[:,None]).cumsum(axis=0)) for s in (0,1))
                flags[j] |= np.any(eligible & (score-null >= threshold))
        return flags

    def node(self, address, rows, inherited):
        bits, ell = self.bits[rows], self.ell[rows]
        n = np.arange(1, len(rows)+1)
        depth = len(address)
        threshold = math.log(3*2**depth*(depth+1)*(depth+2)/.05)
        null = self.fine[rows].cumsum(axis=0).max(axis=1) + n/2048
        winner = None
        for j, side in enumerate(bits.T):
            n1 = side.cumsum()
            eligible = np.minimum(n1, n-n1) >= 16
            if not eligible.any():
                continue
            score = sum(marginal(np.cumsum(ell*(side == s)[:,None], axis=0)) for s in (0,1)) - null
            hits = np.flatnonzero(eligible & (score >= threshold))
            if hits.size:
                i = int(hits[0])
                candidate = (i, -score[i], j)
                if winner is None or candidate < winner:
                    winner = candidate
        cut = int(np.searchsorted(rows, WARM))
        out = Node(rows, inherited, cut, None, [])
        if winner is not None:
            i, _, j = winner
            hit = int(rows[i])+1
            out.event = (hit, j)
            self.events.append((hit, address, j))
            before, after = rows[:i+1], rows[i+1:]
            for s in (0,1):
                initial = self.ell[before[self.bits[before,j] == s]].sum(axis=0)
                out.children.append(self.node(address + str(s), after[self.bits[after,j] == s], initial))
        return out

    def bank(self, node, until):
        # Joint likelihood from the cut (or node birth) through this endpoint.
        before = node.rows[:node.cut]
        obs = node.rows[:np.searchsorted(node.rows, until)]
        ell, bits = self.ell, self.bits
        def joint(init, prefix, complete):
            return marginal(init + ell[complete].sum(axis=0)) - marginal(init + ell[prefix].sum(axis=0))
        single = joint(node.inherited, before, obs)
        models = [single - LOG2]
        for j in range(3):
            split = sum(joint(0., before[bits[before,j] == s], obs[bits[obs,j] == s]) for s in (0,1))
            models.append(split - math.log(6))
        return float(np.logaddexp.reduce(models)), float(single)

    def score(self, node, until, budget):
        full, _ = self.bank(node, until)
        if not budget or node.event is None or until <= node.event[0]:
            return full, full  # local and hard predictive log joints
        hit, _ = node.event
        prefix, _ = self.bank(node, hit)
        local, hard = np.sum([self.score(child, until, budget-1) for child in node.children], axis=0)
        return prefix + np.logaddexp(full-prefix, local) - LOG2, prefix + hard

    def all(self, until):
        def loss(depth):
            return -np.sum([self.score(route, until, depth) for route in self.routes], axis=0)
        f, _ = loss(0)
        level1, _ = loss(1)
        local, hard = loss(2)
        joint = 0.
        for c,a,b in np.ndindex(2,2,2):
            rows = np.flatnonzero((self.bits == [c,a,b]).all(axis=1))
            post = rows[rows < until]
            pre = rows[rows < WARM]
            joint += marginal(self.ell[pre].sum(axis=0)) - marginal(self.ell[post].sum(axis=0))
        return dict(fixed=f, only_first_level=level1, local=local, hard=hard,
                    frozen=-sum(self.bank(n, until)[1] for n in self.routes),
                    ftrl=-self.ell[WARM:until,2].sum(), joint=joint,
                    global_mix=LOG2 - float(np.logaddexp(-hard, -f)))


def results():
    all_paths = {}
    for condition in ("nested", "one_step", "null"):
        paths = []
        for seed in SEEDS:
            model = Replay(seed, condition)
            events = sorted(model.events)
            assert events[0] == (32, "", 0) and all(t > WARM for t, _, _ in events[1:])
            first = next((t for t,_,_ in events[1:]), TOTAL)
            nested = next((t for t,s,_ in events[1:] if len(s) > 1), TOTAL)
            early, middle, total = [model.all(t) for t in (first, nested, TOTAL)]
            d0, d1, d2 = [x["local"]-x["fixed"] for x in (early, middle, total)]
            assert abs(d0) < 1e-8
            attr = dict(through_first=d0, through_first_nested=d1-d0, after_first_nested=d2-d1,
                        first_level=total["only_first_level"]-total["fixed"],
                        deeper_levels=total["local"]-total["only_first_level"],
                        local_minus_fixed=d2, local_minus_joint=total["local"]-total["joint"],
                        local_minus_additive=total["local"]-model.additive_loss)
            paths.append(dict(seed=seed, events=events, scores=total, attribution=attr,
                              additive_loss=model.additive_loss, probe=model.main_effect_probe()))
        print(condition, {k: round(float(statistics.mean(p["attribution"][k] for p in paths)), 6)
                          for k in paths[0]["attribution"]}, flush=True)
        print("Fresh per-bit crossing counts X1,X2,X3,X4,A,B:",
              np.sum([p["probe"] for p in paths], axis=0).tolist())
        all_paths[condition] = paths
    return all_paths


def verify(paths):
    saved = json.loads((HERE.parent / "prototype" / "results.json").read_text())["conditions"]
    max_error = 0.0
    for condition, group in paths.items():
        for row, calc in zip(saved[condition]["seeds"], group, strict=True):
            assert row["seed"] == calc["seed"]
            assert [(e["sample"], e["address"], e["feature"]) for e in row["events"]] == calc["events"]
            for arm in ("ftrl","fixed","frozen","hard","local","global","joint"):
                key = "global_mix" if arm == "global" else arm
                max_error = max(max_error, abs(row["loss"][arm] - calc["scores"][key]))
    assert max_error < 1e-7
    print(f"Verified {len(SEEDS)*len(paths)} event histories and seven arm totals; maximum error {max_error:.3g}.")


def standardized_margins():
    # Holding q at .5 removes learned raw-bit differences in the adaptive base.
    design = list(np.ndindex(2,2,2,2))
    rows = []
    for x1,x2,x3,x4 in design:
        a, b = x1 ^ x2, x3 ^ x4
        p = 1 / (1 + math.exp(-2*(a+b-1)))
        rows.append(([x1,x2,x3,x4,a,b], p))
    return [statistics.mean(p for bits,p in rows if bits[j])
            - statistics.mean(p for bits,p in rows if not bits[j]) for j in range(6)]


if __name__ == "__main__":
    print("Nested risk margins at q=.5 for X1,X2,X3,X4,A,B:", standardized_margins())
    verify(results())
