"""Worked same-pair replacement boundary. Derive every gain directly from the issued odds."""
import json
import math
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
WARM=7
MODES=('joint','strict_joint','separate_no_fallback','separate')
ENTRIES=(0.,-1.,-.5,.5,1.)
# Signs (1, 1) make the pair product +1. Counts compress physically duplicated cases.
WARM_ROWS=[dict(q=q,ones=a,zeros=b,missing=c) for q,a,b,c in
           ((.50,1024,0,0),(.54,0,16,0),(.46,0,16,0),(.58,0,16,0),
            (.50,0,0,16),(.62,0,16,0),(.38,0,16,0))]
SCENARIOS={'weak_addition':dict(q=.5,ones=28,zeros=36,missing=3),
           'strong_addition':dict(q=.5,ones=16,zeros=48,missing=2),
           'joint_between_thresholds':dict(q=.6,ones=1,zeros=3,missing=1),
           'neither_step_qualifies':dict(q=.5,ones=4,zeros=4,missing=0),
           'empty_release':dict(q=.5,ones=0,zeros=0,missing=13)}


def probability(q,e):
    return q/(q+(1-q)*math.exp(-ENTRIES[e]))


def loss(row,e):
    p=probability(row['q'],e)
    return -row['ones']*math.log(p)-row['zeros']*math.log1p(-p)


def build():
    clocks={}
    for d in (2,1):
        early=list(range(WARM-d+1)); raw=np.zeros(len(ENTRIES));hist=early[-4:]
        for t in early:
            row=WARM_ROWS[t]
            raw=2**(-.25)*raw+loss(row,0)-np.array([loss(row,e) for e in range(len(ENTRIES))])
        a=int(np.argmax(np.round(raw,12)))
        costs=[sum(loss(WARM_ROWS[t],e) for t in hist) for e in range(len(ENTRIES))]
        nominee=min(range(len(costs)),key=lambda j:(round(costs[j],10),int(j>0),j))
        assert (a,nominee)==(4,1)
        cases={}
        for name,row in SCENARIOS.items():
            s,k,n=loss(row,a),loss(row,0),loss(row,nominee)
            gst,gsk,gkt=s-n,s-k,k-n
            assert abs(gst-gsk-gkt)<1e-12
            branches={}
            for mode in MODES:
                if row['ones']+row['zeros']==0: branch='S'
                elif mode=='joint':branch='T' if gst>=math.log(10) else 'S'
                elif mode=='strict_joint':branch='T' if gst>=math.log(20) else 'S'
                elif gst>=math.log(20) and gkt>=math.log(10):branch='T'
                elif mode=='separate' and gsk>=math.log(20):branch='K'
                else:branch='S'
                target={'S':(a,), 'K':(), 'T':(nominee,)}[branch]
                branches[mode]=dict(decision=branch,ordinary_state=target,terminal_state=(a,),
                                    ordinary_effective_issue=WARM+d if branch!='S' else None)
            cases[name]=dict(row=row,p_S=probability(row['q'],a),p_K=row['q'],p_T=probability(row['q'],nominee),
                             L_S=s,L_K=k,L_T=n,G_ST=gst,G_SK=gsk,G_KT=gkt,branches=branches)
        clocks[str(d)]=dict(arrived=early,pending=sorted(set(range(WARM))-set(early)),four_block_history=hist,
                            original_scores=raw.tolist(),ranking_losses=costs,A=a,S=[a],T=[nominee],K=[],cases=cases)
    return dict(width=2,pairs=[[0,1]],signs=[1,1],offsets=ENTRIES,warm=WARM_ROWS,clocks=clocks)


if __name__=='__main__':
    doc=build()
    file=HERE/'branch_fixture.json'
    raw=json.dumps(doc,indent=2,allow_nan=False)+'\n'
    if file.exists():
        assert json.loads(file.read_text())==json.loads(raw)
    else:file.write_text(raw)
    for name,c in doc['clocks']['2']['cases'].items():
        print(name,tuple(round(c[k],3) for k in ('G_ST','G_SK','G_KT')),[v['decision'] for v in c['branches'].values()])
