"""Worst fresh-review pass probabilities with the issued incumbent marginals fixed."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from fractions import Fraction
import gzip
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import sys

import numpy as np


ROUND = Path(__file__).resolve().parents[1]
ARMS = ("permanent", "replaceable")


def capped_mass(ordered, k):
    """Largest branch mass with conditional weighted mean of at least k."""
    weighted = sum(b*w for b,w in ordered)
    used = 0
    bound = Fraction(1)
    for b,w in ordered:
        bound = min(bound, weighted/(k-used))
        used += w
        weighted -= b*w
        if used >= k:
            return bound
    return Fraction(0)


def mixed_certificate(b, weights, ordered, k):
    s = capped_mass(ordered,k)
    unique = sorted(set(weights))
    floor_bound = capped_mass(ordered,k+max(weights)-1)
    if len(unique)!=2 or not s:
        return s, floor_bound, None
    u = [min(Fraction(1), v/s) for v in b]
    groups = [[v for v,w in zip(u,weights) if w==a] for a in unique]
    totals = [sum(group) for group in groups]
    if sum(a*t for a,t in zip(unique,totals)) != k:
        return s, floor_bound, None
    a,h = unique
    boundary = [(x,(k-a*x)//h) for x in range(len(groups[0])+1)
                if (k-a*x)%h==0 and 0 <= (k-a*x)//h <= len(groups[1])]
    below = [pair for pair in boundary if pair[0] <= totals[0]]
    above = [pair for pair in boundary if pair[0] >= totals[0]]
    if not below or not above:
        return s, floor_bound, None
    lo,hi = below[-1], above[0]
    mix = Fraction(1) if lo==hi else (hi[0]-totals[0])/(hi[0]-lo[0])
    assert all(mix*x+(1-mix)*y==t for x,y,t in zip(lo,hi,totals))
    slack = []
    for group,n0 in zip(groups,lo):
        bottom = [max(0,v-(1-mix)) for v in group]
        top = [min(mix,v) for v in group]
        left,right = mix*n0-sum(bottom),sum(top)-mix*n0
        if min(left,right)<0:
            return s, floor_bound, None
        slack.append([float(left),float(right)])
        # Explicitly allocate the first branch's mass. The second branch gets
        # each remaining marginal, so its coordinate bounds and sums also hold.
        rem = left
        load = bottom.copy()
        for i,(l,r) in enumerate(zip(bottom,top)):
            add = min(rem,r-l)
            rem -= add
            load[i] += add
        assert rem==0 and sum(load)==mix*n0
        assert all(0<=m<=mix and 0<=v-m<=1-mix for m,v in zip(load,group))
    certificate = dict(weights=unique, sizes=list(map(len,groups)), conditional_counts=list(map(float,totals)),
                       count_pairs=(lo,hi), left_mass=float(mix), slack=slack)
    return s, floor_bound, certificate


def bounds(p, gap):
    """Bound the largest pass probability. Signed logit gaps are exact half-integers."""
    informative = gap != 0
    d = np.abs(gap[informative])
    b = np.where(gap[informative]>0, p[informative], 1-p[informative])
    if not len(d):
        return dict(kind="impossible", informative=0, cutoff=None, lattice=None, lower=0., upper=0.)
    doubled = np.rint(2*d).astype(int)
    assert np.array_equal(2*d, doubled)
    span = int(np.gcd.reduce(doubled))
    step = span/2
    weights = doubled//span
    offset = math.fsum(np.log1p(b*np.expm1(d)))
    raw_cutoff = (math.log(10.)+offset)/step
    # Verify separation from an integer for each analyzed sealed panel.
    assert abs(raw_cutoff-round(raw_cutoff)) > 1e-9
    k = math.ceil(raw_cutoff)
    if int(weights.sum()) < k:
        return dict(kind="impossible", informative=len(d), cutoff=k, lattice=step, lower=0., upper=0.)
    # Treat each binary64 marginal, and its complement, as exact rationals.
    exact_b = [Fraction(float(v)) if shift>0 else 1-Fraction(float(v))
               for v,shift in zip(p[informative],gap[informative])]
    integer_weights = list(map(int,weights))
    ordered = sorted(zip(exact_b,integer_weights),reverse=True)
    mixed = len(set(doubled))>1
    if mixed:
        exact_upper, rounding, certificate = mixed_certificate(exact_b,integer_weights,ordered,k)
    else:
        exact_upper = capped_mass(ordered,k)
    order = np.argsort(-b)
    b, weights = b[order], weights[order]
    used = 0
    common = None
    upper = 1.
    # Remove the highest-marginal coordinates while their weight is below k.
    # Each residual constraint bounds s by a ratio.
    for j, (bi, w) in enumerate(zip(b,weights)):
        upper = min(upper, math.fsum(weights[j:]*b[j:])/(k-used))
        used += int(w)
        if used >= k:
            common = float(bi)
            break
    assert common is not None and common <= upper+1e-12
    assert abs(float(exact_upper)-upper) < 1e-12
    upper = float(exact_upper)
    extra = {}
    lower = upper
    kind = "sharp"
    if mixed:
        lower = upper if certificate else max(common,float(rounding))
        kind = "sharp_mixed" if certificate else "bounded"
        extra = dict(rounding=float(rounding),two_group=certificate)
    return dict(kind=kind, informative=len(d), cutoff=k, lattice=step, lower=lower, upper=upper, common=common, **extra)


def analyze(p, a, gap, y):
    """Use sealed probabilities and confirm declared shift on the full issued panel."""
    assert p.shape == a.shape == gap.shape == y.shape and np.all((0<p)&(p<1)&(0<a)&(a<1))
    assert np.all(np.isin(y,(-1,0,1)))
    issued_gaps = np.log(a)-np.log1p(-a)-np.log(p)+np.log1p(-p)
    assert np.max(abs(issued_gaps-gap),initial=0.) < 1e-9
    valid = y>=0
    p, a, gap, y = p[valid], a[valid], gap[valid], y[valid]
    result = bounds(p,gap)
    gain = math.fsum(np.where(y, np.log(a)-np.log(p), np.log1p(-a)-np.log1p(-p)))
    aligned = np.where(gap>0,y,1-y)
    ds = np.abs(gap)
    b = np.where(gap>0,p,1-p)
    declared_gain = math.fsum(ds*aligned-np.log1p(b*np.expm1(ds)))
    assert abs(gain-declared_gain) < 1e-8
    votes = float(ds@aligned)
    passes = len(y)>0 and gain>=math.log(10.)
    if result["cutoff"] is not None:
        assert passes == (votes>=result["lattice"]*result["cutoff"])
        certify_sealed_cutoff(p,a,gap,result["lattice"],result["cutoff"])
    return dict(**result, valid=len(y), gain=gain, qualified=passes)


def certify_sealed_cutoff(p, a, gap, lattice, k):
    """Certify the same pass sets for every assignment of the sealed binary64 odds."""
    from mpmath import iv

    iv.dps = 40
    base = iv.mpf(0)
    error = iv.mpf(0)
    for (inc,challenge,d),count in Counter(zip(p,a,gap)).items():
        b,c = iv.mpf(float(inc)),iv.mpf(float(challenge))
        if d<0:
            b,c = 1-b,1-c
        loss0 = iv.ln((1-c)/(1-b))
        base += count*loss0
        error += count*abs(iv.ln(c/b)-loss0-abs(float(d)))
    threshold = iv.ln(10)
    assert base+(k-1)*lattice+error < threshold <= base+k*lattice-error


def native_separation(q, old, new, y, result, review):
    # Recreate the sealed raw logits and both per-label native np.logaddexp losses.
    valid = y>=0
    q,old,new = q[valid],old[valid],new[valid]
    eta = np.log(q)-np.log1p(-q)
    o,n = eta+old,eta+new
    sign = 1-2*y[valid]
    gain = float(np.logaddexp(0.,sign*o).sum()-np.logaddexp(0.,sign*n).sum())
    assert gain==review["gain"]
    gap = new-old
    o0,o1,n0,n1 = (np.logaddexp(0.,v) for v in (o,-o,n,-n))
    base,error,loss_cap = Fraction(0),Fraction(0),Fraction(0)
    for terms,count in Counter(zip(o0,o1,n0,n1,gap)).items():
        l0,l1,m0,m1,d = map(lambda t: Fraction(float(t)),terms)
        g0,g1 = l0-m0,l1-m1
        if d<0:
            g0,g1 = g1,g0
        base += count*g0
        error += count*abs(g1-g0-abs(d))
        loss_cap += count*(max(l0,l1)+max(m0,m1))
    # Any ordinary binary64 sum of these nonnegative entries has relative
    # forward error bounded by gamma_(n-1). Include the final subtraction.
    eps = Fraction(1,2**53)
    gamma = len(q)*eps/(1-len(q)*eps)
    error += (gamma+eps*(1+gamma))*loss_cap
    k,step = result["cutoff"],Fraction(result["lattice"])
    threshold = Fraction(float(review["threshold"]))
    slack = min(threshold-(base+(k-1)*step+error),base+k*step-error-threshold)
    assert slack>0
    return float(slack),float(error)


def small_check():
    from scipy.optimize import linprog

    samples = [([.5]*6, [2.]*6), ([.13,.25,.35,.4,.5,.7,.9], [1.,-1.,1.,-1.,1.,-1.,1.]),
               ([.1,.15,.25,.35,.55,.7,.8], [.5,-1.,2.,-1.5,.5,2.,-1.])]
    for prob,gap in samples:
        p, gap = np.array(prob), np.array(gap)
        result = bounds(p,gap)
        b = np.where(gap>0,p,1-p)
        states = np.array(list(product((0,1),repeat=len(p))))
        passes = (states@np.abs(gap)>=result["lattice"]*result["cutoff"]).astype(float)
        lp = linprog(-passes, A_eq=np.vstack((np.ones(len(states)),states.T)),
                     b_eq=np.r_[1.,b], bounds=(0,None), method="highs")
        assert lp.success and result["lower"]-1e-10 <= -lp.fun <= result["upper"]+1e-10
        print("Tiny exhaustive LP", result["kind"], "bounds", (result["lower"],result["upper"]),
              "exact",round(-lp.fun,9))
    assert abs(bounds(np.full(64,.5),np.ones(64))["upper"]-16/21)<1e-14


def fixture():
    sys.path.insert(0,str(ROUND/"prototype"))
    from panel_head import PanelHead

    n,warm,L = 64,8,2
    z = np.ones((n,2),dtype=np.int8)
    p = np.resize([.2,.4,.6,.8],n)
    h = PanelHead(2,"replaceable",L,warm)
    for t in range(warm+1):
        if t>=L:
            h.release(t-L,np.ones(n,dtype=int))
        issue = h.issue(t,p,z)
    assert issue.incumbent_id == 0 and issue.nominee_id == 4
    h.release(warm-1,np.ones(n,dtype=int))
    h.issue(warm+1,p,z)
    y = np.ones(n,dtype=int)
    review = h.release(warm,y,terminal=True)["review"]
    result = analyze(issue.probabilities,issue.shadow_probabilities,np.ones(n),y)
    assert review["qualified"] and not review["installed"] and abs(review["gain"]-result["gain"])<1e-10
    print("Production 64-row heterogeneous-marginal fill",json.dumps(result,sort_keys=True))


def signed_row(stamp):
    t = datetime.fromisoformat(stamp)
    bits = ([t.hour>=k for k in range(1,24)] + [t.month>=k for k in range(2,13)]
            + [t.weekday()<5,t.weekday()==5,t.weekday()==6])
    return 2*np.asarray(bits,dtype=np.int8)-1


def offset(signs,entry):
    if entry is None:
        return np.zeros(len(signs))
    i,j,d = entry
    return d*signs[:,i]*signs[:,j]


def seattle(root):
    receipt = json.loads((root/"execution_receipt.json").read_text())
    for name in ("panels.csv.gz","issues.jsonl.gz","domain.json"):
        with (root/name).open("rb") as f:
            assert hashlib.file_digest(f,"sha256").hexdigest() == receipt["sha256"][name]
    entries = json.loads((root/"domain.json").read_text())["entries"]
    groups = defaultdict(list)
    with gzip.open(root/"panels.csv.gz","rt",newline="") as f:
        for row in csv.DictReader(f):
            if row["phase"] == "scored":
                groups[row["clock"],int(row["block"])].append(row)
    opened, closed = {}, set()
    reports = []
    with gzip.open(root/"issues.jsonl.gz","rt") as f:
        for line in f:
            rec = json.loads(line)
            clock = rec["clock"]
            if rec["kind"]=="issue" and rec["phase"]=="scored":
                for arm in ARMS:
                    ids = rec["arms"][arm]
                    if ids["nominee_id"] is not None:
                        opened[clock,arm,rec["block"]] = (ids["incumbent_id"],ids["nominee_id"])
            for arm in ARMS:
                review = ((rec.get("release") or {}).get(arm) or {}).get("review")
                if not review:
                    continue
                origin = review["block_id"]
                key = (clock,arm,origin)
                assert key in opened and key not in closed
                old,new = opened[key]
                assert (old,new) == (review["incumbent_id"],review["nominee_id"])
                rows = groups[clock,origin]
                signs = np.array([signed_row(r["timestamp"]) for r in rows])
                q = np.array([float(r["p_base"]) for r in rows])
                p = np.array([float(r["p_"+arm]) for r in rows])
                a = np.array([float(r["shadow_"+arm]) for r in rows])
                y = np.array([int(r["y"]) if r["y"] else -1 for r in rows])
                lo,hi = offset(signs,entries[old]),offset(signs,entries[new])
                for raw,off in ((p,lo),(a,hi)):
                    assert np.max(np.abs(raw - q/(q+(1-q)*np.exp(-off)))) < 3e-15
                result = analyze(p,a,hi-lo,y)
                assert result["valid"] == review["valid_count"] and result["qualified"] == review["qualified"]
                assert abs(result["gain"]-review["gain"]) < 1e-7
                if result["cutoff"] is not None:
                    slack,error = native_separation(q,lo,hi,y,result,review)
                    result.update(native_min_slack=slack,native_error_bound=error)
                closed.add(key)
                reports.append(dict(clock=clock,arm=arm,month=rows[0]["month"],old=old,new=new,
                                    terminal=review["terminal"],**result))
    assert closed==opened.keys()
    print(json.dumps(reports,indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seattle",type=Path,metavar="RELEASED_LEDGER_DIRECTORY")
    args = parser.parse_args()
    if args.seattle:
        seattle(args.seattle)
    else:
        small_check()
        fixture()
