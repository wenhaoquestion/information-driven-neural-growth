"""Finite weighted warm-selection bounds for the 12-sign registered generator."""
import argparse
from itertools import combinations, product
import math
from pathlib import Path
import random
import sys

import numpy as np
from mpmath import iv


H = np.array([-1.05,-.25,.25,1.05])
OFFSETS = (-1.,-.5,.5,1.)
ROWS = 64
WIDTH = 12


def sigmoid(t):
    return 1/(1+np.exp(-t))


def interval_atoms(offset, proxy=False):
    """Finite row law using interval enclosures of all masses and log ratios."""
    mass, value = [], []
    for hh,w,y in product(("-1.05","-.25",".25","1.05"),(-1,1) if proxy else (1,),(0,1)):
        h = iv.mpf(hh)
        p = 1/(1+iv.exp(-(h+1)))
        a = iv.mpf(str(offset))*w
        mass.append((p if y else 1-p)/(8 if proxy else 4))
        value.append((a-1)*y+iv.ln(1+iv.exp(h+1))-iv.ln(1+iv.exp(h+a)))
    return tuple(zip(mass,value))


def mgf(t, weights, atoms):
    result=iv.mpf(1)
    for w in weights:
        result *= sum(p*iv.exp(t*w*x) for p,x in atoms)**ROWS
    return result


def other_bound(weights):
    # Fixed common tilt. Different rivals' scores can be dependent.
    tilt=iv.mpf("0.9")
    guard=iv.mpf("1e-10")
    total=iv.mpf(0)
    for proxy,offset,copies in [(False,0,1),(False,-.5,1),(False,-1,1),
                                (True,.5,130),(True,1,130)]:
        total += copies*iv.exp(tilt*guard)*mgf(tilt,weights,interval_atoms(offset,proxy))
    all_entries=total + iv.exp(tilt*guard)*mgf(tilt,weights,interval_atoms(.5))
    assert all_entries.b < iv.mpf(".0122")
    return total,all_entries


