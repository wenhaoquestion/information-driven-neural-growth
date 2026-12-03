"""Artificial committed panels and exhaustive finite-completion tests. No field targets."""
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import tempfile
import unittest

import numpy as np

import outcomes as o
import risk
from field_transform import certificate, issue_arm, MODES, OUTPUT


def joint(p):
    return np.column_stack(((1-p)*.75,p*.5,(1-p)*.25,p*.5))


def write(path,header,rows):
    with gzip.open(path,"wt",newline="") as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)


def invented(directory):
    source=directory/"source"/"broadway";source.mkdir(parents=True)
    (source.parent/"census.json").write_text("{}")
    original=[];wrapped=[];labels=[];feedback=[];certs={}
    for clock in o.frozen.CLOCKS:
        for i in range(48):
            mo=f"{2017+i//12}-{1+i%12:02d}";phase="warm" if i<24 else "scored"
            n=9 if i==24 else 20
            stamps=[f"{mo}-{1+j//4:02d}T{j%4:02d}:00:00-08:00" for j in range(n)]
            keys=[("permanent",clock,phase,i,mo,stamps[0],t,j) for j,t in enumerate(stamps)]
            m={a:(1+(np.arange(n)*2+k+i)%13)/16 for k,a in enumerate(o.BASELINES)}
            m["domain_direct"]=m["bank"].copy() if i<24 or i==30 else m["domain_direct"]
            q={a:joint(v) for a,v in m.items()};bank=m["bank"];growth=m["domain_direct"]
            results={a:issue_arm(MODES[a],bank,growth,joint=q["bank"]) for a in o.WRAPPERS}
            for a,r in results.items():certs[clock,i,a]=certificate(a,r,clock,i,keys,bank,growth)
            for j,k in enumerate(keys):
                original.append((*k,*(v for a in o.BASELINES for v in q[a][j]),*(m[a][j] for a in o.BASELINES)))
                wrapped.append((*k,*(v for r in results.values() for v in r.probabilities[j]),
                    *(r.a_probabilities[j] for r in results.values()),*(r.weights[j] for r in results.values()),*(r.worst_cost[j] for r in results.values())))
                if clock=="delayed" and i>=24:
                    bits=tuple("" if i<36 or j%(5-d)==0 else (i+j//(1+d))%2 for d in (0,1))
                    zero=[25*x if x!="" else "" for x in bits]
                    labels.append((stamps[j],*bits,*("valid" if x!="" else "missing" for x in bits),*zero))
                    hide=o.audit_day(stamps[j]);feedback.append((stamps[j],"" if hide else bits[0],""))
    native=directory/"panels.csv.gz"
    write(native,(*o.KEYS,*(f"p_{a}_{s}" for a in o.BASELINES for s in o.frozen.STATES),*("m_"+a for a in o.BASELINES)),original)
    write(directory/"transformed.csv.gz",OUTPUT,wrapped);write(source/"assessment.csv.gz",("timestamp","nb","sb","A_reason","B_reason","A_count","B_count"),labels)
    write(source/"feedback.csv.gz",("timestamp","nb","sb"),feedback)
    return source,native,certs


class Cases(unittest.TestCase):
    def test_exact_labels_subsets_and_quota(self):
        q=np.array([.2,.7,.4,.5]);p=np.array([.3,.55,.4,.51]);d=risk.excess(q,p);prices=d.max(1)
        for i in range(4):
            for y in (0,1):
                self.assertAlmostEqual(d[i,y],math.log((q[i] if y else 1-q[i])/(p[i] if y else 1-p[i])))
        labels=np.array([1,-1,0,-1]);sorted_costs=np.sort(prices)[::-1]
        for subset in itertools.product((0,1),repeat=4):
            select=np.asarray(subset,bool);n=sum(subset);k=5
            actual=risk.subset_metrics(select,labels,d,prices,sorted_costs,k,"subset_common")
            choices=list(itertools.product(*[(0,1) if y<0 else (y,) for y in labels]))
            values=[sum(d[i,y[i]] for i in range(4) if select[i]) for y in choices]
            self.assertAlmostEqual(actual["compatible_min_excess_nats"],min(values));self.assertAlmostEqual(actual["compatible_max_excess_nats"],max(values))
            best=max(sum(prices[i] for i in ids) for ids in itertools.combinations(range(4),n))
            self.assertAlmostEqual(actual["size_only_max_nats"],best);self.assertFalse(actual["point_or_size_theorem_applies"])
        for site,salt,resource in (("broadway_2019","R26-A","j4vh-b42a"),("broadway_2017","R25-A","j4vh-b42a"),("fremont_2015","R23-A","65db-xm6k")):
            tok=o.frozen.SITE.set(o.context(site))
            try:
                t="2019-01-01T03:00:00-08:00";key=f"{salt}|{resource}|{t[:10]}"
                self.assertEqual(o.audit_day(t),hashlib.sha256(key.encode()).digest()[0]<64)
                self.assertEqual(o.frozen.hashes([t])[0],tuple(hashlib.sha256(f"BGT-R15-allocation-v1|{t}|{v}".encode()).digest() for v in o.context(site).fields))
            finally:o.frozen.SITE.reset(tok)

    def test_both_labels_and_all_native_modes(self):
        q=np.array([1e-250,np.nextafter(1.,0),.2,.8,*([.3]*16)]);g=np.array([.2,.4,.95,.05,*([.3]*16)])
        for v in (q,g):
            for a in o.WRAPPERS:
                r=issue_arm(MODES[a],q,v);d=risk.check_arm(a,q,v,r.a_probabilities,r.weights,r.worst_cost)
                self.assertTrue(np.isfinite(d).all())
                if v is q:np.testing.assert_array_equal(d,np.zeros((len(q),2)))
        q=np.full(20,.1);g=q.copy();g[1]=.9999
        r=issue_arm(MODES["subset_common"],q,g)
        self.assertGreater(r.max_cost,risk.EPSILON)
        self.assertLessEqual(r.top_k_cost,2*risk.EPSILON+1e-14)

    def test_featured_pairs_and_short_months(self):
        with tempfile.TemporaryDirectory() as temp:
            d=Path(temp);token=o.frozen.SITE.set(o.context("broadway_2019"))
            try:
                src,native,cs=invented(d);meta=o.score(d,native,src,cs)
            finally:o.frozen.SITE.reset(token)
            with gzip.open(d/"score_groups.json.gz","rt") as f:cl=json.load(f)["scenarios"]["permanent"]["clocks"]
            for clock,groups in cl.items():
                self.assertEqual(len(groups["all"]["comparisons"]),231);self.assertEqual(len(groups["months"]),24)
                for v in ("casewise_vs_uniform","subset_common_vs_hourly_common"):
                    self.assertIsNone(groups["years"]["2019"]["comparisons"][v]["a"]["withheld"]["observed_nats"])
                    contrast=groups["all"]["comparisons"][v]["a"]["withheld"]
                    self.assertAlmostEqual(contrast["observed_nats"],sum(a["additive_nats"] for a in contrast["by_class"].values()))
                    self.assertLessEqual(contrast["lower_nats"],contrast["upper_nats"])
                    self.assertAlmostEqual(contrast["observed_nats"],sum(period["comparisons"][v]["a"]["withheld"]["additive_nats"] for period in groups["months"].values()))
                self.assertEqual(groups["months"]["2019-01"]["budget"],0)
            with gzip.open(d/"same_set_budgets.csv.gz","rt") as f:budgets=list(csv.DictReader(f))
            self.assertTrue(any(r["subset"]=="union/exclusive/casewise_vs_uniform" for r in budgets))
            zero=next(r for r in budgets if r["month"]=="2019-01" and r["subset"]=="schedule/a/bank")
            self.assertEqual((zero["K_protection"],zero["n"],zero["realized_excess_nats"]),("1","0",""))
            self.assertTrue(all(o.core.sha(d/n)==x["sha256"] for n,x in meta["artifacts"].items()))

if __name__=="__main__":unittest.main()
