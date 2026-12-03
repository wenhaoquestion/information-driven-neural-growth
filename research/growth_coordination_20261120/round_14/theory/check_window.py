"""Full-neighborhood population rankings and prescribed fresh edits in the staged laws."""

from functools import lru_cache
import argparse
from itertools import product
import math
from pathlib import Path
import sys

import numpy as np


ROUND = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROUND.parent/"round_13/theory"))
import check_capacity as cap
import check_gate as gate

U = cap.ENTRIES.index((cap.U,1.))
V = cap.ENTRIES.index((cap.V,-1.))
u = cap.ENTRIES.index((cap.U,.5))
v = cap.ENTRIES.index((cap.V,-.5))
names = {U:"U",V:"V",u:"u",v:"v"}


def label(state):
    return "".join(names.get(i,str(i)) for i in state) or "0"


@lru_cache(None)
def neighbors(s,mode):
    max_size = 1 if mode=="one" else 2
    result={s}
    for removed in (None,*s):
        if mode=="protected" and removed==U:
            continue
        kept=tuple(v for v in s if v!=removed)
        result.add(kept)
        if len(kept)<max_size:
            for j in range(1,len(cap.ENTRIES)):
                if not any(cap.EDGE[i]==cap.EDGE[j] for i in kept):
                    result.add(tuple(sorted((*kept,j))))
    return sorted(result,key=lambda state:(len(state),state))


def cost(grids,regime,s):
    i,j=(*s,0,0)[:2]
    return grids[regime][i,j]


def winners(grids,mode,state,old,new):
    hood=neighbors(state,mode)
    winners=[]
    for b in range(5):
        scores={s:round(64*((4-b)*cost(grids,old,s)+b*cost(grids,new,s)),10) for s in hood}
        best=min(hood,key=scores.get)
        winners.append(best if scores[best]<scores[state] else state)
    return winners


def coeffs(state):
    return (float(sum(cap.COEF[i] for i in state if cap.ENTRIES[i][0]==cap.U)),
            float(-sum(cap.COEF[i] for i in state if cap.ENTRIES[i][0]==cap.V)))


def edit_atoms(state,candidate,regime):
    q0,q1=coeffs(state),coeffs(candidate)
    assert tuple(s for s in (*state,*candidate) if s not in names)==()
    truth=coeffs({"keep":(U,),"replace":(V,),"add":(U,V)}[regime])
    atoms=[]
    for b,a,x,y in product((-1,1),repeat=4):
        h=.4*b+.65*a
        p=gate.previous.sigmoid(h+truth[0]*x+truth[1]*y)
        old,new=h+q0[0]*x+q0[1]*y,h+q1[0]*x+q1[1]*y
        for target,mass in ((0,(1-p)/16),(1,p/16)):
            atoms.append((target*(new-old)-gate.B(new)+gate.B(old),mass))
    return atoms


@lru_cache(None)
def power(state,challenger,regime):
    if state==(U,) and challenger==(V,):
        p=gate.swap_power("replace" if regime=="replace" else "add" if regime=="add" else "stay")
        return p-1e-11,p+1e-11
    atoms=edit_atoms(state,challenger,regime)
    # Bound errors in the ideal-law atom evaluation before the grid convolution.
    from mpmath import iv
    iv.dps=40
    aa,bb=coeffs(state),coeffs(challenger)
    truth=coeffs({"keep":(U,),"replace":(V,),"add":(U,V)}[regime])
    it=iter(atoms)
    for baseline,anchor,x,y in product((-1,1),repeat=4):
        h=iv.mpf(".4")*baseline+iv.mpf(".65")*anchor
        eta=h+truth[0]*x+truth[1]*y
        p=1/(1+iv.exp(-eta))
        old=h+aa[0]*x+aa[1]*y
        new=h+bb[0]*x+bb[1]*y
        for outcome,mass in ((0,(1-p)/16),(1,p/16)):
            actual,m=next(it)
            gain=outcome*(new-old)-iv.ln(1+iv.exp(new))+iv.ln(1+iv.exp(old))
            assert abs(gain-actual)<1e-14 and abs(mass-m)<1e-16
    return gate.growth_power(atoms,16384)


def population_calendar(grids,entropy,mode,start,prior,sequence,lag):
    """Use expected four-receipt ranks, stochastic fresh reviews and actual FIFO timing."""
    @lru_cache(None)
    def choose(s,counts):
        hood = neighbors(s,mode)
        scores = {q:round(64*sum(n*cost(grids,r,q) for r,n in counts),10) for q in hood}
        winner = min(hood,key=scores.get)
        return winner if scores[winner]<scores[s] else s

    @lru_cache(None)
    def visit(t,s):
        if t>=len(sequence):
            return 0.,0.
        r=sequence[t]
        history=[sequence[j] if j>=0 else prior for j in range(t-lag-3,t-lag+1)]
        winner=choose(s,tuple((k,history.count(k)) for k in sorted(set(history))))
        stop=min(t+(1 if s==winner else lag),len(sequence))
        served = sum(64*(cost(grids,sequence[j],s)-entropy[sequence[j]]) for j in range(t,stop))
        if winner==s or stop==len(sequence):
            l,h=visit(stop,s)
            return served+l,served+h
        old,next_ = visit(stop,s),visit(stop,winner)
        pis=power(s,winner,r)  # review law at original issue, even across a regime change
        low=min((1-p)*old[0]+p*next_[0] for p in pis)
        high=max((1-p)*old[1]+p*next_[1] for p in pis)
        return served+low,served+high
    return visit(0,start)


