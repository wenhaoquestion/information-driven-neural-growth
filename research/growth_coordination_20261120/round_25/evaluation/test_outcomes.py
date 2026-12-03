"""Independent synthetic comparisons and replay of an empty/partial Broadway panel."""
import csv
import gzip
import hashlib
import itertools
import math
from pathlib import Path
import tempfile
import unittest

import numpy as np

import outcomes as o


def dump(path,fields,rows):
    with gzip.open(path,"wt",newline="") as f:
        w=csv.writer(f);w.writerow(fields);w.writerows(rows)


def fixture(root):
    d=root/"broadway";d.mkdir();parent=root/"source";parent.mkdir();src=parent/"broadway";src.mkdir()
    (parent/"CENSUS.md").write_text("INVENTED");(parent/"census.json").write_text("{}")
    site=o.SITES["broadway"];stamps=[];data=[];assessment=[];feedback=[]
    for c in o.frozen.CLOCKS:
        for i in range(48):
            mo=f"{site.start-2+i//12}-{i%12+1:02d}";phase="warm" if i<24 else "scored"
            seq=[f"{mo}-{1+j//4:02d}T{j%4:02d}:00:00-08:00" for j in range(12)]
            for j,t in enumerate(seq):
                probs=[];scalar=[]
                for k,a in enumerate(o.ARMS):
                    m=.25 if (phase=="warm" and a in (*o.CORRECTIONS,"bank")) else (1+(2*j+k+i)%13)/16
                    scalar.append(m);probs.extend((.75*(1-m),.5*m,.25*(1-m),.5*m))
                data.append(("permanent",c,phase,i,mo,seq[0],t,j,*probs,*scalar))
                if c==o.frozen.CLOCKS[0] and i>=24:
                    n="" if i<36 or j%5==0 else (i+j)%2;b="" if i<36 or j%4==0 else (i+j//2)%2
                    assessment.append((t,n,b,"missing" if n=="" else "valid","missing" if b=="" else "valid",25*n if n!="" else "",25*b if b!="" else ""))
                    hide=hashlib.sha256(f"R25-A|j4vh-b42a|{t[:10]}".encode()).digest()[0]<64
                    feedback.append((t,"" if hide else n,""))
    dump(d/"panels.csv.gz",(*o.prior.KEYS,*(f"p_{a}_{z}" for a in o.ARMS for z in o.frozen.STATES),*("m_"+a for a in o.ARMS)),data)
    dump(src/"assessment.csv.gz",("timestamp",*site.fields,"A_reason","B_reason","A_count","B_count"),assessment)
    dump(src/"feedback.csv.gz",("timestamp",*site.fields),feedback)
    return d,src


class Cases(unittest.TestCase):
    def test_full_multi_year_price(self):
        with tempfile.TemporaryDirectory() as tmp:
            d,src=fixture(Path(tmp));t=o.frozen.SITE.set(o.SITES["broadway"])
            try:r=o.score(d,src,False)
            finally:o.frozen.SITE.reset(t)
            for c,cl in r["scenarios"]["permanent"]["clocks"].items():
                self.assertEqual(len(cl["months"]),24);self.assertEqual(len(cl["all"]["comparisons"]),153)
                z=cl["years"]["2017"];p=z["comparisons"]["domain_direct_vs_direct"]["a"]["withheld"]
                self.assertEqual(p["valid"],0);self.assertIsNone(p["observed_nats"]);self.assertIsNone(z["arms"]["domain_direct"]["a"]["withheld"]["rank"])
                self.assertLess(p["lower_nats"],0);self.assertGreater(p["upper_nats"],0)
                for v in p["by_class"].values():
                    self.assertIsNone(v["nats"]);self.assertLessEqual(v["class_gain_lower_nats"],0);self.assertGreaterEqual(v["class_gain_upper_nats"],0)
                p=cl["all"]["comparisons"]["domain_direct_vs_direct"]["a"]["withheld"]
                self.assertGreater(p["valid"],0);self.assertGreater(p["missing"],0)

    def test_salts_keys_and_exact_field_identity(self):
        t="2017-03-17T04:00:00-07:00"
        for n,k,resource,fields in (("broadway","R25-A","j4vh-b42a",("nb","sb")),("fremont","R23-A","65db-xm6k",("fremont_bridge_sb","fremont_bridge_nb"))):
            token=o.frozen.SITE.set(o.SITES[n])
            try:
                self.assertEqual(o.audit_day(t),hashlib.sha256(f"{k}|{resource}|2017-03-17".encode()).digest()[0]<64)
                self.assertEqual(o.frozen.hashes((t,))[0],tuple(hashlib.sha256(f"BGT-R15-allocation-v1|{t}|{f}".encode()).digest() for f in fields))
            finally:o.frozen.SITE.reset(token)

    def test_literal_partial_completions(self):
        a=np.array([.24,.51,.73,.4]);b=np.array([.5,.33,.82,.71]);y=np.array([[0,1],[1,1],[-1,1],[-1,-1]])
        q=lambda m:np.column_stack(((1-m)*.75,m*.5,(1-m)*.25,m*.5))
        candidate={"a":np.array([2,0,2,2]),"exclusive":np.array([2,2,0,2])};control={"a":np.array([2,2,0,2]),"exclusive":np.array([2,2,1,2])}
        audit=np.ones(4,bool);tok=o.frozen.SITE.set(o.SITES["broadway"])
        try:
            diff=o.frozen.compare((q(a),a),(q(b),b),y,audit,candidate,control)
            g={"comparisons":{"domain_direct_vs_direct":diff}}
            o.group_class_bounds(g,y,audit,{"domain_direct":a,"direct":b})
            slot={(k,arm):v for arm,s in (("domain_direct",candidate),("direct",control)) for k,v in s.items()}
            w=o.witness("permanent","delayed",tuple(map(str,range(4))),["2017-01"]*4,y,audit,{"domain_direct":q(a),"direct":q(b)},{"domain_direct":a,"direct":b},slot)
        finally:o.frozen.SITE.reset(tok)
        states=[(0,0),(1,0),(0,1),(1,1)]
        legal=[[s for s in states if all(k<0 or k==v for k,v in zip(obs,s))] for obs in y]
        stats={"quiet":[],"busy":[],"a":[],"exclusive":[]}
        for complete in itertools.product(*legal):
            for val,c in enumerate(("quiet","busy")):
                stats[c].append(sum(math.log(x/z) if val else math.log((1-x)/(1-z)) for x,z,ab in zip(a,b,complete) if ab[0]==val))
            for k in ("a","exclusive"):
                def hit(plan):return sum(int(idx<2 and ab[idx] and (k=="a" or sum(ab)==1)) for idx,ab in zip(plan[k],complete))
                stats[k].append(hit(candidate)-hit(control))
        for c in ("quiet","busy"):
            x=diff["a"]["withheld"]["by_class"][c]
            self.assertAlmostEqual(x["class_gain_lower_nats"],min(stats[c]));self.assertAlmostEqual(x["class_gain_upper_nats"],max(stats[c]))
        for k in ("a","exclusive"):
            x=diff["schedules"][k];self.assertEqual((x["lower"],x["upper"]),(min(stats[k]),max(stats[k])))
            ww=[v for v in w if v["quantity"]==k+"_hits"]
            self.assertEqual(x["additive_observed_hit_gain"]+sum(v["max_gain"] for v in ww),x["upper"])
            self.assertEqual(x["additive_observed_hit_gain"]+sum(v["min_gain"] for v in ww),x["lower"])


if __name__=="__main__":unittest.main()
