"""Independent all-state, all-neighborhood checks on finite hand-built and seeded inputs."""

import itertools
import json
import math
from collections import Counter
from decimal import Decimal, localcontext
from pathlib import Path

import numpy as np

from global_scores import Dictionary


AMPLITUDE = (-1., -.5, .5, 1.)
HERE = Path(__file__).resolve().parent


def all_states(pairs):
    entries = [1 + j for j in range(4*len(pairs))]
    return [(), *((e,) for e in entries), *(s for s in itertools.combinations(entries, 2)
                                             if (s[0]-1)//4 != (s[1]-1)//4)]


def reference(q, z, y, pairs, state):
    # Calculate individual Bernoulli losses, using odds and Decimal logarithms.
    # The reference has no pair products matrix, grouped counts or corner expansion.
    with localcontext() as ctx:
        ctx.prec = 65
        total = Decimal(0)
        for prob, features, outcome in zip(q, z, y, strict=True):
            if outcome < 0:
                continue
            prob = Decimal.from_float(float(prob))
            odds = prob/(1-prob)
            for entry in state:
                pair, k = divmod(entry-1, 4)
                i, j = pairs[pair]
                sign = int(features[i]) * int(features[j])
                odds *= (sign*Decimal.from_float(AMPLITUDE[k])).exp()
            total += (1+odds).ln() if outcome == 0 else (1+1/odds).ln()
        return float(total), float(total.quantize(Decimal("0.0000000001")))


def group_input(d, q, z, y):
    counts = Counter((float(p), tuple(row), int(label)) for p, row, label in zip(q, z, y, strict=True)
                     if label >= 0)
    keys = list(dict.fromkeys((p, row) for p, row, _ in counts))
    # Include an explicit never-observed group to check zero-count treatment.
    keys.append((.313, tuple([1]*z.shape[1])))
    assert len(set(keys)) == len(keys)
    return d.grouped([p for p, _ in keys], [row for _, row in keys],
                     [counts[p,row,0] for p,row in keys], [counts[p,row,1] for p,row in keys])


def check(name, pairs, blocks, all_local=True):
    d = Dictionary(pairs)
    q, z, y = (np.concatenate([b[k] for b in blocks]) for k in range(3))
    window = d.window([d.rows(*b) for b in blocks])
    grouped = d.window([group_input(d, *b) for b in blocks])
    states = all_states(pairs)
    refs = {s: reference(q, z, y, pairs, s) for s in states}
    assert d.size == len(states)
    assert {d.decode(i) for i in range(d.size)} == set(states)
    assert all(d.decode(d.encode(s)) == s for s in states)
    worst_fast = worst_direct = 0.
    for s, (raw, rounded) in refs.items():
        for w in (window, grouped):
            worst_fast = max(worst_fast, abs(raw-w.fast_loss(s)))
            worst_direct = max(worst_direct, abs(raw-w.loss(s)))
            assert w.rounded_loss(s) == rounded, (name,s,rounded)
    assert worst_fast < 2e-12 and worst_direct < 1e-13

    def edit_distance(s, v):
        return max(len(set(s)-set(v)), len(set(v)-set(s)))

    global_best = window.best()
    incs = states if all_local else [(), states[-1]]
    for s in [None, *incs]:
        eligible = [v for v in states if s is None or edit_distance(s, v) <= 1]
        if s is not None:
            assert {d.decode(i) for i in d.neighborhood(s)} == set(eligible)
        best = min(eligible, key=lambda v: (refs[v][1], len(v), v))
        ties = sum(refs[v][1] == refs[best][1] for v in eligible)
        for w in (window, grouped):
            got = w.best(s)
            assert (got.state, got.rounded_loss, got.ties) == (best, refs[best][1], ties), (name,s,got,best,ties)
    return dict(fixture=name, candidates_per_window=len(states), checked_local_neighborhoods=len(incs),
                raw_and_grouped_windows=2, valid_rows=int(np.sum(y>=0)),
                counted_groups_grouped=grouped.groups, maximum_fast_abs_nats=worst_fast,
                maximum_direct_abs_nats=worst_direct, global_winner=global_best.state,
                global_rounded_ties=global_best.ties, decimal_rechecks_of_global_contenders=global_best.decimal_rechecks)


def main():
    rng = np.random.default_rng(714)
    z = rng.choice([-1,1], size=(14,4)).astype(np.int8)
    q = np.array([.25,.8,.37,.25,.61,.4,.4,.57,.61,.22,.25,.73,.381,.26])
    y = np.array([1,1,0,-1,0,1,0,1,1,-1,0,0,1,0])
    z[[5,6,8,10]] = z[[0,0,4,0]]
    q[[5,6,8,10]] = q[[0,0,4,0]]
    y[5:7] = [0,1]
    def cut(q,z,y,intervals):
        return [(q[a:b],z[a:b],y[a:b]) for a,b in intervals]

    # Shuffled pair order tests the use of original IDs. One empty block, mixed labels within groups.
    pairs = ((1,3),(0,2),(0,1),(2,3),(0,3))
    ordinary = check("finite_all_states", pairs, cut(q,z,y,[(0,0),(0,3),(3,10),(10,14)]))
    # Distinct pair products alias exactly on this window. Include a complete missing block.
    repeated = np.tile([1,-1,-1], (10,1))
    labels = np.array([0,0,-1,-1,0,0,0,0,0,0])
    aliases = check("distinct_ids_with_identical_functions", ((0,1),(0,2),(1,2)),
                    cut(np.full(10,.5),repeated,labels,[(0,2),(2,4),(4,8),(8,10)]))
    assert aliases["global_rounded_ties"] == 3 and tuple(aliases["global_winner"]) == (4,8)
    missing = check("four_empty_blocks", ((0,1),(0,2)), cut(np.full(10,.5),repeated,np.full(10,-1),
                                                           [(0,3),(3,3),(3,7),(7,10)]))
    # Offsets 0 and -.5 have almost exactly the same balanced-label loss.
    z_near = np.ones((2,2), dtype=np.int8)
    q_near = np.full(2, 1/(1+math.exp(-(.25+1e-12))))
    near = check("rounded_tie_favors_empty", ((0,1),),
                 cut(q_near,z_near,np.array([1,0]),[(0,1),(1,1),(1,1),(1,2)]))
    assert near["global_rounded_ties"] == 2 and tuple(near["global_winner"]) == ()
    better = reference(q_near,z_near,[1,0],((0,1),),(2,))[0]
    assert better < reference(q_near,z_near,[1,0],((0,1),),())[0]
    # Exact binary64 q puts its mathematical loss within <1 binary64 ULP of a decimal half step.
    p = np.array([math.exp(-(.8+.5e-10))])
    boundary = check("decimal_half_step_rechecked", (), cut(p,z_near[:1],np.ones(1),
                                                            [(0,0),(0,1),(1,1),(1,1)]))
    assert boundary["decimal_rechecks_of_global_contenders"] == 1
    # An all-ones bit pattern can satisfy a deliberately different valid mask.
    d = Dictionary(((0,1),))
    masked = d.rows([.5,.5,.5],np.ones((3,2)),[1,0,None],[True,False,False])
    assert masked.cost["input_rows"] == 3 and masked.cost["valid_rows"] == 1
    fixtures = [ordinary, aliases, missing, near, boundary]
    print(json.dumps(fixtures, indent=2))
    (HERE/"global_scores_fixture.json").write_text(json.dumps(fixtures, indent=2)+"\n")


if __name__ == "__main__":
    main()