def frequency_screen(weights,last):
    """Integer lower bounds for the sine energy at every discarded Fourier frequency."""
    q, bins, scale = 1<<40, 1024, 1<<20
    # floor(lower endpoint) of sin² times scale is a conservative lookup on [0,1/2].
    lookup=np.array([max(0,int((scale*iv.sin(iv.pi*b/bins)**2).a))
                     for b in range(bins//2+1)],dtype=np.int64)
    fixed=[]
    for w in weights:
        value=q*w/128
        i=int(value.a)
        assert value.b <= i+1
        fixed.append(i)
    fixed=np.array(fixed,dtype=np.int64)
    assert last*int(fixed.max()) < 2**63
    keep=[]
    for start in range(1,last+1,32768):
        k=np.arange(start,min(start+32768,last+1),dtype=np.int64)
        residue=(k[:,None]*fixed)&(q-1)
        distance=np.maximum(0,np.minimum(residue,q-residue)-k[:,None])
        lower_bins=distance//(q//bins)
        # 128*min p(1-p) > 12; see the explicit interval check in half_tail.
        keep.extend(k[12*lookup[lower_bins].sum(axis=1)<40*scale])
    return keep


def half_tail(weights):
    """Bracket the half-offset tail with interval characteristic-function arithmetic."""
    sigma, period, high = iv.mpf("0.00001"), 64, 16
    guard=iv.mpf("1e-10")
    last=8_150_000
    assert (2*iv.pi*last*sigma/period).a > 8
    for h in ("-1.05","-.25",".25","1.05"):
        p=1/(1+iv.exp(-(iv.mpf(h)+1)))
        assert (128*p*(1-p)).a > 12
    keep=frequency_screen(weights,last)
    atoms=interval_atoms(.5)
    thresholds=(8*sigma+guard,-8*sigma-guard)
    arcs=[(high-low)/period for low in thresholds]
    for index in keep:
        k=int(index)
        omega=2*iv.pi*k/period
        cf=iv.exp(-((sigma*omega)**2)/2)
        for w in weights:
            cf *= sum(p*iv.exp(iv.j*omega*w*x) for p,x in atoms)**ROWS
        for j,low in enumerate(thresholds):
            coeff=(iv.exp(-iv.j*omega*low)-iv.exp(-iv.j*omega*high))/(2*iv.j*iv.pi*k)
            arcs[j] += 2*(coeff*cf).real
    alias=sum(mgf(t,weights,atoms)*iv.exp((t*sigma)**2/2-t*x)
              for t,x in ((2,high),(-2,high-period)))
    omitted=2/iv.pi*(1+iv.ln(last))*iv.exp(-40)+iv.exp(-32)/(32*iv.pi)
    normal_tail=iv.exp(-32)/(8*iv.sqrt(2*iv.pi))
    error=normal_tail+alias+omitted
    lo=(arcs[0]-error).a
    hi=(arcs[1]+error).b
    assert lo>0 and hi<iv.mpf(".002") and hi-lo<iv.mpf(".0000003")
    return lo,hi,alias,len(keep)


def capacity_cost(offset):
    # Given first anchor offset on AB, average risk over h,U,V. A legal proxy
    # contributes only an independent fair sign conditionally on these variables.
    h,u,v,w=np.array(list(product(H,(-1,1),(-1,1),(-1,1)))).T
    target = h+u-v
    truth=sigmoid(target)
    def risk(logit):
        return (np.logaddexp(0,logit)-truth*logit).mean()
    anchor=h+offset*u
    logits=[anchor]
    for pair in ([u,v,w] if not offset else [v,w]):
        logits.extend(anchor+d*pair for d in OFFSETS)
    return min(map(risk,logits))-risk(target)


def interval_half_cost():
    excess=[]
    choices=[("none",0)]+[(pair,d) for pair in ("CD","proxy") for d in OFFSETS]
    for pair,d in choices:
        cost=iv.mpf(0)
        for hh,u,v,w in product(("-1.05","-.25",".25","1.05"),(-1,1),(-1,1),(-1,1)):
            h=iv.mpf(hh)
            target=h+u-v
            fit=h+iv.mpf(".5")*u+d*(v if pair=="CD" else w)
            p=1/(1+iv.exp(-target))
            cost+=iv.ln(1+iv.exp(fit))-iv.ln(1+iv.exp(target))-p*(fit-target)
        excess.append(cost/32)
    winner=choices.index(("CD",-1.))
    assert all(excess[winner].b < x.a for i,x in enumerate(excess) if i!=winner)
    return excess[winner]


def bad_paths_and_risk():
    # Constant all-positive features, L=-.4, hence h=.25. Every pair aliases.
    normalizer=np.logaddexp(0.,.25+np.array(OFFSETS))-np.logaddexp(0.,.25)
    for successes,winner in ((36,0),(64,4)):
        gains=successes*np.array(OFFSETS)-ROWS*normalizer
        bank=np.r_[0.,np.tile(gains,66)]
        assert np.argmax(np.round(bank,12))==winner
    # If the first lex pair is a wrong proxy, enumerate every legal new B.
    raw=np.array(list(product((-1,1),repeat=WIDTH)),dtype=np.int8)
    z=np.tile(raw,(2,1))
    h=np.repeat((-.4,.4),len(raw))+.65*z[:,0]
    target=h+z[:,1]*z[:,2]-z[:,3]*z[:,4]
    p=sigmoid(target)
    def risk(eta):
        return (np.logaddexp(0.,eta)-p*eta).mean()
    anchor=h+z[:,0]*z[:,1]
    best=risk(anchor)
    for i,j in combinations(range(WIDTH),2):
        if (i,j)!=(0,1):
            best=min(best,*[risk(anchor+d*z[:,i]*z[:,j]) for d in OFFSETS])
    print("positive-probability warm paths select IDs 0 and 4; wrong proxy additive excess",
          best-risk(target), "per row,",10240*(best-risk(target)),"over shift")


def warm_replays(native=False):
    if native:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"prototype"))
        from anchor_head import AnchorHead
    pairs=list(combinations(range(WIDTH),2))
    ids=np.array(pairs)
    victories={1:0,2:0}
    smallest={1:math.inf,2:math.inf}
    for seed in range(91300,91324):
        perm=list(range(WIDTH))
        random.Random(seed+1_000_000).shuffle(perm)
        anchor,a,b=perm[:3]
        correct=4+4*pairs.index(tuple(sorted((a,b))))
        rng=random.Random(seed)
        blocks=[]
        scores=np.zeros(1+4*len(pairs))
        history=[]
        for _ in range(24):
            base=[]; signs=[]; labels=[]
            for _ in range(ROWS):
                z=tuple(2*rng.getrandbits(1)-1 for _ in range(WIDTH))
                h=.4*(2*rng.getrandbits(1)-1)+.65*z[anchor]
                base.append(1/(1+math.exp(-h)))
                signs.append(z)
                labels.append(int(rng.random()<1/(1+math.exp(-h-z[a]*z[b]))))
            q,z,y=np.array(base),np.array(signs),np.array(labels)
            blocks.append((q,z,y))
            h=np.log(q)-np.log1p(-q)
            sign=1-2*y
            truth_loss=np.logaddexp(0.,sign*h)
            uv=z[:,ids[:,0]]*z[:,ids[:,1]]
            losses = np.logaddexp(0.,sign[:,None,None]*(h[:,None,None]+uv[:,:,None]*OFFSETS))
            scores *= 2**(-.25)
            scores[1:] += np.sum(truth_loss[:,None,None]-losses,axis=0).ravel()
            history.append(scores.copy())
        for delay in (1,2):
            seen=history[24-delay]
            rounded=np.round(seen,12)
            winner=np.argmax(rounded)
            victories[delay]+=int(winner==correct)
            smallest[delay]=min(smallest[delay],np.sort(rounded)[-1]-np.sort(rounded)[-2])
            if native:
                head=AnchorHead(WIDTH,"warm_anchor",delay,24)
                for t in range(25):
                    if t>=delay: head.release(t-delay,blocks[t-delay][2])
                    q,z,_=blocks[min(t,23)]
                    panel=head.issue(t,q,z)
                assert panel.anchor_id==winner
                receipt=head.commission_receipt
                assert receipt["arrived_warm_valid_rows"]==ROWS*(25-delay)
                assert list(receipt["pending_warm_block_ids"])==list(range(25-delay,24))
    assert victories == {1:24,2:24} and all(v>3 for v in smallest.values())
    print("registered seeds, correct IDs and minimum first/second margins:",victories,smallest)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prototype",action="store_true",help="compare independent cut IDs to the production head")
    args=parser.parse_args()
    iv.dps=40
    cost=interval_half_cost()
    assert abs(float(cost.mid)-capacity_cost(.5))<1e-13
    print("additive excess per row with frozen +.5 AB and with empty:",float(cost.mid),capacity_cost(0.))
    bad_paths_and_risk()
    for blocks in (23,24):
        weights=[iv.power(2,-iv.mpf(j)/4) for j in range(blocks)]
        lo,hi,alias,freqs=half_tail(weights)
        others,elementary=other_bound(weights)
        effective=ROWS*sum(weights)**2/sum(w*w for w in weights)
        print(f"{blocks} blocks, effective rows {float(effective.mid):.3f}")
        print(f"  half-vs-full tails [{float(lo):.10f}, {float(hi):.10f}],"
              f" other union {float(others.b):.5g}, wrap bound {float(alias.b):.3g}, retained frequencies {freqs}")
        print(f"  elementary all-entry Chernoff bound {float(elementary.b):.8f}")
        print(f"  any commissioning error [{float(lo):.10f}, {float((hi+others).b):.10f}],"
              f" half chosen >= {float((lo-others).a):.10f},"
              f" expected additive oracle cost [{float(((lo-others)*cost*10240).a):.6f},"
              f" {float(((hi*cost+3*others)*10240).b):.6f}]")
    warm_replays(args.prototype)
