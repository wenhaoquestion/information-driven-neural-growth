"""Fresh IID 64-row gates on the registered signed cube, without fitted states."""

from collections import Counter
from itertools import product
import math
from pathlib import Path
import sys

import numpy as np


ROWS = 64
BLOCKS = 1_000_000
SEED = 15006423
BATCH = 8192
A, B = math.log(10), math.log(20)
NAMES = ("retire_to_nuisance", "discover_half_CD", "discover_full_CD")


def logits(h, u, v, n):
    """v is the signed true contribution −CD, n is an unrelated pair product."""
    return ((h+u+v, h+v, h+v+.5*n), (h+u, h, h+.5*v), (h+u, h, h+v))


def row_distribution():
    # Complement all predictors and y so the exogenous sign can be fixed +1.
    # U,V,N are disjoint products independent of each other and of the warm sign.
    gains, mass = [], []
    for warm,u,v,n in product((-1,1),repeat=4):
        h=.4+.65*warm
        truth=1/(1+math.exp(-h-v))
        for y in (0,1):
            ze=np.array(logits(h,u,v,n))
            loss=np.logaddexp(0,ze)-y*ze
            gains.append(np.column_stack((loss[:,0]-loss[:,1],loss[:,1]-loss[:,2])))
            mass.append((truth if y else 1-truth)/16)
    gains,mass=np.array(gains),np.array(mass)
    assert abs(mass.sum()-1)<3e-16
    return gains,mass


def verify_cube(gains,mass):
    signs=np.array(list(product((-1,1),repeat=12)))
    u=signs[:,1]*signs[:,2]
    v=-signs[:,3]*signs[:,4]
    n=signs[:,5]*signs[:,6]
    expectations=np.zeros((3,2))
    for base in (-.4,.4):
        h=base+.65*signs[:,0]
        p=1/(1+np.exp(-h-v))
        for j,zz in enumerate(logits(h,u,v,n)):
            loss=np.logaddexp(0,zz)-p*zz
            expectations[j] += np.mean(loss[:-1]-loss[1:],axis=1)/2
    np.testing.assert_allclose(expectations,np.einsum("i,ijk->jk",mass,gains),atol=3e-16,rtol=0.)
    return ROWS*expectations


def marginal_certificate(gains,mass,means):
    """Enclose the fully IID branches without assuming independent tests."""
    from mpmath import iv
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"round_13/theory"))
    from check_gate import growth_power
    iv.dps=50
    def psi(q):
        return iv.ln(1+iv.exp(q))
    scales=(1., A/B, A/B, 1.)
    weights=np.stack((gains.sum(axis=2),gains.sum(axis=2),gains[:,:,0],gains[:,:,1]),axis=2)
    weights=weights*np.array(scales)
    i=0
    for warm,u,v,n in product((-1,1),repeat=4):
        h=iv.mpf(".4")+iv.mpf(".65")*warm
        prob=1/(1+iv.exp(-h-v))
        for y in (0,1):
            assert abs((prob if y else 1-prob)/16-iv.mpf(float(mass[i]))) < 1e-16
            for j,states in enumerate(logits(h,u,v,n)):
                ls=[psi(z)-y*z for z in states]
                st=ls[0]-ls[2];sk=ls[0]-ls[1];kt=ls[1]-ls[2]
                scale=iv.ln(10)/iv.ln(20)
                for t,ideal in enumerate((st,st*scale,sk*scale,kt)):
                    assert abs(ideal-iv.mpf(float(weights[i,j,t]))) < 1e-14
            i+=1
    cache={}
    for i,name in enumerate(NAMES):
        marginals=[]
        for w in weights[:,i].T:
            key=w.tobytes()
            if key not in cache:
                cache[key]=growth_power(list(zip(w,mass)),4096,rows=ROWS)
            marginals.append(cache[key])
        (ol,ou),(zl,zu),(xl,xu),(yl,yu)=marginals
        tlo,thi=max(0.,zl+yl-1),min(zu,yu)
        klo,khi=max(0.,xl-yu),min(xu,1-yl)
        sk,kt=means[i];st=sk+kt
        assert sk>0 and st>0
        hi=min(st*thi+sk*khi,sk+(st-sk)*thi if st>=sk else st+(sk-st)*khi)
        contrast=(st*tlo+sk*klo-st*ou,hi-st*ol)
        print(name,"1D bounds old T, strict T, removal threshold, incremental threshold",
              np.round(marginals,8).tolist())
        print("  deterministic separate T, K, strict removes T, next gain difference",
              np.round([(tlo,thi),(klo,khi),(max(0.,zl-yu),min(zu,1-yl)),contrast],8).tolist())
        assert contrast[0]>0 if i==0 else contrast[1]<0


