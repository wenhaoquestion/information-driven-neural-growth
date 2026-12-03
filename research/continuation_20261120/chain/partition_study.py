"""Full partition menus, with log risks to handle tiny positive cells."""
import argparse
import itertools
import json
import math
from pathlib import Path

import mpmath as mp
import numpy as np

HERE = Path(__file__).resolve().parent


class Menus:
    def __init__(self, nrows):
        self.n = nrows
        groups = {(1,)}
        for i in range(1, nrows):
            new = set()
            bit = 1 << i
            for blocks in groups:
                new.add(tuple(sorted((*blocks, bit))))
                for j, block in enumerate(blocks):
                    new.add(tuple(sorted((*blocks[:j], block | bit, *blocks[j+1:]))))
            groups = new
        self.parts = {k: sorted(b for b in groups if len(b) == k)
                      for k in range(1, nrows + 1)}
        self.masks = {k: np.asarray(layer, dtype=np.int32)
                      for k, layer in self.parts.items()}
        self.parents = {}
        for k in range(2, nrows):
            coarse_index = {p: i for i, p in enumerate(self.parts[k-1])}
            def parent_indices(blocks):
                for i, j in itertools.combinations(range(k), 2):
                    other = [b for h, b in enumerate(blocks) if h != i and h != j]
                    yield coarse_index[tuple(sorted((*other, blocks[i] | blocks[j])))]
            self.parents[k] = np.array([list(parent_indices(p)) for p in self.parts[k]],
                                       dtype=np.int32)

    def solve(self, cell_logs, hold_at):
        end = self.n - 1
        risk = {k: np.logaddexp.reduce(cell_logs[self.masks[k]], axis=1)
                for k in range(2, end+1)}
        opt = {k: float(v.min()) for k, v in risk.items()}
        price = {k: v - opt[k] for k, v in risk.items()}
        edges = {k: float(np.maximum(price[k][self.parents[k+1]].min(axis=1),
                                     price[k+1]).min()) for k in range(2, end)}

        def best(holding):
            dp = price[2]
            previous = {}
            for k in range(3, end+1):
                above = self.parents[k]
                cand = dp[above]
                row = np.arange(above.shape[0])
                previous[k] = above[row, cand.argmin(axis=1)]
                stage = price[k]
                if holding and k == hold_at:
                    stage = risk[k] - opt[end-1]
                if holding and hold_at < k < end:
                    stage = -np.inf
                dp = np.maximum(dp[previous[k]], stage)
            idx = int(dp.argmin())
            score = float(dp[idx])
            chosen = {}
            for k in range(end, 1, -1):
                chosen[k] = idx
                if k > 2:
                    idx = int(previous[k][idx])
            witness = {}
            for k in range(2, end+1):
                r = hold_at if holding and hold_at < k < end else k
                cells = self.parts[r][chosen[r]]
                witness[k] = {
                    "cells": [[i+1 for i in range(self.n) if b & (1 << i)] for b in cells],
                    "price": math.exp(risk[r][chosen[r]] - opt[k])}
            assert abs(math.log(max(w["price"] for w in witness.values())) - score) < 2e-9
            return math.exp(score), witness
        full, full_chain = best(False)
        hold, held_chain = best(True)
        assert 1 - 1e-9 <= math.exp(max(edges.values())) <= full + 1e-7 <= hold + 2e-7
        return {"log_U_nats": opt, "edge_prices": {k:math.exp(v) for k,v in edges.items()},
                "T":math.exp(max(edges.values())), "free":full, "hold":hold,
                "hold_over_free":hold/full, "free_chain":full_chain, "hold_chain":held_chain}


def source(template, n, c, t=None):
    m = mp.ldexp(mp.mpf(1), -n)
    shifts, multipliers, anchors = [1]*4, [1]*4, [1]*4
    if template == "asymmetric":
        shifts, multipliers, anchors = [1, 2, 1, 2], [1, 1, .5, .25], [4, 3, 2, 1]
    elif template == "separation":
        assert n == t*t and c == 1
        multipliers[-1] = mp.mpf(4)/t
    elif template != "symmetric":
        raise ValueError(template)
    tail = mp.mpf(c) / n
    rows = []
    for color in range(4):
        mass = (1 - sum(multipliers)*m - m*m)*anchors[color]/sum(anchors)
        rows.append([mass if a == color else mp.mpf(0) for a in range(4)])
    for color in range(4):
        mass = m*multipliers[color]
        row = [mp.mpf(0)]*4
        row[color] = mass * (1-tail)
        row[(color+shifts[color])%4] = mass * tail
        rows.append(row)
    rows.append([m*m/4]*4)
    return rows


