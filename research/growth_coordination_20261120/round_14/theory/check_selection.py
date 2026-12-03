"""A single eligible edit after four released blocks, independent of policy arrival at the state."""

from collections import Counter
import argparse
from itertools import combinations
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"round_13"/"theory"))
import check_capacity as geometry


PAIRS = list(combinations(range(12), 2))
OFFSETS = (-1., -.5, .5, 1.)
U = geometry.ENTRIES.index((geometry.U, 1.))
V = geometry.ENTRIES.index((geometry.V, -1.))
BOTH = tuple(sorted((U, V)))
EDGES = geometry.EDGE
COEF = geometry.COEF


def roster(incumbent):
    """Generate exact single edits, sort by deployed tie order, and group by retained entry."""
    states = {incumbent}
    for i in range(len(incumbent)):
        states.add(incumbent[:i]+incumbent[i+1:])
    for kept in [()] + [(a,) for a in incumbent]:
        for entry in range(1, len(COEF)):
            if kept and EDGES[kept[0]] == EDGES[entry]:
                continue
            candidate = tuple(sorted((*kept,entry)))
            if max(len(set(incumbent)-set(candidate)),len(set(candidate)-set(incumbent))) <= 1:
                states.add(candidate)
    ordered = sorted(states, key=lambda s: (len(s),s))
    groups = {}
    for at, state in enumerate(ordered):
        # Writing a neighbor as retained term + one new term also covers sole/empty.
        retained = next((a for a in incumbent if a in state), 0) if state else 0
        other = next((a for a in state if a != retained), 0)
        groups.setdefault(retained,[]).append((at,other))
    return ordered,groups


def block_offsets(h, features, labels_by_law, incumbent):
    """Scores drop the common -Y*h. Compute each summed logit normalizer once."""
    states, groups = roster(incumbent)
    sign_columns = np.concatenate((np.zeros_like(features[...,:1]),features),axis=-1)
    shape = h.shape[:2]+(len(states),)
    soft = np.empty(shape)
    label_terms = {law: np.empty(shape) for law in labels_by_law}
    counts = {law: np.einsum("brn,brnp->brp", y,sign_columns,dtype=float)
              for law,y in labels_by_law.items()}
    for retained, items in groups.items():
        indices, entries = np.asarray(items).T
        base = h + COEF[retained]*sign_columns[...,EDGES[retained]]
        phi = {}
        for magnitude in (0., .5, 1.):
            plus,minus = np.logaddexp(0.,base+magnitude),np.logaddexp(0.,base-magnitude)
            fixed = ((plus+minus)*.5).sum(axis=2)
            odd = np.einsum("brn,brnp->brp", (plus-minus)*.5,sign_columns)
            phi[magnitude] = fixed,odd
        for magnitude, (fixed,odd) in phi.items():
            mask = np.abs(COEF[entries]) == magnitude
            ids = entries[mask]
            soft[...,indices[mask]] = fixed[...,None] + np.sign(COEF[ids])*odd[...,EDGES[ids]]
        for law,count in counts.items():
            label_terms[law][...,indices] = (COEF[retained]*count[...,EDGES[retained],None]
                                              + COEF[entries]*count[...,EDGES[entries]])
    return states,{law:soft-terms-(labels_by_law[law]*h).sum(axis=2)[...,None]
                   for law,terms in label_terms.items()}


def population_risk(grids, law, states):
    risks = grids[{"U":"keep","UV":"add","V":"replace"}[law]]
    return np.array([risks[(state+(0,0))[:2]] for state in states])


def native_history(z, h, y, incumbent, states, losses):
    """Replay one four-block archive and compare every objective to the numerical head."""
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"prototype"))
    from edit_head import EditHead
    head=EditHead(12,"mutable_two",1,4)
    for t in range(5):
        if t:
            head.release(t-1,y[t-1])
        head.issue(t,1/(1+np.exp(-h[t])),z[t])
    native=head.neighborhood_losses(incumbent)
    assert native.keys()==set(states)
    total=losses[:4].sum(axis=0)
    np.testing.assert_allclose([native[s] for s in states],total,rtol=0,atol=2e-12)
    assert states[np.argmin(np.round(total,10))]==min(states,key=lambda s:round(native[s],10))


