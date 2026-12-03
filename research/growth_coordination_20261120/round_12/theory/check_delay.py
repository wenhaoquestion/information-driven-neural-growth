"""Finite-block true-swap power, waiting cost, historical inertia, and receipt clocks."""

import argparse
from itertools import product
import math
from pathlib import Path
import sys

import numpy as np


THRESHOLD = math.log(10.)
DECAY = 2**(-.25)
MAGNITUDES = (.25, 1.05)


def sigmoid(h):
    return 1/(1+math.exp(-h))


def softplus(h):
    return math.log1p(math.exp(h))


def atoms():
    """An increment has value a-b*d[0]-c*d[1] at integer location (a,b,c)."""
    delta = tuple(softplus(h+1)-softplus(h-1)-1 for h in MAGNITUDES)
    law = [((0,0,0), .5)]
    for j, h in enumerate(MAGNITUDES):
        for s in (-1,1):
            p = sigmoid(s*h+1)
            for a, mass in ((-1,(1-p)/8),(1,p/8)):
                loc = (a,s if j==0 else 0,s if j==1 else 0)
                law.append((loc,mass))
    return law, delta


def finite_sum(rows, law, delta):
    state = np.ones((1,1,1))
    for n in range(rows):
        next_state = np.zeros((2*n+3,)*3)
        for loc, mass in law:
            where = tuple(slice(1+x,1+x+2*n+1) for x in loc)
            next_state[where] += mass*state
        state = next_state
    grid = np.arange(-rows,rows+1)
    score = grid[:,None,None]-delta[0]*grid[None,:,None]-delta[1]*grid[None,None,:]
    assert abs(state.sum()-1) < 1e-13
    reachable = state > 0
    return math.fsum(state[score >= THRESHOLD]), float(np.min(abs(score[reachable]-THRESHOLD)))


def direct(rows):
    """Brute-force small blocks in the original bases, parities and Bernoulli labels."""
    cases = []
    mean = 0.
    for h1,h2,ab,cd in product((-1,1),repeat=4):
        h=.4*h1+.65*h2
        old,new=h+ab,h-cd
        p=sigmoid(new)
        for y,mass in ((0,(1-p)/16),(1,p/16)):
            lr = y*(new-old) - softplus(new) + softplus(old)
            cases.append((lr,mass))
            mean += lr*mass
    power = math.fsum(math.prod(m for _,m in path) for path in product(cases,repeat=rows)
                      if sum(lr for lr,_ in path) >= THRESHOLD)
    return power,mean


