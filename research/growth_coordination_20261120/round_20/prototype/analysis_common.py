"""Frozen labels, windows, tie order and shared numerical primitives for reporting."""
import csv
import hashlib
from itertools import combinations
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
LAWS=('hetero','stationary','volume')
SCENARIOS=('random','complete','observed_north','hidden_south')
TITLES=('Heterogeneous direction','Stationary','Shared volume')
MASK_LABELS=('Random outage','Complete telemetry','Report depends on observed north','Report depends on hidden south')
MODES=('base','warm_root','warm_tree','cc','co','oc','oo','root_cc','root_oo','bank_cc','bank_oo','immediate_oo','truth')
LABELS=('Unedited joint base','Fixed warm root','Fixed warm tree','Complete / complete','Complete / observed','Observed / complete','Observed / observed',
        'Complete-only root','Observed-reading root','Complete-only stump bank','Observed-reading stump bank','Immediate observed tree','Generating law')
SCHEDULES=('exclusive','base_hours','busy')
CLOCKS=(2,1)
WINDOWS={'full':(24,216),'stable':(24,56),'changed':(56,216),'early':(56,72),'late':(72,216)}
SEEDS=range(92000,92024)
PRIORITY=('oo','cc','co','oc','root_oo','root_cc','bank_oo','bank_cc','immediate_oo','warm_tree','warm_root','base','truth')


def write(path, rows):
    with path.open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)


def estimate(vals):
    vals=np.asarray(vals,float);avg=float(np.mean(vals));half=1.96*np.std(vals,ddof=1)/np.sqrt(len(vals))
    return dict(n=len(vals),mean=avg,lo=avg-half,hi=avg+half,lower=int((vals< -1.e-8).sum()),
                tied=int((abs(vals)<=1.e-8).sum()),higher=int((vals>1.e-8).sum()))


def tie_ranks():
    out=np.empty((192,64,2),dtype=np.uint8)
    for issue in range(24,216):
        def key(entry):
            hour,k=divmod(entry,2);card=('N','S')[k]
            return hashlib.sha256(f'R19-synthetic|{issue}|{hour}|{card}'.encode()).digest(),hour,k
        out[issue-24].flat[sorted(range(128),key=key)]=np.arange(128)
    return out


def marginals(p):
    return np.stack((p[...,1]+p[...,3],p[...,2]+p[...,3]),axis=-1)


def candidates(prices,ranks):
    # Within-hour direction and across-hour ranking share the same tie order.
    side=((prices[...,1]>prices[...,0])|((prices[...,1]==prices[...,0])&(ranks[...,1]<ranks[...,0])))
    directed=2*np.arange(64)+side
    v=np.where(side,prices[...,1],prices[...,0]);rank=np.where(side,ranks[...,1],ranks[...,0])
    order=np.lexsort((rank,-v),axis=-1)
    cut=np.take_along_axis(v,order[...,5:6],axis=-1)
    boundary=((v==cut).sum(axis=-1)>6-(v>cut).sum(axis=-1))
    return directed,order,boundary


def issue_choices(joint,ranks):
    exclusive=joint[...,1:3];busy=marginals(joint);dirs,order,tie=candidates(exclusive,ranks)
    bdir,border,btie=candidates(busy,ranks)
    base_hours=np.broadcast_to(order[:,0:1,...,:6],order.shape[:-1]+(6,))
    choices=[np.take_along_axis(dd,hh,axis=-1) for dd,hh in ((dirs,order[...,:6]),(dirs,base_hours),(bdir,border[...,:6]))]
    return (np.stack(choices,axis=2).astype(np.uint8),
            np.stack((tie,np.broadcast_to(tie[:,0:1],tie.shape),btie),axis=2))


def all_pairs(per,law,seed,window,handle):
    for d in CLOCKS:
        for a,b in combinations(PRIORITY,2):handle(law,seed,d,window,a,b,per[d,a],per[d,b])
    for m in MODES:handle(law,seed,'2-minus-1',window,m,m,per[2,m],per[1,m])