def audit(draws=8192, batch_size=32, native=False):
    rng = np.random.default_rng(140401)
    left,right = np.asarray(PAIRS).T
    grids,_ = geometry.reduced_risks()
    table = {}
    tested_families = [((U,), "U", "UV"), (BOTH, "UV", "V")]
    for start in range(0,draws,batch_size):
        batch = min(batch_size,draws-start)
        # Four chronological history blocks plus one independent fresh comparison.
        z = 2*rng.integers(2,size=(batch,5,64,12),dtype=np.int8)-1
        h = .4*(2*rng.integers(2,size=z.shape[:3])-1)+.65*z[...,0]
        features = z[...,left]*z[...,right]
        u = features[...,EDGES[U]-1]
        v = -features[...,EDGES[V]-1]
        uniform = rng.random(size=h.shape)
        truth = {"U":h+u, "UV":h+u+v, "V":h+v}
        ys = {law: uniform<1/(1+np.exp(-eta)) for law,eta in truth.items()}
        for incumbent,old,new in tested_families:
            states,loss = block_offsets(h,features,ys,incumbent)
            parent = states.index(incumbent)
            ideal = {"U":(U,), "UV":BOTH, "V":(V,)}
            assert len(states)==(525 if len(incumbent)==1 else 521)
            if start==0:
                for law in (old,new):
                    for j,state in enumerate(states):
                        eta = h.copy()
                        for a in state:
                            eta += COEF[a]*features[..., EDGES[a]-1]
                        direct=(np.logaddexp(0.,eta)-ys[law]*eta).sum(axis=2)
                        np.testing.assert_allclose(loss[law][...,j],direct,atol=3e-13,rtol=0)
                    if native:
                        native_history(z[0],h[0],ys[law][0],incumbent,states,loss[law][0])
            has_old_pair = np.array([any(EDGES[a]==EDGES[U] for a in s) for s in states])
            for k, future in [(0,old)]+[(k,new) for k in range(5)]:
                boundary = 4-k
                past = loss[old][:,:boundary].sum(axis=1)+loss[new][:,boundary:4].sum(axis=1)
                ranked = np.round(past,10)
                winner = ranked.argmin(axis=1)
                idx = np.arange(batch)
                opened = ranked[idx,winner] < ranked[:,parent]
                # Unchanged is forced whenever no strict historical improvement exists.
                nominated = np.where(opened,winner,parent)
                val = loss[future][:,4]
                test_gain = val[:,parent]-val[idx,nominated]
                approved = opened & (test_gain>=math.log(10))
                risks = population_risk(grids,future,states)
                expected_gain = 64*(risks[parent]-risks[nominated])
                ideal_id = states.index(ideal[future])
                # Dropping the old pair entirely differs from changing its magnitude.
                ctr = table.setdefault((old,new,k,future),Counter())
                ctr.update(n=batch, open=int(opened.sum()), true_open=int((opened & (nominated==ideal_id)).sum()),
                           pass_count=int(approved.sum()), true_pass=int((approved & (nominated==ideal_id)).sum()),
                           harmful=int((approved & (expected_gain < -1e-10)).sum()),
                           remove_old=int((approved & ~has_old_pair[nominated]).sum()),
                           empirical=float((past[:,parent]-past[idx,nominated]).sum()),
                           held=float(test_gain.sum()), pop=float(expected_gain.sum()),
                           next_gain=float(expected_gain[approved].sum()))
    print("Independent episodes per row",draws)
    print("old,new fresh changed open exact-nom pass exact-pass harmful-pass removed-old history-gain val-gain expected-val prospective-gain")
    for (old,new,k,future),ct in table.items():
        assert ct['true_pass'] <= ct['pass_count'] <= ct['open']
        assert future!=old or ct['harmful']==ct['pass_count']
        print(f"{old}>{new} {future:2} {k} "+" ".join(f"{ct[key]/draws:.5f}" for key in
              ("open","true_open","pass_count","true_pass","harmful","remove_old","empirical","held","pop","next_gain")))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native",action="store_true",help="also verify four complete objective tables against EditHead")
    audit(native=parser.parse_args().native)
