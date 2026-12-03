"""Prove emitted binary64 risk bounds by exact rational products on every sealed physical panel."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as F
import hashlib
import json
import math
from pathlib import Path
import struct
import time
import numpy as np
import transform_fixture as oracle
HERE=Path(__file__).resolve().parent;OUT=HERE/'results';SOURCE=HERE.parents[1]/'round_25/prototype/results'
def run(args):
    stem,meta,issues,modes=args;c=Counter();high=Counter()
    with np.load(OUT/meta['file']) as fp:
        eff=fp['effective_weights'];hashes=fp['forecast_hash'];lo=fp['lower'];hi=fp['upper']
    with np.load(SOURCE/(stem+'.npz')) as fp:
        for si,seed in enumerate(issues):
            a=fp[f'seed_{seed}_a_probabilities'];joint=fp[f'seed_{seed}_probabilities'][modes.index('bank')]
            q=a[modes.index('bank')];g=a[modes.index('domain_direct')];held=fp[f'seed_{seed}_assessment_mask']
            for t,(b,gg,j,hmask) in enumerate(zip(q,g,joint,held)):
                use=np.flatnonzero(b!=gg);known=int(hmask.sum());k=max(1,len(b)//10)
                for i,mode in enumerate(oracle.MODES):
                    c['intended_panels']+=1;c['considered_rows']+=len(b)
                    if t>=24:c['held_sets']+=1;c['held_rows']+=known
                    c['below_k_held_sets']+=int(t>=24 and known<k)
                    p=b.copy()
                    for n in use:p[n]=float(F(float(b[n]))+F(float(eff[si,i,t,n]))*(F(float(gg[n]))-F(float(b[n]))))
                    def commit():
                        moved=p!=b;pj=j.copy();pj[moved,0]=pj[moved,2]=.5*(1-p[moved]);pj[moved,1]=pj[moved,3]=.5*p[moved]
                        return hashlib.sha256(b'forecast\0'+struct.pack('<i',t)+pj.astype('<f8').tobytes()+p.astype('<f8').tobytes()).digest()
                    if commit()!=hashes[si,i,t].tobytes():
                        bracket=(lo[si,i,t],hi[si,i,t]) if mode.startswith('common') else None
                        p=np.asarray(oracle.plan(b,gg,mode,bracket)['p']);assert commit()==hashes[si,i,t].tobytes();c['exact_line_fallback']+=1
                    prices={n:max(oracle.label_ratios(F(float(b[n])),F(float(p[n])))) for n in use}
                    assert all(r>=1 for r in prices.values())
                    sorted_prices=sorted(prices.values(),reverse=True)
                    top=math.prod(sorted_prices[:k],start=F(1));assert top<=(1/oracle.RATIO)**k
                    point=max(sorted_prices,default=F(1))
                    if mode!='common_subset':assert point<=1/oracle.RATIO
                    largest=math.prod(sorted_prices[:known],start=F(1));observed=math.prod((z for n,z in prices.items() if hmask[n]),start=F(1))
                    assert observed<=largest and (known<k or largest<=(1/oracle.RATIO)**known)
                    c['exact_max_point_above_hourly_allowance']+=int(point>1/oracle.RATIO)
                    for tag,r,n in [('point',point,1),('top_k_mean',top,k),('held_mean',observed,known)]:
                        if n:high[mode+'_'+tag]=max(high[mode+'_'+tag],oracle.log_fraction(r)/n)
    return c,high
def main():
    start=time.monotonic();doc=json.loads((OUT/'issuance.json').read_text());assessment=json.loads((OUT/'assessment.json').read_text())
    assert assessment['issuance_sha256']==hashlib.sha256((OUT/'issuance.json').read_bytes()).hexdigest()
    args=[(k,v,doc['seeds'],doc['native']) for k,v in doc['stems'].items()]
    c=Counter();hi=Counter()
    with ProcessPoolExecutor(max_workers=2) as pool:
        for ct,mx in pool.map(run,args):
            c.update(ct)
            for k,x in mx.items():hi[k]=max(hi[k],x)
    rec=dict(status='PASS',exact_emitted_limit_violations=0,counts=c,maximum_mean_or_point_nats=hi,
        issuance_sha256=assessment['issuance_sha256'],audit_seconds=time.monotonic()-start,workers=2,
        verifier_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        method='Recover the issued float from its archived effective weight or the independent exact-line oracle and authenticate its original joint+direct commitment. Rank its exact adverse likelihood ratios. Use integer arithmetic to compare the top-K product, the published held-set product and the highest product for any same-size set. This also covers one-hour and sparse exceptions.')
    (HERE/'emitted_limits_verification.json').write_text(json.dumps(rec,indent=2)+'\n');print(rec['counts'])
if __name__=='__main__':main()
