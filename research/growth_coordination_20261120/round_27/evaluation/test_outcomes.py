"""No observed field values. Enumerations and a two-clock, 48-issue invented archive."""
import csv
import gzip
import itertools
import json
import math
from pathlib import Path
import tempfile
import unittest

import numpy as np

import envelopes as env
import outcomes as o


def joint(p):return np.column_stack(((1-p)*.75,p*.5,(1-p)*.25,p*.5))


def write(path,fields,data):
    with gzip.open(path,"wt",newline="") as f:
        w=csv.writer(f);w.writerow(fields);w.writerows(data)


def fixture(d):
    src=d/"source";old=d/"prior";native=d/"native"
    for directory in (src,old,native):directory.mkdir()
    cfg=dict(source=src,prior=old,native=native)
    data=[[],[],[]];labels=[];feedback=[];cert={}
    for c in o.frozen.CLOCKS:
        for i in range(48):
            mo=f"{2017+i//12}-{i%12+1:02d}";phase="warm" if i<24 else "scored";n=9 if i==24 else 14
            stamps=[f"{mo}-{1+j//3:02d}T{j%3:02d}:00:00-08:00" for j in range(n)]
            base=np.full(n,.375);g=base.copy()
            if i%3:g[::4]+=.01;g[1::3]-=.012
            m={a:.21+((np.arange(n)+j)%7)/16 for j,a in enumerate(o.BASELINES)};m["domain_direct"]=g;m["bank"]=base
            for a in o.PROTECTED:m[a]=g.copy() if a!="uniform" else base+(g-base)/21
            for a in o.NEW:m[a]=g.copy()
            for armset,rows in zip((o.BASELINES,o.PROTECTED,o.NEW),data):
                for k,t in enumerate(stamps):
                    add=tuple(1. if a!="uniform" else 1/21 for a in armset) if armset==o.PROTECTED else ()
                    cost=tuple(env.prices(base,m[a])[1][k] for a in armset) if armset!=o.BASELINES else ()
                    rows.append(("permanent",c,phase,i,mo,stamps[0],t,k,*(v for a in armset for v in joint(m[a])[k]),*(m[a][k] for a in armset),*add,*cost))
            for a in o.NEW:
                obj=float(np.sum(-(1-g)*np.log1p(-m[a])-g*np.log(m[a])));k=max(1,n//10)
                cert[c,i,a]=dict(N=n,K=k,sha256=o.sig(joint(m[a]),m[a]),phase=phase,month=mo,menu_choice="casewise",path="unconstrained" if a=="allocator" else "menu",
                    objective=obj,certificate={},work={},gap_bound=0.,top_k_sum_c=math.fsum(np.sort(env.prices(base,m[a])[1])[-k:]))
            if c=="delayed" and i>=24:
                for j,t in enumerate(stamps):
                    z=("" if i<36 or j%5==0 else (i+j)%2,"" if i<36 or j%4==1 else (i+j//2)%2)
                    labels.append((t,*z,*("valid" if v!="" else "missing" for v in z),*(25*v if v!="" else "" for v in z)))
                    feedback.append((t,"" if o.frozen.audit_day(t) else z[0],""))
    for armset,rr,file in zip((o.BASELINES,o.PROTECTED,o.NEW),data,(native/"panels.csv.gz",old/"transformed.csv.gz",d/"allocated.csv.gz")):
        head=(*o.KEYS,*(f"p_{a}_{s}" for a in armset for s in o.STATES),*("m_"+a for a in armset))
        if armset==o.PROTECTED:head+=tuple("u_"+a for a in armset)
        if armset!=o.BASELINES:head+=tuple("c_"+a for a in armset)
        write(file,head,rr)
    write(src/"assessment.csv.gz",("timestamp","nb","sb","A_reason","B_reason","A_count","B_count"),labels)
    write(src/"feedback.csv.gz",("timestamp","nb","sb"),feedback)
    return cfg,cert


class Tests(unittest.TestCase):
    def test_cardinality_completions_with_known_and_exposed(self):
        y=np.array([0,1,-1,-1,-1,-1]);values=np.array([.3,.65,.4,.21,.94,.08]);other=np.array([.25,.67,.43,.29,.90,.08]);audit=np.ones(6,bool)
        q=np.full(6,.3);g=np.array([.2,.41,.35,.4,.7,.3])
        rows=env.cardinality_rows("delayed","broadway_2019",y,audit,q,g,values,other);delta=env.excess(values,other)
        for r in rows:
            ids=[i for i in range(2,6) if r["subset"]=="all_missing_audit" or q[i]!=g[i]]
            costs=[]
            for busy in itertools.combinations(ids,r["exactly_busy"]):
                z=[0,1,*(int(i in busy) for i in range(2,6))]
                costs.append(sum(delta[i,v] for i,v in enumerate(z)))
            self.assertAlmostEqual(r["full_audit_gain_lower_nats"],min(costs));self.assertAlmostEqual(r["full_audit_gain_upper_nats"],max(costs))

    def test_size_and_valued_gain(self):
        q=np.array([.2,.4,.5,.6,.9]);g=np.array([.3,.5,.3,.3,.9]);d=env.excess(q,g);c=d.max(1)
        maximum=env.prefix(sorted(c,reverse=True));minimum=env.prefix(sorted(c));keys=range(len(q))
        for m in range(len(q)+1):
            choices=[sum(c[j] for j in take) for take in itertools.combinations(keys,m)]
            self.assertAlmostEqual(max(choices),maximum[m]);self.assertAlmostEqual(min(choices),minimum[m])
        self.assertAlmostEqual(float(env.precise_gain(g,q,g)),env.expected(d,g));self.assertEqual(env.precise_gain(g,q,q),0)
        p=np.full(400,.6);w=np.nextafter(p,.9)
        self.assertGreater(env.precise_gain(w,w,p),0)

    def test_artificial_deployment(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);token=o.frozen.SITE.set(o.r26.context("broadway_2019"))
            try:
                cfg,cert=fixture(d);meta=o.score("broadway_2019",d,cfg,cert,None)
            finally:o.frozen.SITE.reset(token)
            for c in o.frozen.CLOCKS:
                x=meta["clocks"][c];s=x["primary"]["a"]["withheld"]
                self.assertGreater(s["valid"],0);self.assertGreater(s["missing"],0)
                self.assertEqual((s["lower_nats"],s["upper_nats"]),(0,0));self.assertEqual(x["exact_forecast_ties_total"],x["intended"])
            with gzip.open(d/"score_groups.json.gz","rt") as f:all_=json.load(f)["scenarios"]["permanent"]["clocks"]
            for cl in all_.values():
                self.assertEqual(len(cl["all"]["comparisons"]),276);self.assertEqual(cl["months"]["2019-01"]["budget"],0)
                z=cl["years"]["2019"]["comparisons"]["allocator_vs_menu"]["a"]["withheld"]
                self.assertIsNone(z["observed_nats"]);self.assertEqual(z["additive_nats"],0)
            self.assertEqual(meta["artifacts"]["valuation.csv.gz"]["rows"],48*2*24)
            with gzip.open(d/"size_envelopes.csv.gz","rt") as f:entries=list(csv.DictReader(f))
            self.assertTrue(any(int(v["m"])==0 and v["worst_mean"]=="" for v in entries))


if __name__=="__main__":unittest.main()
