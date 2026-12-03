"""A reached one-edit local minimum after a change of feature support."""

from itertools import combinations, product
from math import log, cosh
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"prototype"))
from edit_head import EditHead


def build():
    cube=np.array(list(product((-1,1),repeat=7)),dtype=np.int8)
    states=[None]+[(i,j,d) for i,j in combinations(range(7),2) for d in (-1.,-.5,.5,1.)]
    a=states.index((4,5,1.))
    b=states.index((4,6,-1.))
    old=tuple(sorted((a,b)))
    target=tuple(sorted((states.index((0,1,1.)),states.index((2,3,-1.)))))
    panels=[]
    for phase in ("warm","old","new"):
        support=cube[cube[:,5]==cube[:,6]] if phase=="new" else cube
        z=np.repeat(support,8,axis=0)
        if phase=="new":
            u=support[:,0]*support[:,1]
            v=support[:,2]*support[:,3]
            successes=4+3*(u-v)//2     # 1, 4 or 7 per eight repeated inputs
        else:
            j=support[:,4]*support[:,5]
            k=support[:,4]*support[:,6]
            successes=4+4*j if phase=="warm" else 4+2*(j-k)
        y=(np.arange(8)<successes[:,None]).reshape(-1).astype(int)
        panels.append((np.full(len(y),.5),z,y))
    return panels,a,old,target,states


def replay(lag):
    panels,a,old,target,entries=build()
    schedule=[0]*6+[1]*16+[2]*12
    head=EditHead(7,"mutable_two",lag,6)
    first_old=None
    for t,ph in enumerate(schedule):
        if t>=lag:
            head.release(t-lag,panels[schedule[t-lag]][2])
        q,z,y=panels[ph]
        row=head.issue(t,q,z)
        if t==6:
            assert row.anchor_id==a
        if row.served_state==old and first_old is None:
            first_old=t
        if ph==2:
            assert row.served_state==old and row.challenger_state is None
            np.testing.assert_array_equal(row.probabilities,q)
    assert first_old is not None and first_old<22
    # Ranking diagnostics on the last four arrived new panels.
    local=head.neighborhood_losses(old)
    n=4*len(y)
    less=min((value-local[old])/n for s,value in local.items() if s!=old)
    assert abs(less-(.5*log(cosh(1))-.1875))<1e-13
    def loss(s):
        eta=np.zeros_like(q)
        for idx in s:
            i,j,d=entries[idx]
            eta+=d*z[:,i]*z[:,j]
        return np.logaddexp(0.,(1-2*y)*eta).mean()
    gain=loss(old)-loss(target)
    assert abs(gain-(.375-.5*log(cosh(1))))<1e-13
    for t in range(len(schedule)-lag,len(schedule)):
        head.release(t,panels[schedule[t]][2],terminal=True)
    print(f"L={lag}: warm ID {a}, state {old} reached on global issue {first_old}. "
          f"Every other neighbor loses at least {less:.9f} nat/row; "
          f"the two-edit alternative {target} saves {gain:.9f} nat/row.")


if __name__=="__main__":
    for delay in (1,2):
        replay(delay)
