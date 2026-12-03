"""Artificial direction-hours only. Verify exact schedule and missing-label endpoints."""
from itertools import combinations,product
import hashlib
import math
import unittest
import numpy as np

from outcomes import ARMS,DIRECTIONS,Panel,allocations,evaluate,schedule_contrast,select,spectrum,summarize_clock,tie_keys


class OutcomesTest(unittest.TestCase):
    def test_maximum_and_tie(self):
        stamps=tuple(s for s in ("a","b","c","d") for _ in range(2))
        dr=DIRECTIONS*4;keys=tie_keys(stamps,dr)
        self.assertEqual(keys[0],hashlib.sha256(b"BGT-R15-allocation-v1|a|north").digest())
        self.assertEqual(keys[1],hashlib.sha256(b"BGT-R15-allocation-v1|a|south").digest())
        p=np.array([.7,.8,.5,.5,.8,.1,.8,.8])
        choices=[z for z in combinations(range(8),2) if stamps[z[0]]!=stamps[z[1]]]
        chosen=select(p,stamps,dr,keys,2)
        self.assertEqual(sum(p[i] for i in chosen),max(sum(p[i] for i in z) for z in choices))
        tied=sorted((i for i in (1,4,6,7)),key=lambda i:(keys[i],stamps[i],dr[i]))
        target=[]
        for i in tied:
            if stamps[i] not in {stamps[j] for j in target}:target.append(i)
        self.assertEqual(chosen,tuple(target[:2]))
        mask=np.isin(np.arange(8),chosen)
        y=np.array([1,-1,0,1,-1,0,1,-1])
        for other in choices:
            second=np.isin(np.arange(8),other)
            b=schedule_contrast(mask,second,y)
            values=[]
            for completion in product((0,1),repeat=3):
                yy=y.copy();yy[yy<0]=completion
                values.append(int(yy[mask].sum()-yy[second].sum()))
            self.assertEqual((b["lower"],b["upper"]),(min(values),max(values)))

    def test_empty_and_paired_log_bounds(self):
        Y=np.array([-1,-1,1]);pa=np.array([.75,.62,.2]);pb=np.array([.81,.5,.4])
        for y in (Y,np.array([-1,-1,-1])):
            missing=y<0
            result=evaluate(y,{a:pa if a=="protect05" else pb for a in ARMS},
                {a:np.array([True,False,False]) for a in ARMS},np.repeat(.25,3))
            vals=[]
            for completion in product((0,1),repeat=sum(missing)):
                yy=y.copy();yy[missing]=completion
                vals.append(math.fsum(math.log((b if z else 1-b)/(a if z else 1-a)) for z,a,b in zip(yy,pa,pb)))
            b=result["primary_bounds"]
            self.assertAlmostEqual(min(vals),b["lower_nats"]);self.assertAlmostEqual(max(vals),b["upper_nats"])
            self.assertEqual(result["realized_score_available"],bool(np.any(~missing)))
            self.assertEqual(b["accepted_only_nats"] is None,bool(np.all(missing)))

    def test_unknown_month_selections_preserved(self):
        dates=tuple(f"2001-01-01T{h:02}:00:00-08:00" for h in range(12) for _ in range(2))
        dr=DIRECTIONS*12;p=np.linspace(.25,.8,24);y=np.full(24,-1,dtype=int)
        panel=Panel("2001-01",dates[0],dates,dr,{a:p.copy() for a in ARMS},y)
        panels={c:{"2001-01":panel} for c in ("delayed","prompt")}
        plans,work=allocations(panels)
        g,rows,w=summarize_clock(panels["delayed"],plans["delayed"],"delayed")
        self.assertEqual(len(rows),14);self.assertEqual(len(w),24)
        self.assertTrue(all(r["y"]=="" for r in rows));self.assertEqual(work["delayed"]["protect05"]["shifts"],1)
        self.assertIsNone(g["all"]["arms"]["base"]["loss_nats"])
        paired=g["all"]["comparisons"]["protect05_minus_reference"]
        self.assertIsNone(paired["paired_nats"]);self.assertEqual(paired["schedule"]["shared_unknown"],1)
        self.assertEqual((paired["schedule"]["lower"],paired["schedule"]["upper"]),(0,0))

    def test_cross_horizons_bank_and_all_control_pairs(self):
        labels=np.array([0,1,-1,0])
        probs={a:np.array([.11+.015*i,.62-.02*i,.54-.017*i,.40+.02*i]) for i,a in enumerate(ARMS)}
        selections={a:np.array([True,False,False,False]) if i%2==0 else np.array([False,False,True,False]) for i,a in enumerate(ARMS)}
        g=evaluate(labels,probs,selections,np.full(4,.25))
        self.assertEqual(len(g["comparisons"]),91)
        self.assertEqual(set(g["arms"]),set(ARMS))
        for key,rec in g["comparisons"].items():
            first,second=key.split("_minus_")
            known=0.
            for i,y in enumerate(labels):
                if y>=0:
                    p,q=probs[first][i],probs[second][i]
                    known+=math.log((q if y else 1-q)/(p if y else 1-p))
            self.assertAlmostEqual(rec["paired_nats"],known)
            for z in (0,1):
                p,q=probs[first][2],probs[second][2]
                full=known+math.log((q if z else 1-q)/(p if z else 1-p))
                self.assertGreaterEqual(full+1e-12,rec["full_panel_lower_nats"])
                self.assertLessEqual(full-1e-12,rec["full_panel_upper_nats"])
        for key in ("protect05_minus_reference","protect05_minus_proposal","protect05_minus_protect01","protect05_minus_no_reinvest","half_minus_bayes","empty8_minus_bank"):
            self.assertIn(key,g["comparisons"])

    def test_spectra_count_all_ties_and_endpoint_quantiles(self):
        v=spectrum([0.,-2.,0.,2.])
        self.assertEqual((v["n"],v["negative"],v["zero"],v["positive"]),(4,1,2,1))
        self.assertEqual((v["q00"],v["q25"],v["q50"],v["q75"],v["q100"]),(-2.,-.5,0.,.5,2.))
        self.assertEqual((v["negative_sum"],v["positive_sum"]),(-2.,2.))
        self.assertEqual(spectrum([.5])["q99"],.5)
        self.assertIsNone(spectrum([])["q01"])
        y=np.array([1,0,-1]);p=np.array([.5,.5,.2]);q=np.array([.5,.6,.2])
        g=evaluate(y,{a:p if a=="protect05" else q for a in ARMS},{a:np.array([1,0,0],dtype=bool) for a in ARMS},np.ones(3)/6)
        v=g["comparisons"]["protect05_minus_reference"]
        self.assertEqual(v["issued_probability_delta_spectrum"]["zero"],2)
        self.assertEqual(v["settled_loss_delta_spectrum"]["n"],2)
        self.assertEqual(v["material_probability_disagreements"],1)
        self.assertAlmostEqual(v["material_valid_loss_delta"]+v["nonmaterial_valid_loss_delta"],v["paired_nats"])


if __name__=="__main__":unittest.main()
