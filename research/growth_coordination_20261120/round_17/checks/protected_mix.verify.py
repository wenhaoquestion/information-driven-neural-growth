"""Row-wise independent liability, exposure and proof checks on the R17 protection overlay."""
from collections import defaultdict
import csv
import gzip
import hashlib
from itertools import groupby, product
import json
import math
from pathlib import Path
import struct

import numpy as np

from protected_mix import simulate

HERE = Path(__file__).resolve().parent
DATA = HERE.parent/'evaluation'
ARMS = ('reference','uncapped','half','protected')


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def close(x,y):
    assert abs(x-y)<2e-9,(x,y)


def probs(r,p,lam):
    return [x+lam*(y-x) for x,y in zip(r,p,strict=True)]


def score(m,y):
    return -math.log(m) if y else -math.log1p(-m)


def delta(r,m,y):
    return score(m,y)-score(r,y)


def charge(r,p,lam):
    m=probs(r,p,lam)
    return math.fsum(max(delta(ref,mix,0),delta(ref,mix,1)) for ref,mix in zip(r,m,strict=True))


def check(clock, panels, published, delay, budget, solve=False):
    cash = budget
    escrows = {}
    months = published['months']
    journal = iter(published['events'])
    maxw = 0.
    max_scalar_error = 0.
    cum = defaultdict(list)
    def event(kind,now,origin):
        nonlocal maxw
        rec = next(journal)
        assert (kind,now,origin)==(rec['kind'],rec['event_index'],rec['panel'])
        open_w = math.fsum(x['W'] for x in escrows.values())
        close(rec['capital'],cash)
        close(rec['pending_charge'],open_w)
        close(rec['free_capital'],cash-open_w)
        risk = budget-cash+open_w
        close(rec['worst_prefix_excess'],risk)
        maxw = max(maxw,risk)
        assert risk<=budget+1e-9
    def settle(i,at):
        nonlocal cash
        bid = escrows.pop(i)
        r,p,y=panels[i]
        table=months[i]['realized']
        for arm,mixed in bid['forecasts'].items():
            known,low,high,total=[],[],[],[]
            for ref,m,label in zip(r,mixed,y,strict=True):
                if label<0:
                    ends=[delta(ref,m,k) for k in (0,1)]
                    low.append(min(ends));high.append(max(ends))
                else:
                    known.append(delta(ref,m,label));total.append(score(m,label))
            excess=math.fsum(known)
            cashgain=-excess-math.fsum(high)
            close(math.fsum(total),table[arm]['known_loss'])
            close(excess,table[arm]['known_excess'])
            close(excess+math.fsum(low),table[arm]['lower_excess'])
            close(-cashgain,table[arm]['upper_excess'])
            close(cashgain,table[arm]['pessimistic_gain'])
            cum[arm].append(excess)
            if arm=='protected':
                cash+=cashgain
                assert -cashgain<=bid['W']+1e-10
        event('release',at,i)
    for i,(r,p,y) in enumerate(panels):
        if i>=delay: settle(i-delay,i)
        month=months[i]
        free=cash-math.fsum(v['W'] for v in escrows.values())
        close(month['allowance'],free/2)
        lam=month['lambda']
        assert lam.hex()==month['lambda_hex']
        w=charge(r,p,lam)
        close(w,month['reservation'])
        close(charge(r,p,1.),month['uncapped_worst'])
        max_scalar_error=max(max_scalar_error,abs(w-month['reservation']))
        assert w<=free/2+1e-9
        if lam<1:
            # A small increment escapes last-bit discrepancies between independent log forms.
            hi=min(1.,lam+1e-8)
            assert charge(r,p,hi)>free/2-1e-10
        if solve:
            lo,hi=0.,1.
            if charge(r,p,1.)<=free/2:
                lo=1.
            else:
                for _ in range(48):
                    mid=(lo+hi)*.5
                    if charge(r,p,mid)<=free/2:lo=mid
                    else:hi=mid
            assert abs(lo-lam)<5e-11
        candidates=dict(reference=r,uncapped=p,half=probs(r,p,.5),protected=probs(r,p,lam))
        payload=b''.join(struct.pack('>d',x) for x in candidates['protected'])
        assert hashlib.sha256(payload).hexdigest()==month['probability_digest']
        escrows[i]=dict(W=w,forecasts=candidates)
        event('issue',i,i)
    for at in range(len(panels),len(panels)+delay):settle(at-delay,at)
    assert next(journal,None) is None
    close(maxw,published['maximum_prequential_liability'])
    close(cash,published['final_capital'])
    for a,values in cum.items():close(math.fsum(values),published['policy_totals'][a]['known_excess'])
    return dict(clock=clock,months=len(months),journal_entries=2*len(months),
                max_charge_discrepancy=max_scalar_error,maximum_prefix_liability=maxw)


