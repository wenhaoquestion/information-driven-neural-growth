"""Prespecified study axes, reporting windows and physical-hour decision rules."""
import csv
import hashlib
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
LAWS=('common_subgroup','common','persistent','transient','stationary')
SCENARIOS=('permanent',)
MODES=('base','warm_root','warm_tree','topology','immediate','original','unguarded','guarded',
       'unguarded_no_fallback','guarded_no_fallback','root','bank','truth')
SEEDS=range(92200,92224)
CLOCKS=(2,1)
WINDOWS={'full':(24,216),'stable':(24,56),'changed':(56,216),'phase_one':(56,120),'phase_two':(120,216),
         'early_phase_one':(56,72),'early_phase_two':(120,136),'transient_after':(72,216)}
SCHEDULES=('a_busy','exclusive')
LAW_NAMES=('Common shift then subgroup','Common shift','Persistent subgroup','Short-lived subgroup','Stationary')
POLICY_NAMES=('Base','Fixed warm root','Fixed warm tree','Warm topology, refitted','Immediate growth',
              'Original log(10) gate','Unguarded with fallback','Parent-tested with fallback',
              'Unguarded without fallback','Parent-tested without fallback','Refitted A root','Fixed A bank','Generating law')
ORDER=('guarded','unguarded','guarded_no_fallback','unguarded_no_fallback','original','root','bank',
       'immediate','topology','warm_tree','warm_root','base','truth')


def write(path,rows):
    with path.open('w',newline='') as out:
        wr=csv.DictWriter(out,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)


def estimate(values):
    x=np.asarray(values,float);avg=x.mean();radius=1.96*x.std(ddof=1)/np.sqrt(len(x))
    return dict(n=len(x),mean=float(avg),lo=float(avg-radius),hi=float(avg+radius),
                positive=int((x>1e-8).sum()),tied=int((abs(x)<=1e-8).sum()),negative=int((x< -1e-8).sum()))


def tie_ranks():
    out=np.empty((192,64,2),dtype=np.uint8)
    for t in range(24,216):
        def key(j):
            h,side=divmod(j,2)
            tag=f"R19-synthetic|{t}|{h}|{('N','S')[side]}"
            return hashlib.sha256(tag.encode()).digest(),h,side
        out[t-24].flat[sorted(range(128),key=key)]=np.arange(128)
    return out


def decisions(a,p,ranks):
    shape=a.shape
    # IDs are 2*hour plus one when B is chosen; the A-only schedule always has even IDs.
    ra,rb=ranks[...,0],ranks[...,1]
    ap_order=np.lexsort((np.broadcast_to(ra,shape),-a),axis=-1)
    b=(p[...,2]>p[...,1])|((p[...,2]==p[...,1])&(rb<ra))
    rank=np.where(b,rb,ra);v=np.where(b,p[...,2],p[...,1])
    ex_order=np.lexsort((rank,-v),axis=-1)
    ex_id=2*np.arange(64)+b
    result=np.stack((2*ap_order[...,:6],np.take_along_axis(ex_id,ex_order[...,:6],axis=-1)),axis=2)
    ties=[]
    for prices,order in [(a,ap_order),(v,ex_order)]:
        last=np.take_along_axis(prices,order[...,5:6],axis=-1)
        ties.append((prices==last).sum(axis=-1)>6-(prices>last).sum(axis=-1))
    return result.astype('u1'),np.stack(ties,axis=2)