def stale(pi, delay, horizon, first=0):
    return min(first,horizon) + math.fsum((1-pi)**(i//delay) for i in range(max(0,horizon-first)))


def trace(delay, first, horizon, outcomes):
    """Always request the same true swap when idle. Closeouts record a pass without serving it."""
    issue, pending, accepted = [], None, None
    votes = iter(outcomes)
    for t in range(horizon+delay):
        if pending is not None and t == pending+delay:
            if next(votes):
                accepted = t
            pending = None
        if t < horizon:
            if accepted is None and t >= first and pending is None:
                pending = t
            issue.append((accepted is not None,pending))
    return issue, accepted


def clocks(pi, block_cost):
    for delay in (1,2):
        issue, accept = trace(delay,0,8,(False,True))
        assert accept == 2*delay and sum(not installed for installed,_ in issue) == 2*delay
        issue, accept = trace(delay,0,delay,(True,))
        assert accept == delay and all(not installed for installed,_ in issue)
        issue, accept = trace(delay,delay,2*delay+1,(True,))
        assert accept == 2*delay and issue[-1][0]
        print("L",delay,"blindly prescribed now (H=160): stale, nats",
              f"{stale(pi,delay,160):.9f}", f"{block_cost*stale(pi,delay,160):.9f}",
              "after first changed receipt:", f"{stale(pi,delay,160,delay):.9f}",
              f"{block_cost*stale(pi,delay,160,delay):.9f}")
    # Every possible pass position in a finite horizon, including a terminal vote.
    for horizon in range(1,15):
        for delay in (1,2):
            for first in (0,1,2):
                total = 0.
                tries = math.ceil(max(0,horizon-first)/delay)
                for i in range(tries):
                    issued,_ = trace(delay,first,horizon,[False]*i+[True])
                    total += (1-pi)**i*pi*sum(not served for served,_ in issued)
                issued,_ = trace(delay,first,horizon,[False]*tries)
                total += (1-pi)**tries * sum(not served for served,_ in issued)
                assert abs(stale(pi,delay,horizon,first)-total) < 1e-12


def inertia():
    # Each 64-row block has old/new logits -1/+1 and an LR increment of +1
    # per success, -1 per failure. The designated 40/24 counts give ±16.
    old_blocks, gain = 56, 16.
    diff = 0.
    for _ in range(old_blocks):
        diff = DECAY*diff-gain
    results = []
    for n in range(1,6):
        diff = DECAY*diff+gain
        formula = gain*(1-(2-DECAY**old_blocks)*DECAY**n)/(1-DECAY)
        assert abs(diff-formula) < 1e-12
        results.append(diff)
    assert results[2]<0 and results[3]>1e-6
    return results


def certify(law, delta, threshold_distance):
    """Check atom error with intervals and propagate a conservative positive-sum bound."""
    from mpmath import iv

    iv.dps = 40
    precise = iv.mpf
    h = [precise(".25"), precise("1.05")]
    for t, d in zip(h,delta):
        exact = iv.ln(1+iv.exp(t+1))-iv.ln(1+iv.exp(t-1))-1
        assert abs(exact-precise(d)) < 1e-15
    for (a,b,c),mass in law[1:]:
        oriented = b*h[0]+c*h[1]
        exact = 1/(1+iv.exp(-a*(oriented+1)))/8
        assert abs(exact-precise(mass)) < 1e-15
    assert abs(iv.ln(10)-precise(THRESHOLD)) < 1e-15
    assert threshold_distance > 1e-10  # Includes lattice coefficients and binary64 scoring.
    eps = 2**-53
    gamma10 = 10*eps/(1-10*eps)
    # All DP paths have positive weights. One product and at most nine sums
    # per state, aggregated 64 times. No underflow: min positive mass > .01.
    assert min(p for _,p in law) > .01 and .01**64 > np.finfo(float).tiny
    error = math.expm1(64*(math.log1p(9e-15)+math.log1p(gamma10)))+2*eps
    assert error < 1e-12
    print("Power absolute numerical error bound",error)


def native_clocks():
    """Actual release/issue order, rejection, occupied slot, retry and terminal pass."""
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"prototype"))
    from panel_head import PanelHead

    warm = 24
    base = np.full(64,.5)
    features = np.ones((64,2), dtype=np.int8)
    labels = lambda t: np.full(64,0 if t==warm else 1)
    for delay in (1,2):
        for extra in (0,1):
            stop = warm+2*delay+extra  # exclusive
            h = PanelHead(2,"replaceable",delay,warm)
            decisions = {}
            issued = {}
            for t in range(stop+delay):
                if t>=delay:
                    result = h.release(t-delay,labels(t-delay),terminal=t>=stop)
                    if result["review"]:
                        decisions[t-delay] = result["review"]
                if t<stop:
                    issued[t] = h.issue(t,base,features)
            assert issued[warm].nominee_id == 4 and not decisions[warm]["qualified"]
            for t in range(warm+1,warm+delay):
                assert issued[t].nominee_id is None and issued[t].pending_review_block == warm
            assert issued[warm+delay].nominee_id == 4 and decisions[warm+delay]["qualified"]
            assert decisions[warm+delay]["installed"] == bool(extra)
            assert all(issued[t].incumbent_id == 0 for t in range(warm,warm+2*delay))
            if extra:
                assert issued[warm+2*delay].incumbent_id == 4
        print(f"Native L={delay}: rejection, retry, next-issue installation, terminal-only qualification verified.")
        # A shift with four nonempty entries shows how intermediate nominees and
        # a previously opened review can occupy the only slot.
        shift = 56
        h = PanelHead(2,"replaceable",delay,warm)
        queries,served = {},[]
        for t in range(shift+12):
            if t>=delay:
                h.release(t-delay,np.full(64,int(t-delay<shift)))
            panel = h.issue(t,base,features)
            if t>=shift:
                served.append(panel.incumbent_id)
                if panel.nominee_id is not None:
                    queries[t-shift] = panel.nominee_id
                if delay==2 and t==shift+5:
                    # After four changed receipts the hypothetical empty forecast
                    # is best. Production is still reviewing +.5 at s+4.
                    assert panel.pending_review_block == shift+4 and panel.nominee_id is None
                    positive = DECAY**4*(1-DECAY**shift)/(1-DECAY)
                    negative = (1-DECAY**4)/(1-DECAY)
                    offsets = (0,-1,-.5,.5,1)
                    losses = [positive*softplus(-v)+negative*softplus(v) for v in offsets]
                    assert int(np.argmin(losses)) == 0
        expected = {3:3,4:0,5:2,7:1} if delay==1 else {4:3,6:2,8:1}
        assert queries == expected and served.index(1) == (8 if delay==1 else 10)
        print(f"Native L={delay}: query offsets and IDs {queries}; first -1 issue at s+{served.index(1)}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--certify", action="store_true", help="verify the numerical power tolerance")
    parser.add_argument("--native", action="store_true", help="check issue/release order with the public panel head")
    args = parser.parse_args()
    law, delta = atoms()
    pi, boundary = finite_sum(64,law,delta)
    small, mean = direct(3)
    assert abs(finite_sum(3,law,delta)[0]-small) < 1e-14
    expected = math.fsum(m*(a-b*delta[0]-c*delta[1]) for (a,b,c),m in law)
    assert abs(expected-mean) < 1e-14
    assert boundary > 1e-9
    print(f"64-row pass probability {pi:.12f}; nearest occupied threshold distance {boundary:.9g}")
    print(f"per-row mean KL {mean:.12f}; expected 64-row excess {64*mean:.12f}")
    clocks(pi,64*mean)
    print("Paired historical score gaps at changed receipts 1..5:",inertia())
    if args.certify:
        certify(law,delta,boundary)
    if args.native:
        native_clocks()
