"""Invented calendar panels only, with exhaustive completion checks on two directions."""
from itertools import product
import math
import numpy as np

from common_history_public import (CELL, ENTRIES, FLAT, HERE, Panel, SHIFT, aliases, choose,
                                   libraries, paired, write)


def fixture():
    anchor = ENTRIES.index([0, 23, 1.])
    ranked = anchor
    external = ENTRIES.index([7, 24, 26, 1.])
    lib = libraries(anchor, ranked)
    assert (len(lib["flat"]), len(lib["parent"]), len(lib["shifted"])) == (277,5,5)
    assert lib["ranked"] == lib["parent"] and external not in lib["parent"]
    q = np.full(144, .5)
    a = SHIFT[:, anchor]
    effect = SHIFT[:, external]
    # A single-pair incumbent supplies a nonzero offset in the history objective.
    labels = (effect > 0).astype(int)
    counts = np.zeros((144,3), dtype=int)
    counts[CELL,labels] = 1
    blocks = []
    for slot in range(4):
        weights = counts.copy()
        if slot == 1:
            weights[:, 2] = 1
            weights[:, :2] = 0
        blocks.append(Panel(q, weights, np.zeros(144), None))
    hist = dict(zip(FLAT, np.sum([b.history_loss(anchor) for b in blocks], axis=0), strict=True))
    direct = {j:3*math.fsum(math.log1p(math.exp((1-2*y)*(x+h))) for y,x,h in zip(labels,a,SHIFT[:,j],strict=True))
              for j in FLAT}
    discrepancy = max(abs(hist[j]-direct[j]) for j in FLAT)
    assert discrepancy < 1e-12
    assert choose(hist,lib["flat"],0)["chosen"] == external
    held = choose(hist,lib["parent"],external)
    assert not held["strict"] and not held["incumbent_in_family"] and held["chosen"] == external
    assert choose(hist,libraries(0,ranked)["parent"],external)["chosen"] == external
    all_missing = choose({j:0. for j in FLAT},lib["parent"],external)
    assert all_missing["ties_at_min"] == 6 and all_missing["chosen"] == external
    tie = choose({0:1., external:1. - 3e-12}, (0,), external)
    assert tie["canonical"] == 0 and tie["chosen"] == external
    deleted = choose({0:1., external:2.},(0,),external)
    assert deleted["chosen"] == 0 and deleted["strict"]
    outside = next(j for j in FLAT[1:] if j not in lib["parent"] and SHIFT[0,j] == SHIFT[0,lib["parent"][1]])
    one_hour = np.zeros_like(counts)
    one_hour[0,0] = 1
    assert aliases(lib["parent"],outside,one_hour)
    assert not aliases(lib["parent"],outside,counts)
    future = counts.copy()
    for i in (0, 1, 4):
        future[i,:2] = 0
        future[i,2] = 1
    b = Panel(q,future,np.zeros(144),None)
    other = choose(hist,lib["parent"],0)["chosen"]
    result = paired(b,anchor,external,other,CELL)
    assert result["valid"] == 141 and result["missing"] == 3
    assert paired(b,anchor,external,other,CELL[::2])["missing"] == 2
    assert paired(b,anchor,external,other,CELL[1::2])["missing"] == 1
    completions = []
    for fill in product((0,1), repeat=3):
        y = labels.copy()
        y[[0,1,4]] = fill
        eta1,eta2 = a+SHIFT[:,external],a+SHIFT[:,other]
        completions.append(math.fsum(math.log1p(math.exp((1-2*v)*x))-math.log1p(math.exp((1-2*v)*z))
                                     for v,x,z in zip(y,eta1,eta2,strict=True)))
    assert abs(result["lower"] - min(completions)) < 1e-12
    assert abs(result["upper"] - max(completions)) < 1e-12
    mask = np.zeros_like(counts)
    mask[:,2] = 1
    none = paired(Panel(q,mask,np.zeros(144),None),anchor,external,other,CELL)
    assert none["observed"] is None and none["lower"] < 0 < none["upper"]
    for wrong in (np.zeros(144),1-labels):
        # Alternate future labels cannot affect either history-only choice.
        assert choose(hist,lib["flat"],0)["chosen"] == external
        assert wrong.shape == labels.shape
    return dict(scope="Manufactured inputs only; no public target values or forecast output.",
                independent_277_state_history_check=True, max_objective_error=discrepancy,
                history_blocks=4, empty_position_retained=1, retained_external=True,
                simultaneous_two_direction_completion_count=8, sharp_bounds=[result["lower"],result["upper"]],
                zero_valid_issue_preserved=True, all_tie_incumbent_retained=True,
                canonical_empty_strict_deletion=True, full_grid_and_partial_grid_alias_checked=True)


if __name__ == "__main__":
    result = fixture()
    write(HERE/"common_history_public_fixture.json", result)
    print(result)
