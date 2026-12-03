"""Enumerate every registered one-slot correction on the persistent two-edge law."""
import argparse
from itertools import combinations, product
import math
from pathlib import Path
import sys

import numpy as np


OFFSETS = (-1., -.5, .5, 1.)
WIDTH = 12
SHIFTED_ROWS = 64*(192-32)


def sigmoid(eta):
    return 1/(1+np.exp(-eta))


def cross_entropy(truth, forecast):
    return -truth*np.log(forecast)-(1-truth)*np.log1p(-forecast)


def finite_cube():
    # Relabel the shuffled anchor and A,B,C,D as coordinates 0 through 4.
    cube = np.array(list(product((-1,1),repeat=WIDTH)),dtype=np.int8)
    z = np.tile(cube,(2,1))
    h = np.repeat((-.4,.4),len(cube))+.65*z[:,0]
    u,v = z[:,1]*z[:,2],z[:,3]*z[:,4]
    truth = sigmoid(h+u-v)
    row_oracle = sigmoid(h+np.clip(u-v,-1,1))
    active = {(1,2,1.), (3,4,-1.)}
    half_mix = .5*(sigmoid(h+u)+sigmoid(h-v))
    prior_mix = .5*sigmoid(h)+.125*sum(sigmoid(h+d) for d in OFFSETS)
    entries = [(None, sigmoid(h))]
    for i,j in combinations(range(WIDTH),2):
        for d in OFFSETS:
            entries.append(((i,j,d),sigmoid(h+d*z[:,i]*z[:,j])))
    probs = np.array([p for _,p in entries])
    assert len(entries)==265
    assert np.allclose(.5*probs[0]+.5*probs[1:].mean(axis=0),prior_mix,rtol=0.,atol=1e-14)
    loss = cross_entropy(truth,probs)
    risks = loss.mean(axis=1)
    names = [name for name,_ in entries]
    is_active = np.array([name in active for name in names])
    assert set(np.flatnonzero(np.isclose(risks,min(risks),rtol=0.,atol=1e-14)))==set(np.flatnonzero(is_active))
    for hh in np.unique(h):
        conditional = loss[:,h==hh].mean(axis=1)
        assert conditional[~is_active].min()>conditional[is_active].max()+1e-4
    assert np.allclose(loss.min(axis=0),cross_entropy(truth,row_oracle),rtol=0.,atol=1e-14)

    oracle = cross_entropy(truth,truth).mean()
    def show(name, risk):
        print(f"{name:30s} {risk:.12f}   {risk-oracle:.12f}   {SHIFTED_ROWS*(risk-oracle):.5f}")
    print("risk (nats/row), excess per row, and excess over the shifted period")
    show("two-edge truth",oracle)
    show("empty",risks[0])
    show("best pure slot",min(risks))
    for d in OFFSETS:
        ab = risks[names.index((1,2,d))]
        cd = risks[names.index((3,4,d))]
        others = [r for name,r in zip(names,risks)
                  if name and name[:2] not in ((1,2),(3,4)) and name[2]==d]
        assert max(others)-min(others)<1e-13 and len(others)==64
        print(f" d={d:+.1f}  AB={ab:.12f}  CD={cd:.12f}  any proxy={others[0]:.12f}")

    for share in (0.,.05):
        forecast = share*prior_mix+(1-share)*half_mix
        # Vertices of the feasible floor simplex have the same shared prior term.
        slopes = (1-share)*(probs-half_mix)*(forecast-truth)/(forecast*(1-forecast))
        conditional_min = min(slopes[~is_active][:,h==hh].mean(axis=1).min() for hh in np.unique(h))
        assert np.max(np.abs(slopes[is_active].mean(axis=1)))<1e-13 and conditional_min>.03
        show(f"best convex bank, share {share:g}",cross_entropy(truth,forecast).mean())
        print(f" smallest inactive slope={slopes[~is_active].mean(axis=1).min():.12f}"
              f" across h strata={conditional_min:.12f}")
    show("input-dependent pure slot",cross_entropy(truth,row_oracle).mean())
    # A higher-cost bank can lose to the empty oracle on an initial no-signal block.
    base = .75
    prior_bank = .5*base+.125*sum(sigmoid(math.log(3)+d) for d in OFFSETS)
    print(f" initial bank under true base .75: forecast={prior_bank:.12f},"
          f" excess={cross_entropy(base,prior_bank)-cross_entropy(base,base):.12f}")