def witnesses():
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"prototype"))
    from gate_head import gate_branch
    # All 64 feature rows have the same displayed logits. Any ordering of 28
    # ones and 36 zeros has positive probability in both independent experiments.
    examples=(
        ("retire_to_nuisance",logits(1.05,1,-1,-1)[0],.05),
        ("discover_half_CD",logits(.25,1,-1,1)[1],-.75),
        ("discover_full_CD",logits(.25,1,-1,1)[2],-.75),
    )
    for name,states,true_eta in examples:
        loss=np.array([64*math.log1p(math.exp(z))-28*z for z in states])
        x,y=loss[:-1]-loss[1:]
        assert x+y>B and x>B and y<A
        modes=("joint","strict_joint","separate","separate_no_fallback")
        assert [gate_branch(m,"replace",ROWS,x+y,x,y)[0] for m in modes]==["T","T","K","S"]
        p=1/(1+math.exp(-true_eta))
        chance=math.comb(64,28)*p**28*(1-p)**36
        print(name,"witness G_ST, G_SK, G_KT and conditional label probability",
              np.round([x+y,x,y,chance],9))


def monte_carlo(gains,mass,means):
    rng=np.random.default_rng(SEED)
    counts=[Counter() for _ in NAMES]
    zsum=np.zeros(3); zsq=np.zeros(3)
    for start in range(0,BLOCKS,BATCH):
        n=min(BATCH,BLOCKS-start)
        # One draw of all 64 row atoms. Each rule and each branch sees the
        # same inputs and labels. Different review blocks are IID.
        freq=rng.multinomial(ROWS,mass,size=n)
        block=(freq@gains.reshape(len(mass),-1)).reshape(n,3,2)
        for c,(sk,kt) in enumerate(block.transpose(1,2,0)):
            st=sk+kt
            old=st>=A;strict=st>=B
            T=strict & (kt>=A)
            K=~T & (sk>=B)
            S=~(T|K)
            for key,indicator in (("joint_T",old),("strict_T",strict),("sep_T",T),
                                ("sep_K",K),("sep_S",S),("joint_T_sep_K",old&K),
                                ("joint_T_sep_S",old&S),("joint_S_sep_K",~old&K),
                                ("strict_T_increment_fails",strict&~T)):
                counts[c][key]+=np.count_nonzero(indicator)
            gain_sk,gain_kt=means[c]
            # Contrast of population gains on an independent 64-row next issue.
            value=(T.astype(float)-old)*(gain_sk+gain_kt)+K*gain_sk
            zsum[c]+=np.sum(value);zsq[c]+=np.sum(value*value)
    # Hoeffding union bound for every reported branch probability in all cases.
    alpha=.01
    half=math.sqrt(math.log(2*9*len(NAMES)/alpha)/(2*BLOCKS))
    print(f"{BLOCKS:,} IID blocks; seed {SEED}; simultaneous 99% probability radius {half:.8f}")
    for c,name in enumerate(NAMES):
        rates={k:v/BLOCKS for k,v in counts[c].items()}
        sk,kt=means[c];st=sk+kt
        old=st*rates["joint_T"]; strict=st*rates["strict_T"]
        separate=sk*rates["sep_K"]+st*rates["sep_T"]
        assert abs(separate-old-zsum[c]/BLOCKS)<1e-10
        assert abs(sum(rates[k] for k in ("sep_S","sep_K","sep_T"))-1)<1e-12
        variance=(zsq[c]-zsum[c]**2/BLOCKS)/(BLOCKS-1)
        # Distribution-free 99% joint radius on the three paired gain contrasts.
        possibilities=[0., -st, -kt, sk]
        radius=(max(possibilities)-min(possibilities))*math.sqrt(math.log(2*len(NAMES)/alpha)/(2*BLOCKS))
        print(name,"population G_ST, G_SK, G_KT",np.round([st,sk,kt],9))
        print("  rates"," ".join(f"{k}={v:.6f}" for k,v in rates.items()))
        print("  next gains joint, strict, separate, no-fallback, separate minus joint, paired SE, 99% radius",
              np.round([old,strict,separate,st*rates["sep_T"],separate-old,
                        math.sqrt(variance/BLOCKS),radius],8))


if __name__=="__main__":
    gains,mass=row_distribution()
    means=verify_cube(gains,mass)
    witnesses()
    monte_carlo(gains,mass,means)
    marginal_certificate(gains,mass,means)
