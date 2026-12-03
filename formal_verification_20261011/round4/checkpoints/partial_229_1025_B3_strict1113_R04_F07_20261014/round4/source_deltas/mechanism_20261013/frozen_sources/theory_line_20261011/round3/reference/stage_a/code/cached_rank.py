"""Bounded-memory float64 ablation ranking with legacy fallback for near ties.

Only fit data enter this drop-in ranking function. Work is a declared operation
proxy, not hardware FLOPs. The numerical envelope is an engineering policy;
the associated regression suite establishes its observed adequacy here.
"""
from __future__ import annotations
import math
import numpy as np
import adaptive_original as old
_LEGACY_RANK=old.rank_units


def stable_ce(logits, y):
    shifted = logits - logits.max(axis=1, keepdims=True)
    return np.log(np.exp(shifted).sum(axis=1)) - shifted[np.arange(len(y)), y]


def ce_work(n, c):
    # max, shift, exp, sum, scalar log / target subtraction / index allowance.
    return int(n * (4*c + 3))


def score_sort_work(n, e):
    # Per-example subtraction + reduction, and conservative comparison proxy.
    return int(e * (2*n + 1) + 6*e*math.ceil(math.log2(max(2,e))))


def old_extra_work(s, n, e):
    c=s['p']['c'].size
    # Legacy 5nc softmax allowance omits the nc output-bias additions too.
    return (e+1)*(ce_work(n,c)+n*c) + score_sort_work(n,e)


def old_common_work(s, n, e):
    d,h=s['p']['w'].shape;c=s['p']['c'].size
    # Each deletion really deep-copies and physically slices all state arrays.
    # Compute the destination byte count without actually constructing it.
    destination_bytes=old.state_bytes(s)-32*(d+1+c)-16
    copy_charge=4*(old.state_bytes(s)+destination_bytes)//8
    deleted_forward=int(2*n*(d*(h-1)+(h-1)*c)+n*(5*(h-1)+5*c))
    legacy=old.forward_work(s,n)+e*(deleted_forward+copy_charge)
    return int(legacy+old_extra_work(s,n,e))


def rank_units_original_common(s,x,y,event,cfg,ledger,diagnostics=None):
    e=int(np.count_nonzero(event-s['born']>=cfg['probation']))
    out=_LEGACY_RANK(s,x,y,event,cfg,ledger)
    ledger.add('ablation_common_correction',old_extra_work(s,len(y),e))
    if diagnostics is not None:
        diagnostics.append({'event':int(event),'width':old.width(s),'eligible':e,
                            'path':'original','common_work':old_common_work(s,len(y),e)})
    return out


def rank_units_cached(s,x,y,event,cfg,ledger,diagnostics=None):
    """Return `(sorted [(mean CE increase,index,id)], baseline CE vector)`.

    `diagnostics`, when supplied, is an appendable list. Ordinary callers can
    omit it. Any numerically ambiguous adjacent scores trigger the old ranking
    for all eligible units, guaranteeing its index/ID tie policy on that path.
    """
    n=len(y);d,h=s['p']['w'].shape;c=s['p']['c'].size
    eligible=np.flatnonzero(event-s['born']>=cfg['probation']);e=len(eligible)
    if x.dtype!=np.float64 or any(v.dtype!=np.float64 for v in s['p'].values()):
        out=rank_units_original_common(s,x,y,event,cfg,ledger)
        if diagnostics is not None:diagnostics.append({'event':int(event),'path':'dtype_fallback','eligible':e})
        return out
    p=s['p'];hidden=np.tanh(x@p['w']+p['b']);logits=hidden@p['v']+p['c']
    base=stable_ce(logits,y);scores=[]
    for j in eligible:
        deleted=logits-hidden[:,j,None]*p['v'][j,None,:]
        loss=stable_ce(deleted,y)
        scores.append((float((loss-base).mean()),int(j),int(s['ids'][j])))
    scores.sort()
    # Sum of absolute contributions bounds cancellation in the outgoing dot.
    absolute_bound=np.abs(hidden)@np.abs(p['v'])
    scale=max(1.,float(np.max(np.abs(logits))),float(np.max(absolute_bound)))
    tolerance=max(1e-12,128*np.finfo(np.float64).eps*(d+h+c+1)*scale)
    gaps=np.diff([r[0] for r in scores])
    ambiguous=bool(np.any(gaps<=2*tolerance))
    cache_forward=2*n*(d*h+h*c)+n*5*h+n*c+ce_work(n,c)
    deleted_updates=e*(2*n*c+ce_work(n,c))
    envelope_work=n*h+h*c+2*n*h*c+3*n*c+10+(max(0,e-1)*2)
    cache_work=int(cache_forward+deleted_updates+score_sort_work(n,e)+envelope_work)
    ledger.add('ablation',cache_work,n*(e+1))
    fallback_work=0
    if ambiguous or not np.isfinite([r[0] for r in scores]).all():
        # Charges include both the wasted cache and complete original path.
        scores,base=rank_units_original_common(s,x,y,event,cfg,ledger)
        fallback_work=old_common_work(s,n,e)
    if diagnostics is not None:
        # Conservative live-array bound including operands/CE temporaries,
        # excludes caller-owned x,y and model/optimizer state, includes abs(H).
        memory_bound=8*(3*n*h+10*n*c+8*n+2*h*c+e*4)
        if fallback_work:
            destination_bytes=old.state_bytes(s)-32*(d+1+c)-16
            memory_bound+=old.state_bytes(s)+destination_bytes+8*(3*n*h+10*n*c+8*n)
        diagnostics.append({'event':int(event),'width':h,'eligible':e,
            'path':'tie_fallback' if fallback_work else 'cached','tolerance':tolerance,
            'minimum_adjacent_gap':float(gaps.min()) if len(gaps) else None,
            'cached_work':cache_work,'fallback_work':fallback_work,
            'common_work':cache_work+fallback_work,
            'original_common_work':old_common_work(s,n,e),
            'working_array_upper_bytes':int(memory_bound),'unit_chunk_size':1})
    return scores,base
