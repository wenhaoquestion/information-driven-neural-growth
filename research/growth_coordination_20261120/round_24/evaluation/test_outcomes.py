"""Artificial bank, held-out labels, ties and missing-state examples."""
import csv
import gzip
import hashlib
import importlib.util
import itertools
import math
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
import outcomes as o


def source_row(month,i):
    return f"{month}-{1+i//6:02d}T{i%6:02d}:00:00-08:00"


def panel_file(path, arms, profile, new, changed=None):
    columns=[*o.KEYS,*(f"p_{a}_{s}" for a in arms for s in o.frozen.STATES),*("m_"+a for a in arms)]
    with gzip.open(path,"wt",newline="") as f:
        w=csv.DictWriter(f,columns);w.writeheader()
        for clock in o.frozen.CLOCKS:
            for i in range(48):
                month=f"{profile.start-2+i//12}-{i%12+1:02d}"
                for h in range(12):
                    phase="warm" if i<24 else "scored"
                    row=dict(scenario="permanent",clock=clock,block=i,phase=phase,month=month,issue_time=source_row(month,0),timestamp=source_row(month,h),cell=h)
                    for a in arms:
                        k=3 if a=="bank" or (new and i<24) else (o.ARMS.index(a)+1)%5
                        m=(2+(i+2*h+k)%13)/16
                        if changed==(a,i,h):m=m/2
                        row["m_"+a]=m
                        row.update(dict(zip((f"p_{a}_{s}" for s in o.frozen.STATES),((1-m)*.75,m*.25,(1-m)*.25,m*.75))))
                    w.writerow(row)