def cell_costs(rows):
    # Sum x_a log(1 + (sum of all other label masses)/x_a).
    # Summing the other coordinates directly preserves a tail below the
    # relative precision of the dominant coordinate.
    cell = [mp.mpf(0)] * (1 << len(rows))
    for mask in range(1, len(cell)):
        joint = [sum(row[c] for i,row in enumerate(rows) if mask & (1 << i))
                 for c in range(len(rows[0]))]
        cell[mask] = sum(x * mp.log1p(sum(joint[:c] + joint[c+1:])/x)
                         for c,x in enumerate(joint) if x)
    return cell


def grid(menus, template, n, c, t=None):
    cells = cell_costs(source(template,n,c,t))
    logs = np.array([float(mp.log(x)) if x else -np.inf for x in cells])
    answer = menus.solve(logs, hold_at=5)
    h = float(mp.log(sum(cells[1 << i] for i in range(9))))
    b = math.sqrt(1+(2*n+1)*math.log(2))
    u = answer["log_U_nats"]
    margins = [u[4]-h-math.log(b), h+2*math.log(b)-u[4],
               u[7]-u[4]+math.log(b), u[4]-math.log(b)-u[8]]
    inside = (min(margins[:3]) > 0 and margins[3] >= 0 and math.isfinite(u[8]))
    return {"template":template,"n":n,"c":c,"B":b,"log_H":h,
            "D8":inside, "log_margins":margins, **answer}


def direct_small():
    # Independent at-most solver. It checks all comparable pairs including
    # equality and multi-rank jumps, with no saturated-chain assumption.
    from functools import lru_cache
    menus = Menus(6)
    layer = [p for v in menus.parts.values() for p in v]
    def refines(p, q):
        return all(any(b & a == b for a in p) for b in q)
    worst = 0.
    for seed in range(8):
        rng = np.random.default_rng(12000+seed)
        rows = [[mp.mpf(int(x)) for x in row] for row in rng.integers(0, 10, (6,3))]
        cells = cell_costs(rows)
        vals = {p: float(sum(cells[b] for b in p)) for p in layer}
        opt = {k: min(vals[p] for p in layer if len(p) <= k) for k in range(2,6)}
        @lru_cache(None)
        def direct(k, q, holding):
            if k == 2:
                return vals[q]/opt[2]
            eligible = [q] if holding and k == 4 else [
                p for p in layer if len(p) <= k-1 and refines(p,q)]
            if len(q) > k-1 and holding and k == 4:
                return math.inf
            return max(vals[q]/opt[k], min(direct(k-1,p,holding) for p in eligible))
        log_cells = np.array([float(mp.log(x)) if x else -np.inf for x in cells])
        result = menus.solve(log_cells, hold_at=3)
        for holding, key in ((True,"hold"),(False,"free")):
            ref = min(direct(5,p,holding) for p in layer if len(p) <= 5)
            worst = max(worst,abs(ref-result[key]))
        for k in range(2,5):
            edge = min(max(vals[p]/opt[k], vals[q]/opt[k+1])
                       for p in layer if len(p)<=k for q in layer
                       if len(q)<=k+1 and refines(p,q))
            worst = max(worst, abs(edge-result["edge_prices"][k]))
    assert worst < 1e-12
    return worst


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke",action="store_true")
    parser.add_argument("--family",action="store_true", help="check the post-sweep analytic family")
    args = parser.parse_args()
    mp.mp.dps = 60
    menus = Menus(9)
    if args.family:
        rows = []
        for t in (8,16,32,64,128,256,1024):
            result = grid(menus,"separation",t*t,1,t)
            result.update(t=t, hold_over_TB=result["hold"]/(result["B"]*result["T"]))
            print(t,result["D8"],result["free"],result["hold"],result["hold_over_TB"])
            rows.append(result)
        (HERE/"family_results.json").write_text(json.dumps(rows,indent=2,allow_nan=False)+"\n")
        return
    settings = list(itertools.product(("symmetric","asymmetric"),(48,192,65536),(1,4,12)))
    if args.smoke:
        print({k:len(v) for k,v in menus.parts.items()})
        r = grid(menus,*settings[0])
        print(r["D8"], r["hold_over_free"])
        return
    runs = [grid(menus,*s) for s in settings]
    mp.mp.dps = 110
    repeat = [grid(menus,*s) for s in [settings[0],settings[-1]]]
    diff = max(abs(x[k]-y[k]) for x,y in zip([runs[0],runs[-1]],repeat)
               for k in ("T","free","hold","hold_over_free"))
    doc = {"rank_counts":{k:len(v) for k,v in menus.parts.items()},
           "max_abs_direct_check_error":direct_small(),
           "precision_rerun_price_difference":diff,"runs":runs}
    (HERE/"results.json").write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
    for r in runs:
        print(r["template"],r["n"],r["c"],r["D8"],
              *(round(r[k],5) for k in ("T","free","hold","hold_over_free")))

if __name__ == "__main__":
    main()
