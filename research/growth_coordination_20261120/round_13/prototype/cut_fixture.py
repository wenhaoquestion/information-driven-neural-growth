"""Independent probability-domain example for warm masking, rereads and outstanding releases."""
from itertools import product
from pathlib import Path
import json
import math
import numpy as np

HERE=Path(__file__).resolve().parent
PAIR=[(0,1),(0,2),(1,3),(2,3)]
D=(-1.,-.5,.5,1.)
ENTRIES=[None]+[(i,j,d) for i,j in PAIR for d in D]
RETAIN=2**(-.25)


def candidate(q,z,entry):
    if entry is None: return q.copy()
    i,j,d=entry
    return q/(q+(1-q)*np.exp(-d*z[:,i]*z[:,j]))


def values(base,z,y,ids):
    ok=np.isfinite(y)
    pp=np.array([candidate(base,z,ENTRIES[idx]) for idx in ids])
    return -np.log(np.where(y[ok]==1,pp[:,ok],1-pp[:,ok])).sum(axis=1),int(ok.sum())


def build():
    grid=np.array(list(product((-1,1),repeat=4)),dtype=np.int8)
    rows=[]
    for t in range(5):
        z=np.tile(grid,((1,2,6,1,1)[t],1))
        q=1/(1+np.exp(-(.13*t+.30*z[:,0]-.24*z[:,3])))
        if t<2: y=(z[:,1]*z[:,3]>0).astype(float)
        else: y=(z[:,0]*z[:,2]<0).astype(float)
        y[::19]=np.nan
        rows.append((q,z,y))
    both={}
    all_ids=list(range(len(ENTRIES)))
    for delay in (1,2):
        # A warm block t becomes available before issue t+delay.
        arrived=list(range(3-delay+1))
        original=np.zeros(len(all_ids))
        for t in arrived:
            q,z,y=rows[t]; L,_=values(q,z,y,all_ids)
            original=RETAIN*original+L[0]-L
        A=int(np.argmax(np.round(original,12)))
        legal=[idx for idx,e in enumerate(ENTRIES) if e is None or A==0 or e[:2]!=ENTRIES[A][:2]]
        G=np.zeros(len(legal)); prior=np.r_[.5,np.full(len(legal)-1,.5/(len(legal)-1))]
        weights=prior.copy()
        def replay(t):
            nonlocal G,weights
            oq,x,labels=rows[t]
            a0=candidate(oq,x,ENTRIES[A])
            L,n=values(a0,x,labels,legal)
            G=RETAIN*G+(L[0]-L)
            if n:
                xw=weights*np.exp(-L/n)
                weights=.95*xw/xw.sum()+.05*prior
        for t in arrived: replay(t)
        def state():
            return dict(legal_ids=legal,scores=G.tolist(),winner_id=legal[int(np.argmax(np.round(G,12)))],bank_weights=weights.tolist())
        cut=state()
        q,z,y=rows[3]; a=candidate(q,z,ENTRIES[A]); winner=cut['winner_id']
        expert=np.array([candidate(a,z,ENTRIES[b]) for b in legal])
        first=dict(base=q.tolist(),A_only=a.tolist(),fixed_warm_two=candidate(a,z,ENTRIES[winner]).tolist(),
                   bank=(weights@expert).tolist())
        # For delay one, the next release is scored block 3. For delay two, it is the outstanding warm block 2.
        after_origin=4-delay
        replay(after_origin)
        both[str(delay)]=dict(arrived_warm_ids=arrived,pending_warm_ids=sorted(set(range(3))-set(arrived)),
            original_scores_at_cut=original.tolist(),anchor_id=A,cut=cut,first_scored_forecasts=first,
            next_release_origin=after_origin,after_next_release=state())
    assert both['1']['anchor_id']!=both['2']['anchor_id'] and all(v['anchor_id'] for v in both.values())
    source=[dict(base=q.tolist(),signs=z.tolist(),labels=[None if np.isnan(v) else int(v) for v in y]) for q,z,y in rows]
    return dict(width=4,warm_blocks=3,pairs=PAIR,entries=ENTRIES,rows=source,clocks=both)


if __name__=='__main__':
    path=HERE/'cut_fixture.json'
    document=json.dumps(build(),separators=(',',':'),allow_nan=False)+'\n'
    if path.exists():
        assert json.loads(path.read_text())==json.loads(document)
    else:
        path.write_text(document)
    print({k:v['anchor_id'] for k,v in build()['clocks'].items()})