def fixture():
    budget=.18
    x=[([.25,.75],[.8,.2],[-1,1]),([.6,.4],[.4,.6],[1,-1]),
       ([.4,.7],[.7,.3],[-1,0]),([.45,.45],[.45,.45],[1,0])]
    certs=[]
    for delay in (1,2):
        ary=[(f"toy{i}",np.array(r),np.array(p),np.array(y)) for i,(r,p,y) in enumerate(x)]
        s=simulate(ary,delay,budget)
        checked=check('fixture',x,s,delay,budget,solve=True)
        # Every completion of all permanently unknown labels preserves the guarantee
        # for the issued forecasts and every unresolved subset at each ledger prefix.
        missing=[(i,j) for i,(_,_,y) in enumerate(x) for j,v in enumerate(y) if v<0]
        max_completions=0.
        for fill in product((0,1), repeat=len(missing)):
            full=[list(z[2]) for z in x]
            for (i,j),v in zip(missing,fill,strict=True):full[i][j]=v
            for e in s['events']:
                issued=e['event_index'] if e['kind']=='issue' else e['event_index']-1
                spent=math.fsum(delta(rj,mj,yj) for i,(r,p,_) in enumerate(x) if i<=issued
                                for rj,mj,yj in zip(r,probs(r,p,s['months'][i]['lambda']),full[i],strict=True))
                assert spent<=e['worst_prefix_excess']+1e-12
                max_completions=max(max_completions,spent)
        assert s['months'][-1]['lambda']==1. and s['months'][-1]['reservation']==0.
        # Change the first unreleased outcomes, keeping the issued r and p unchanged.
        alt=[(stamp,r,p,np.where(y<0,0,1-y)) for stamp,r,p,y in ary]
        other=simulate(alt,delay,budget)
        assert [m['lambda'] for m in s['months'][:delay]]==[m['lambda'] for m in other['months'][:delay]]
        certs.append(dict(delay=delay,completions=2**len(missing),all_prefixes_checked=True,
                          max_realized_for_fixed_issued_grid=max_completions,**checked))
    return certs


def main():
    output=HERE/'protected_mix.json'
    audit=json.loads(output.read_bytes())
    data=DATA/'panels.csv.gz'
    assert sha(data)==audit['inputs']['panels.csv.gz']
    byclock=defaultdict(list)
    with gzip.open(data,'rt',newline='') as f:
        for (c,t), rows in groupby(csv.DictReader(f),lambda r:(r['clock'],int(r['block']))):
            if t<24:continue
            b=list(rows)
            v=([float(r['p_fixed_fit']) for r in b],[float(r['p_fit8']) for r in b],
               [int(r['y']) if r['y'] else -1 for r in b])
            byclock[c].append(v)
    results=[check(c,byclock[c],audit['clocks'][c],delay,audit['budget'],solve=True) for c,delay in [('delayed',2),('prompt',1)]]
    out=dict(protected_mix_sha256=sha(output),code_sha256=sha(Path(__file__)),all_passed=True,
             public=results,constructed_missingness=fixture())
    (HERE/'protected_mix.verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)


if __name__=='__main__':
    main()