def source_files(root,site):
    profile=o.frozen.SITES[site]
    root.mkdir();(root/"CENSUS.md").write_text("Invented calendar");(root/"census.json").write_text("{}")
    d=root/site;d.mkdir()
    with gzip.open(d/"assessment.csv.gz","wt",newline="") as ass,gzip.open(d/"feedback.csv.gz","wt",newline="") as feed:
        a=csv.writer(ass);b=csv.writer(feed)
        a.writerow(("timestamp",*profile.fields,"A_reason","B_reason","A_count","B_count"));b.writerow(("timestamp",*profile.fields))
        for j,month in enumerate(profile.months):
            for h in range(12):
                t=source_row(month,h);y="" if h%5==0 else (h+j)%2;z="" if h%3==0 else (h+j//2)%2
                a.writerow((t,y,z,"missing" if y=="" else "valid","missing" if z=="" else "valid","" if y=="" else 25*y,"" if z=="" else 25*z))
                b.writerow((t,"" if o.frozen.audit_day(t) else y,""))
    return d


def artificial_history(path):
    spec=importlib.util.spec_from_file_location("r24_unmodified_fixture",path)
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
    return mod


class ScoringTest(unittest.TestCase):
    def setUp(self):
        t=o.frozen.SITE.set(o.frozen.SITES["fremont"]);self.addCleanup(o.frozen.SITE.reset,t)

    def test_independent_shared_assignments_and_class_extrema(self):
        y=np.array([[0,0],[1,1],[-1,1],[1,-1],[-1,-1]])
        bits=[(0,0),(1,0),(0,1),(1,1)];mask=np.ones(5,bool)
        opts=[[z for z in bits if all(k==-1 or k==v for k,v in zip(obs,z))] for obs in y]
        g=np.array([.3,.8,.4,.6,.9]);r=np.array([.25,.7,.35,.55,.5])
        Q=lambda m:np.column_stack([.6*(1-m),.8*m,.4*(1-m),.2*m])
        ds={"a":np.array([2,0,2,0,2]),"exclusive":np.array([2,1,0,2,2])}
        bs={"a":np.array([2,0,0,2,2]),"exclusive":np.array([2,0,1,2,2])}
        z=o.frozen.compare((Q(g),g),(Q(r),r),y,mask,ds,bs)
        xx=o.witness("permanent","delayed",range(5),["2015-01"]*5,y,mask,{"direct":Q(g),"global":Q(r)},{"direct":g,"global":r},
                     {(name,a):p for a,s in (("direct",ds),("global",bs)) for name,p in s.items()})
        gain=lambda m,n,bit: math.log(m/n) if bit else math.log((1-m)/(1-n))
        self.assertAlmostEqual(z["a"]["withheld"]["by_class"]["busy"]["nats"],gain(g[1],r[1],1)+gain(g[3],r[3],1))
        self.assertAlmostEqual(z["a"]["withheld"]["by_class"]["quiet"]["nats"],gain(g[0],r[0],0))
        totals=[];hits={s:[] for s in ds}
        for completed in itertools.product(*opts):
            totals.append(sum(gain(m,n,ab[0]) for m,n,ab in zip(g,r,completed)))
            for kind in hits:
                def score(plan):
                    return sum(int(k<2 and ab[k]==1 and (kind=="a" or sum(ab)==1)) for k,ab in zip(plan,completed))
                hits[kind].append(score(ds[kind])-score(bs[kind]))
        result=z["a"]["withheld"]
        self.assertAlmostEqual(result["lower_nats"],min(totals));self.assertAlmostEqual(result["upper_nats"],max(totals))
        for kind,values in hits.items():
            v=z["schedules"][kind];self.assertEqual((v["lower"],v["upper"]),(min(values),max(values)))
            w=[x for x in xx if x["quantity"]==kind+"_hits"]
            for side,key in (("min","lower"),("max","upper")):
                self.assertEqual(sum(x[side+"_gain"] for x in w)+v["additive_observed_hit_gain"],v[key])

    def test_keyed_cell_tie_and_empty_rank(self):
        for p in o.frozen.SITES.values():
            token=o.frozen.SITE.set(p)
            try:
                stamps=tuple(source_row(p.months[0],i) for i in range(12));m=np.full(12,.5)
                q=np.full((12,4),.25);keys=o.frozen.hashes(stamps)
                candidate=min((hashlib.sha256(f"BGT-R15-allocation-v1|{t}|{k}".encode()).digest(),t,k,i,d) for i,t in enumerate(stamps) for d,k in enumerate(p.fields))
                self.assertEqual(o.frozen.rank(q,m,stamps,keys,"exclusive")[0][0][:2],candidate[-2:])
                self.assertIsNone(o.frozen.a_score(o.frozen.a_loss(m),np.full(12,-1),np.ones(12,bool))["observed_nats"])
            finally:o.frozen.SITE.reset(token)

    def test_corrupt_bank_and_warm_residual(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);old=d/"old.gz";new=d/"new.gz";site=o.frozen.SITE.get()
            panel_file(old,o.HISTORICAL,site,False)
            for change in (("direct",0,1),("bank",25,2)):
                panel_file(new,o.NEW,site,True,change)
                with self.assertRaisesRegex(ValueError,"warm residual|Scored common bank"):
                    o.panels(new,old)

    def test_end_to_end_invented_site(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.full_fixture(Path(tmp))

    @staticmethod
    def full_fixture(root):
        site="fremont";profile=o.frozen.SITE.get();old=root/"previous";new=root/"current";old.mkdir();new.mkdir()
        src=source_files(root/"source",site);panel_file(old/"panels.csv.gz",o.HISTORICAL,profile,False)
        panel_file(new/"panels.csv.gz",o.NEW,profile,True);(old/"execution_receipt.json").write_text("{}")
        historical=artificial_history(o.R23/"outcomes.py");historical.run(old,src,site)
        r=o.score(new,old,src,o.core.sha(old/"results.json"))
        self=unittest.TestCase()
        for clock in r["scenarios"]["permanent"]["clocks"].values():
            self.assertEqual(len(clock["all"]["comparisons"]),91);self.assertEqual(len(clock["months"]),24)
            self.assertEqual(len(clock["all"]["arms"]),14)
            w=clock["all"]["comparisons"]["direct_vs_global"]["a"]["withheld"]
            self.assertAlmostEqual(w["by_class"]["quiet"]["additive_nats"]+w["by_class"]["busy"]["additive_nats"],w["additive_nats"])
        self.assertEqual(r["verified_historical_assignments"],2*24*2*9)
        return root


if __name__=="__main__":
    unittest.main()