def empty_window():
    # All rows have base .5 and pair product +1. A missing receipt replaces the
    # oldest block. It changes the winner even though it contributes no labels.
    def winner(blocks):
        rates=(0,-1,-.5,.5,1)
        def loss(d):
            return sum(n0*gate.B(d)+n1*gate.B(-d) for n0,n1 in blocks)
        return min(rates,key=lambda d:round(loss(d),10))
    assert winner([(0,64)]+[(1,0)]*3)==1
    assert winner([(1,0)]*3+[(0,0)])==-1


def native_expiry():
    sys.path.insert(0,str(ROUND/"prototype"))
    from edit_head import EditHead
    q=np.full(64,.5); z=np.ones((64,2),dtype=np.int8)
    labels=[np.ones(64) for _ in range(5)]
    for _ in range(3):
        y=np.full(64,np.nan); y[0]=0; labels.append(y)
    labels.extend([np.full(64,np.nan), *[np.zeros(64) for _ in range(5)]])
    for L in (1,2):
        for allow_effect in (False,True):
            head=EditHead(2,"mutable_two",L,8,allowed_pairs=[(0,1)])
            first=8+L
            end=first+L+int(allow_effect)
            for t in range(end+L):
                if t>=L:
                    receipt=head.release(t-L,labels[t-L],terminal=t>=end)
                    if t-L==first:
                        trial=receipt["review"]
                        assert trial["qualified"] and trial["installed"]==allow_effect
                if t<end:
                    panel=head.issue(t,q,z)
                    if t>=8:
                        want=1 if t<first+L else -1
                        np.testing.assert_allclose(panel.probabilities,gate.previous.sigmoid(want),atol=2e-15,rtol=0.)
                        assert (panel.shadow_probabilities is not None)==(t==first)
                        if t==first:
                            assert tuple(panel.ranking["history_block_ids"])==(5,6,7,8)
                            assert panel.ranking["history_valid_rows"]==3 and tuple(panel.challenger_state)==(1,)
                            np.testing.assert_allclose(panel.shadow_probabilities,gate.previous.sigmoid(-1),atol=2e-15,rtol=0.)
        print("native expiry L",L,"first query/first service",8+L,8+2*L)


def main():
    grids,entropy=cap.reduced_risks()
    empty_window()
    assert [label(s) for s in winners(grids,"two",(U,),"keep","add")]==["U","U","Uv","Uv","UV"]
    assert [label(s) for s in winners(grids,"two",(U,V),"add","replace")]==["UV","uV","uV","V","V"]
    assert [len(neighbors(s,mode)) for s,mode in (((U,),"two"),((U,V),"two"),((U,),"one"),((U,V),"protected"))]==[525,521,265,261]
    pairs=(("two",(U,),"keep","add"),("protected",(U,),"keep","add"),("one",(U,),"keep","add"),
           ("two",(U,V),"add","replace"),("protected",(U,V),"add","replace"),
           ("two",(U,V),"add","keep"),("protected",(U,V),"add","keep"),
           ("two",(U,),"keep","replace"),("protected",(U,),"keep","replace"),("one",(U,),"keep","replace"),
           ("two",(U,v),"keep","add"),("two",(u,V),"add","replace"),("two",(U,v),"add","keep"))
    for mode,s,old,new in pairs:
        answer=winners(grids,mode,s,old,new)
        print(mode,label(s),old,new,len(neighbors(s,mode)),*[label(a) for a in answer])
    for a,b,regime,horizon in (((U,),(U,V),"add",64),((U,V),(V,),"replace",96),
                           ((U,V),(U,),"keep",96),((U,),(V,),"replace",160),
                           ((U,),(U,v),"add",64),((U,v),(U,V),"add",64),
                           ((U,V),(u,V),"replace",96),((u,V),(V,),"replace",96)):
        atoms=edit_atoms(a,b,regime)
        old,new=(64*(cost(grids,regime,s)-entropy[regime]) for s in (a,b))
        assert abs(64*math.fsum(x*p for x,p in atoms)-(old-new))<1e-12
        lo,hi=power(a,b,regime)
        print("test",label(a),label(b),regime, f"power {lo:.8f} {hi:.8f} K {old:.8f} {new:.8f}")
        for lag in (1,2):
            Vals=[horizon*new+(old-new)*gate.previous.stale(pi,lag,horizon) for pi in (lo,hi)]
            print(" ",lag,*[round(v,5) for v in sorted(Vals)])
    for mode,start,prior,spans in (("two",(U,),"keep",(("add",64),)),
                                 ("two",(U,V),"add",(("replace",96),)),
                                 ("two",(U,V),"add",(("keep",96),)),
                                 ("two",(U,),"keep",(("add",64),("replace",96))),
                                 ("protected",(U,),"keep",(("add",64),("replace",96))),
                                 ("one",(U,),"keep",(("add",64),("replace",96)))):
        seq=tuple(k for k,n in spans for _ in range(n))
        for lag in (1,2):
            l,h=population_calendar(grids,entropy,mode,start,prior,seq,lag)
            print("population ranks",mode,label(start),spans,lag,round(l,5),round(h,5))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native",action="store_true")
    args=parser.parse_args()
    main()
    if args.native:
        native_expiry()