def verify_native(width, rows, allowed):
    """Inspect live numeric accounting on constructed fully valid panels; no archive rows."""
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"prototype"))
    from panel_head import PanelHead

    pcount = len(allowed)
    entries = 1+4*pcount
    q = np.full(rows,.75)
    z = np.ones((rows,width),dtype=np.int8)
    y = np.ones(rows)
    expected_first = .5*.75+.125*sum(sigmoid(math.log(3)+d) for d in OFFSETS)
    metadata = None
    for mode in ("base","warm_fixed","immediate","permanent","replaceable","bank"):
        head = PanelHead(width,mode,2,2,allowed_pairs=allowed)
        held = 0 if mode=="base" else 16*pcount+8*entries*(2 if mode=="bank" else 1)
        setup = head.accounting()
        assert setup["static_array_bytes"]==held
        assert setup["commission"]["validated_pairs"]==pcount
        assert setup["commission"]["python_entry_records"]==entries
        assert setup["commission"]["pair_index_writes"]==(0 if mode=="base" else 2*pcount)
        if metadata is None:
            metadata = setup["entry_metadata_bytes"]
            print(f"native J={width} separate Python catalog={metadata} bytes per head")
        assert setup["entry_metadata_bytes"]==metadata>0
        for t in range(6):
            if t>=2:
                head.release(t-2,y)
            panel = head.issue(t,q,z)
            w = head.accounting()
            assert w["entries"]==entries and w["pending_rows"]==rows*min(t+1,2)
            if mode=="bank":
                assert w["pending_payload_bytes"]==rows*min(t+1,2)*(pcount+40)
                assert np.all(head.weights>=.05*head.prior-1e-15)
                if t==0:
                    assert np.max(np.abs(panel.probabilities-expected_first))<3e-14
            if mode in ("permanent","replaceable"):
                if t==2:
                    assert panel.nominee_id==4 and panel.incumbent_id==0
                if t in (2,3):
                    assert w["pending_review_block"]==2
                    assert w["pending_payload_bytes"]==2*rows*(width+8)+16*rows
                if t==4:
                    assert head.last_installation["effective_issue_id"]==4 and panel.incumbent_id==4
        w=head.accounting()
        assert w["state_array_bytes"]==held+w["pending_payload_bytes"]
        if mode in ("permanent","warm_fixed","base"):
            assert w["pending_payload_bytes"]==0
        if mode in ("immediate","replaceable"):
            assert w["pending_payload_bytes"]==2*rows*(width+8)
        if mode in ("permanent","replaceable"):
            assert w["scored"]["review_loss_rows"]==2*rows
            releases = 0 if mode=="permanent" else 2
            assert w["scored"]["score_valid_expert_rows"]==releases*rows*entries
            assert w["scored"]["score_pair_products"]==releases*rows*pcount
        if mode=="bank":
            assert w["scored"]["bank_issued_expert_rows"]==4*rows*entries
            assert w["scored"]["bank_issue_distinct_offset_probabilities"]==4*rows*4
            assert w["scored"]["bank_mixture_weight_terms"]==4*rows*8*pcount
        print(f"native J={width} n={rows} {mode:12s} static={held} "
              f"peak pending={w['peak_pending_payload_bytes']} peak state={w['peak_state_array_bytes']}")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prototype",action="store_true",help="verify release work and delayed storage on synthetic panels")
    args=parser.parse_args()
    finite_cube()
    if args.prototype:
        verify_native(12,64,list(combinations(range(12),2)))
        axes = [0]*23+[1]*11+[2]*3
        calendar_pairs = [(i,j) for i,j in combinations(range(37),2) if axes[i]!=axes[j]]
        assert len(calendar_pairs)==355
        verify_native(37,744,calendar_pairs)
