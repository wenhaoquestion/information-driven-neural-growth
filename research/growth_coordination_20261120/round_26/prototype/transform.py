"""Outcome-free Bernoulli loss caps at original binary64 inputs."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import math
import sys

import numpy as np

MODES = ('uniform', 'casewise', 'common_hour', 'common_subset')
EPSILON = math.log1p(1 / 20)
ALLOWANCE = 1 / 21
_A = Fraction(1, 21)
_ONE = Fraction(1)
_ZERO = Fraction(0)


@dataclass(frozen=True, slots=True)
class Result:
    mode: str
    a_probabilities: np.ndarray
    probabilities: np.ndarray | None
    weights: np.ndarray
    effective_weights: np.ndarray
    common_weight: float | None
    excess_zero: np.ndarray
    excess_one: np.ndarray
    worst_cost: np.ndarray
    severity: np.ndarray
    k: int
    severity_order: np.ndarray
    worst_order: np.ndarray
    order_sha256: str
    lower: float | None
    upper: float | None
    binding: bool
    residual: float | None
    top_k_cost: float
    max_cost: float
    guard_steps: np.ndarray
    work: dict

    @property
    def bracket_width(self):
        return None if self.lower is None else self.upper-self.lower


def _ro(a):
    a.setflags(write=False)
    return a


def _input(q, g, joint):
    q, g = np.asarray(q, dtype=np.float64), np.asarray(g, dtype=np.float64)
    if q.ndim != 1 or q.shape != g.shape or not np.all((q > 0) & (q < 1) & (g > 0) & (g < 1)):
        raise ValueError('expected matching vectors of finite interior direct probabilities')
    j = None if joint is None else np.asarray(joint, dtype=np.float64)
    if j is not None and (j.shape != (len(q), 4) or not np.all((0 < j) & (j < 1)) or np.any(abs(j.sum(axis=1)-1) > 1e-12)):
        raise ValueError('expected positive normalized original joint rows in 00,10,01,11 order')
    return q, g, j


def _severity(q, g):
    if q == g:
        return _ZERO
    return (g-q)/(1-q) if g > q else (q-g)/q


def _pay(groups, weight, work):
    # Compare product(1 - u*s) to (20/21)^K without transcendental rounding.
    ux, uy = weight.as_integer_ratio()
    num = den = 1
    for s, count in groups.items():
        d = uy * s.denominator
        num *= (21 * (d-ux*s.numerator))**count
        den *= (20 * d)**count
    work['exact_product_evaluations'] += 1
    work['exact_product_group_factors'] += len(groups)
    work['peak_product_integer_bits'] = max(work['peak_product_integer_bits'], num.bit_length(), den.bit_length())
    return num, den


def _slack(num, den):
    if num < den:
        raise ArithmeticError('infeasible lower endpoint')
    if num <= 2*den:
        return math.log1p((num-den)/den)
    # A wide product can exceed the floating-point dynamic range.
    if num.bit_length()-den.bit_length() < 1000:
        return math.log(num/den)
    return math.log(num)-math.log(den)


def _floor_positive(value):
    ans = float(value)
    return math.nextafter(ans, 0.) if Fraction(ans) > value else ans


def _common(mode, ordered, k, work):
    if not ordered or not ordered[0]:
        return 1., 1., (k if mode=='common_subset' else 1)*EPSILON
    if mode == 'common_hour' or k == 1:
        groups = {ordered[0]: 1}
        lo = _floor_positive(min(_ONE, _A/ordered[0]))
        num, den = _pay(groups, lo, work)
        return lo, (math.nextafter(lo, 1.) if lo < 1. else 1.), _slack(num, den)
    groups = Counter(ordered[:k])
    a, b = _pay(groups, 1., work)
    if a >= b:
        return 1., 1., _slack(a, b)
    # Approximate monotone bisection locates the near-adjacent endpoints.
    # Exact rational comparisons settle the final bracket, including ties.
    floats = [(float(s), count) for s, count in groups.items()]
    target = k*EPSILON
    left, right = 0., 1.
    while True:
        mid = (left+right)/2
        if mid == left or mid == right:
            break
        total = math.fsum(-n*math.log1p(-mid*s) for s, n in floats)
        work['floating_root_steps'] += 1
        work['floating_root_group_logs'] += len(floats)
        if total <= target:
            left = mid
        else:
            right = mid
    lo = left
    for _ in range(12):
        num, den = _pay(groups, lo, work)
        if num < den:
            lo = math.nextafter(lo, 0.)
            continue
        hi = math.nextafter(lo, 1.)
        a, b = _pay(groups, hi, work)
        if a < b:
            return lo, hi, _slack(num, den)
        lo = hi
    # Exact fallback also bounds work if approximate summation loses resolution.
    lo, hi = 0., 1.
    while math.nextafter(lo, 1.) < hi:
        mid = (lo+hi)/2
        a, b = _pay(groups, mid, work)
        work['exact_fallback_steps'] += 1
        if a >= b: lo = mid
        else: hi = mid
    num, den = _pay(groups, lo, work)
    return lo, hi, _slack(num, den)


def _signed(q, p):
    d = p-q
    # Near equality use relative changes based on the original direct values:
    # subtracting separately rounded complements would lose low-mass A signals.
    one = np.zeros_like(q)
    zero = np.zeros_like(q)
    moved = p != q
    near = moved & (abs(d) <= .5*p)
    one[near] = np.log1p(-d[near]/p[near])
    far = moved & ~near
    # frexp avoids subtracting two large log probabilities for subnormals.
    mq, eq = np.frexp(q[far]); mp, ep = np.frexp(p[far])
    one[far] = np.log(mq/mp)+(eq-ep)*math.log(2)
    near = moved & (abs(d) <= .5*(1-p))
    zero[near] = np.log1p(d[near]/(1-p[near]))
    far = moved & ~near
    zero[far] = np.log1p(-q[far])-np.log1p(-p[far])
    return zero, one


def _joint(joint, q, p):
    if joint is None: return None
    out = joint.copy()
    move = p != q
    if move.any():
        # Compute the less probable conditional branch directly and obtain the
        # other by complement within the group to conserve each A group's mass.
        old = joint[move]
        for ix, iy, mass in ((0,2,1.-p[move]),(1,3,p[move])):
            small_is_x = old[:,ix] <= old[:,iy]
            small = mass * (np.minimum(old[:,ix],old[:,iy])/(old[:,ix]+old[:,iy]))
            out[move,ix] = np.where(small_is_x,small,mass-small)
            out[move,iy] = np.where(small_is_x,mass-small,small)
    return _ro(out)


def _sort(sev):
    return np.asarray(sorted(range(len(sev)), key=sev.__getitem__, reverse=True), dtype='<i8')


def _work_memory(groups):
    size = sys.getsizeof(groups)
    for key,val in groups.items():
        size += sys.getsizeof(key) + sum(sys.getsizeof(x) for x in key) + sys.getsizeof(val)
        size += sum(sys.getsizeof(f)+sys.getsizeof(f.numerator)+sys.getsizeof(f.denominator) for f in val)
    return size


def issue_arm(mode, q, g, *, joint=None):
    if mode not in MODES: raise ValueError('unknown transform mode')
    q,g,joint = _input(q,g,joint)
    n = len(q); k = max(1,n//10)
    w = Counter(validated_direct_values=2*n,validated_joint_values=0 if joint is None else joint.size,
                input_rows=n,ranked_severity_rows=n,ranked_emitted_rows=n,scored_binary_label_cases=2*n)
    if np.array_equal(q,g):
        # A neutral issue has a known stable tie order and no scalar fit, root
        # or interpolation; preserve exact originals without enumerating prices.
        p=_ro(q.copy())
        j=None if joint is None else _ro(joint.copy())
        common=ALLOWANCE if mode=='uniform' else None if mode=='casewise' else 1.
        weights=_ro(np.full(n,ALLOWANCE if mode=='uniform' else 1.))
        zero=_ro(np.zeros(n))
        guard=_ro(np.zeros(n,np.uint8))
        order=_ro(np.arange(n,dtype='<i8'))
        digest=hashlib.sha256(order.tobytes()+order.tobytes()).hexdigest()
        lo=1. if mode.startswith('common_') else None
        slack=(EPSILON*(k if mode=='common_subset' else 1)) if lo is not None else None
        w.update(unchanged_input_rows=n,joint_copy_rows=n if j is not None else 0,
                 order_commitment_bytes_hashed=2*order.nbytes)
        w['identity_issue_fast_path']=1
        w['ranked_severity_rows']=w['ranked_emitted_rows']=w['scored_binary_label_cases']=0
        w['post_issue_state_bytes']=w['exact_input_group_estimate_bytes']=w['joint_lift_rows']=0
        w['no_growth_despite_disagreement_rows']=w['partial_growth_rows']=w['full_growth_rows']=0
        w['near_endpoint_guarded_rows']=w['exact_interpolations']=0
        w['shared_input_array_bytes']=q.nbytes+g.nbytes+(0 if j is None else j.nbytes)
        w['returned_array_bytes']=p.nbytes+weights.nbytes+zero.nbytes+guard.nbytes+order.nbytes+(0 if j is None else j.nbytes)
        return Result(mode,p,j,weights,zero,common,zero,zero,zero,zero,k,order,order,digest,lo,lo,False,slack,0.,0.,guard,dict(w))
    groups = {}
    specs = []
    for b,c in zip(q,g):
        key = (float(b),float(c))
        if key not in groups:
            if b==c:
                groups[key]=(_ZERO,_ZERO,_ZERO)
            else:
                fq,fg=map(Fraction,key)
                groups[key]=(fq,fg,_severity(fq,fg))
        specs.append(groups[key])
    w['distinct_input_pairs']=len(groups)
    severity = [r[2] for r in specs]
    order = _sort(severity)
    lower=upper=residual=common=None
    if mode.startswith('common_'):
        lower, upper, residual = _common(mode,[severity[i] for i in order],k,w)
        common=lower
    elif mode=='uniform':
        common=ALLOWANCE
    # Identical scalar pairs must receive the same rounded forecast, including
    # when they appear at different positions in an issue.
    booked={}
    for key,(fq,fg,s) in groups.items():
        if mode=='casewise':
            weight=min(_ONE,_A/s) if s else _ONE
        else:
            weight=_A if mode=='uniform' else Fraction(common)
        if not s or weight==1:
            emit=key[1]
            booked[key]=(emit,float(weight),float(1 if s else 0),s,False,0)
            continue
        ideal=fq+weight*(fg-fq)
        emit=float(ideal)
        fe=Fraction(emit)
        actual=_severity(fq,fe)
        beyond=(fe>ideal) if fg>fq else (fe<ideal)
        guarded=0
        if (mode!='common_subset' or k==1) and actual>_A:
            emit=math.nextafter(emit,key[0])
            fe=Fraction(emit); actual=_severity(fq,fe)
            guarded=1
            assert actual<=_A
        booked[key]=(emit,float(weight),float((fe-fq)/(fg-fq)),actual,beyond,guarded)
        w['exact_interpolations']+=1
    keys=list(zip(map(float,q),map(float,g)))
    records=[booked[key] for key in keys]
    if mode=='common_subset' and k>1:
        # Rounding may change the set of most expensive emitted rows.
        actual=[v[3] for v in records]
        before=_sort(actual)
        w['rounded_cap_check_rank_rows']+=n
        num,den=_pay(Counter(actual[i] for i in before[:k]),1.,w)
        if num<den:
            for key,(emit,weight,eff,s,beyond,guarded) in tuple(booked.items()):
                if not beyond:continue
                fq,fg,_=groups[key]
                emit=math.nextafter(emit,key[0]); fe=Fraction(emit)
                booked[key]=(emit,weight,float((fe-fq)/(fg-fq)),_severity(fq,fe),False,1)
            records=[booked[key] for key in keys]
            w['emitted_subset_guard_passes']+=1
    p=np.fromiter((r[0] for r in records),float,count=n)
    weights=np.fromiter((r[1] for r in records),float,count=n)
    effective=np.fromiter((r[2] for r in records),float,count=n)
    guards=np.fromiter((r[5] for r in records),np.uint8,count=n)
    actual=[r[3] for r in records]
    final=_sort(actual)
    if mode=='common_subset' and k>1 and w['emitted_subset_guard_passes']:
        a,b=_pay(Counter(actual[i] for i in final[:k]),1.,w)
        if a<b: raise ArithmeticError('emitted subset risk exceeded exact allowance')
    c0,c1=_signed(q,p)
    worst=np.maximum(c0,c1)
    sv=np.fromiter(severity,float,count=n)
    lifted=_joint(joint,q,p)
    order_hash=hashlib.sha256(order.tobytes()+final.tobytes()).hexdigest()
    w['near_endpoint_guarded_rows']=int(guards.sum())
    w['unchanged_input_rows']=int((q==g).sum())
    w['full_growth_rows']=int(((q!=g)&(p==g)).sum())
    w['partial_growth_rows']=int(((p!=q)&(p!=g)).sum())
    w['no_growth_despite_disagreement_rows']=int(((q!=g)&(p==q)).sum())
    w['joint_copy_rows']=n if joint is not None else 0
    w['joint_lift_rows']=int((p!=q).sum()) if joint is not None else 0
    w['post_issue_state_bytes']=0
    w['shared_input_array_bytes']=q.nbytes+g.nbytes+(0 if joint is None else joint.nbytes)
    arrays=[p,weights,effective,c0,c1,worst,sv,order,final,guards]
    w['returned_array_bytes']=sum(x.nbytes for x in arrays)+(0 if lifted is None else lifted.nbytes)
    w['exact_input_group_estimate_bytes']=_work_memory(groups)
    w['order_commitment_bytes_hashed']=order.nbytes+final.nbytes
    for x in arrays:_ro(x)
    return Result(mode,p,lifted,weights,effective,common,c0,c1,worst,sv,k,order,final,order_hash,lower,upper,
                  common is not None and lower is not None and lower<1.,residual,
                  math.fsum(float(worst[i]) for i in final[:k]),float(worst[final[0]]) if n else 0.,guards,dict(w))


def issue(q, g, *, joint=None):
    return {m:issue_arm(m,q,g,joint=joint) for m in MODES}


def subset_bound(result, indices):
    ids=np.asarray(indices)
    if (ids.ndim!=1 or (ids.size and (ids.dtype.kind not in 'iu' or ids.min()<0 or ids.max()>=len(result.worst_cost)))
            or len(np.unique(ids))!=len(ids)):
        raise ValueError('expected distinct original row indices')
    return math.fsum(float(result.worst_cost[i]) for i in ids)
