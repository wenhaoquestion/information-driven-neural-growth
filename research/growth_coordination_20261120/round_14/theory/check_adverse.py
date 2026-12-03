"""Replay a gated, full-dictionary downshift that the fresh test cannot undo."""
import argparse
from functools import lru_cache
from itertools import combinations, product
import math
from pathlib import Path
import sys

import numpy as np


OFFSETS=(-1.,-.5,.5,1.)
WARM=24


def sigmoid(eta):
    return 1/(1+np.exp(-eta))


def stationary_fixture():
    masks=(0,32,48,1,2,3,4,5,6,7,8,9)
    x=np.array([[(-1)**((row&mask).bit_count()) for mask in masks] for row in range(64)])
    u=x[:,1]*x[:,2]
    blocks={}
    for matches in (36,44):
        flip=np.where((np.arange(64)%16)<matches//4,1,-1)
        y=(1+u*flip)//2
        assert np.sum((2*y-1)==u)==matches
        for i,j in combinations(range(12),2):
            if (i,j)!=(1,2):
                other=x[:,i]*x[:,j]
                assert other.sum()==other@u==other@(2*y-1)==0
        blocks[matches]=(np.full(64,sigmoid(1.05)),x,y,sigmoid(1.05+u))
    return blocks,[44]*(WARM+32)+[36]*5+[44]*155


def empty_fixture():
    # Balanced four-feature cube, four copies of every row. U and V are disjoint.
    x=np.array(list(product((-1,1),repeat=4))*4)
    u=x[:,0]*x[:,1]
    v=-x[:,2]*x[:,3]
    coin=(np.arange(64)//16)%2
    q=np.full(64,.5)
    blocks={0:(q,x,coin,q),1:(q,x,(1+u)//2,sigmoid(u)),
            2:(q,x,np.where(u+v==0,coin,(u+v>0).astype(int)),sigmoid(u+v))}
    return blocks,[0]*WARM+[1]*12+[2]*12


class Reference:
    def __init__(self,blocks):
        self.blocks=blocks
        q,x,_,_=next(iter(blocks.values()))
        self.width=x.shape[1]
        pairs=list(combinations(range(self.width),2))
        self.n=1+4*len(pairs)
        self.inc=np.zeros((self.n,len(q)))
        for idx,(i,j) in enumerate(pairs):
            for k,d in enumerate(OFFSETS):
                self.inc[1+4*idx+k]=d*x[:,i]*x[:,j]
        for qb,xb,_,_ in blocks.values():
            assert np.array_equal(qb,q) and np.array_equal(xb,x)
        self.base=np.log(q)-np.log1p(-q)

    @lru_cache(None)
    def eta(self,state):
        result=self.base.copy()
        for entry in state:
            result+=self.inc[entry]
        return result

    @lru_cache(None)
    def loss(self,kind,state):
        y=self.blocks[kind][2]
        return float(np.logaddexp(0.,(1-2*y)*self.eta(state)).sum())

    def expected(self,kind,state):
        p=self.blocks[kind][3]
        eta=self.eta(state)
        return float((np.logaddexp(0.,eta)-p*eta).sum())

    def cut(self,seen):
        scores=np.zeros(self.n)
        for kind in seen:
            scores*=2**(-.25)
            scores[1:]+=[self.loss(kind,())-self.loss(kind,(e,)) for e in range(1,self.n)]
        return int(np.argmax(np.round(scores,12)))

    @lru_cache(None)
    def neighbors(self,state,anchor,mode):
        bound=1 if mode=="protected_two" and anchor==0 else 2
        candidates={state}
        for removed in (None,*state):
            kept=tuple(e for e in state if e!=removed)
            candidates.add(kept)
            if len(kept)<bound:
                occupied={(e-1)//4 for e in kept}
                for e in range(1,self.n):
                    if (e-1)//4 not in occupied:
                        candidates.add(tuple(sorted((*kept,e))))
        if mode=="protected_two" and anchor:
            candidates={s for s in candidates if anchor in s}
        return tuple(sorted(candidates,key=lambda s:(len(s),s)))

    @lru_cache(None)
    def rank(self,state,anchor,mode,window):
        pool=self.neighbors(state,anchor,mode)
        losses=[round(sum(self.loss(kind,s) for kind in window),10) for s in pool]
        index=int(np.argmin(losses))
        return pool[index],losses[index],losses[pool.index(state)]

    def replay(self,timeline,mode,delay,native):
        head=None
        if native:
            from edit_head import EditHead
            head=EditHead(self.width,mode,delay,WARM)
        anchor=None
        state=()
        pending=None
        reviews=[]
        served=[]
        loss=expected=0.
        def release(origin,terminal):
            nonlocal pending,state
            event=None
            if pending and origin==pending[0]:
                _,old,new=pending
                gain=self.loss(timeline[origin],old)-self.loss(timeline[origin],new)
                installed=not terminal and gain>=math.log(10)
                event=(origin-WARM+1,old,new,gain,installed,terminal)
                reviews.append(event)
                if installed:
                    state=new
                pending=None
            if head is not None:
                receipt=head.release(origin,self.blocks[timeline[origin]][2],terminal=terminal)
                record=receipt["review"]
                assert (record is None)==(event is None)
                if record is not None:
                    assert bool(record["installed"])==event[4] and abs(record["gain"]-event[3])<1e-9
                    assert tuple(record["incumbent_state"])==event[1] and tuple(record["challenger_state"])==event[2]
                    assert record["effective_issue_id"]==(origin+delay if event[4] else None)

        for t,kind in enumerate(timeline):
            if t>=delay:
                release(t-delay,False)
            if t==WARM:
                anchor=self.cut(timeline[:t-delay+1])
                state=(anchor,) if anchor else ()
            nominee=None
            ranking=None
            if t>=WARM:
                if pending is None:
                    indices=tuple(range(max(0,t-delay-3),t-delay+1))
                    window=tuple(timeline[i] for i in indices)
                    ranking=self.rank(state,anchor,mode,window)
                    winner,best,current=ranking
                    nominee=winner if best<current else None
                    if nominee is not None:
                        pending=t,state,nominee
                served.append(state)
                loss+=self.loss(kind,state)
                expected+=self.expected(kind,state)
            if head is not None:
                q,z,_,_=self.blocks[kind]
                panel=head.issue(t,q,z)
                assert panel.anchor_id==anchor and tuple(panel.served_state)==state
                assert panel.challenger_state==nominee and panel.pending_review_block==(pending[0] if pending else None)
                assert (panel.ranking is None)==(ranking is None)
                if ranking:
                    record=panel.ranking
                    assert tuple(record["history_block_ids"])==indices and tuple(record["winner_state"])==winner
                    assert record["neighborhood_size"]==len(self.neighbors(state,anchor,mode))
                    assert abs(record["winner_loss"]-best)<1e-8 and abs(record["incumbent_loss"]-current)<1e-8
                np.testing.assert_allclose(panel.probabilities,sigmoid(self.eta(state)),atol=2e-15,rtol=0.)
                assert (panel.shadow_probabilities is None)==(nominee is None)
                if nominee is not None:
                    np.testing.assert_allclose(panel.shadow_probabilities,sigmoid(self.eta(nominee)),atol=2e-15,rtol=0.)
        for t in range(len(timeline)-delay,len(timeline)):
            release(t,True)
        return anchor,served,reviews,loss,expected


def check(native):
    # Before the next fresh independent registered stationary block, condition
    # only on the history giving mutable=.5U and protected=U.
    h,u=np.array(list(product((-1.05,-.25,.25,1.05),(-1,1)))).T
    truth=sigmoid(h+u)
    delta=np.logaddexp(0.,h+.5*u)-np.logaddexp(0.,h+u)+.5*u*truth
    assert abs(64*delta.mean()-1.5581852424813)<1e-12
    print("Next independent stationary block's conditional excess:",64*delta.mean())
    for fixture in (stationary_fixture,empty_fixture):
        blocks,timeline=fixture()
        reference=Reference(blocks)
        for delay in (2,1):
            vals=[reference.replay(timeline,mode,delay,native)
                  for mode in ("mutable_two","protected_two")]
            mutable,protected=vals
            installs=[(i+delay,new) for i,_,new,_,opened,_ in mutable[2] if opened]
            delta=mutable[3]-protected[3]
            e_delta=mutable[4]-protected[4]
            print(f"{fixture.__name__} delay={delay} cut={mutable[0]} "
                  f"mutable installation issues={installs} final={mutable[1][-1]}/{protected[1][-1]} "
                  f"realized difference={delta:.9f} generating-risk difference on path={e_delta:.9f}")
            if fixture==stationary_fixture:
                assert mutable[0]==protected[0]==48 and installs==[(38 if delay==2 else 36,(47,))]
                assert all(s==(48,) for s in protected[1]) and not protected[2]
                assert len(reference.neighbors((48,),48,"mutable_two"))==525
                assert len(reference.neighbors((48,),48,"protected_two"))==261
                restores=[e for e in mutable[2] if e[2]==(48,)]
                assert all(not e[4] and abs(e[3]-1.469179130514)<1e-10 for e in restores)
                assert abs(mutable[2][0][3]-2.530820869486)<1e-10
                assert abs(delta-(227.7227652297 if delay==2 else 222.6611234907))<1e-8
                print(f"  first restoration probe {restores[0][0]}, total {len(restores)}, "
                      f"terminal {sum(e[5] for e in restores)}")
            else:
                assert mutable[0]==protected[0]==0
                assert mutable[1][-1]==(4,21) and protected[1][-1]==(4,)
                assert delta<0


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prototype",action="store_true", help="verify against native EditHead")
    args=parser.parse_args()
    if args.prototype:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"prototype"))
    check(args.prototype)
