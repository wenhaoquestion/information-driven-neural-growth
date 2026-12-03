"""Exhaustive small joint-outcome and exact physical-hour schedule examples."""
from itertools import combinations,product
import hashlib
import math
import unittest

import numpy as np

from outcomes import Panel,clock_results,ARMS,DESIGNS,HIT_EXCLUSIVE,HIT_MARGINAL,LABELS,LOSSES,disposition,evaluate,loss_vectors,ordering,paired_schedule,tie_keys


class JointOutcomesTest(unittest.TestCase):
    def test_three_schedules_and_cardinal_tie(self):
        stamps=tuple("abcd");keys=tie_keys(stamps)
        self.assertEqual(keys[0][0],hashlib.sha256(b"BGT-R15-allocation-v1|a|north").digest())
        self.assertEqual(keys[0][1],hashlib.sha256(b"BGT-R15-allocation-v1|a|south").digest())
        p=np.array([[.45,.25,.20,.10],[.1,.25,.25,.40],[.14,.25,.60,.01],[.20,.10,.25,.45]])
        for mode in DESIGNS:
            allowed=(0,1) if mode=="fixed_base_hours" else tuple(range(4))
            chosen,_=ordering(p,stamps,keys,mode,2,allowed if mode=="fixed_base_hours" else None)
            def value(i,d):
                return p[i,1+d]+(p[i,3] if mode=="marginal" else 0.)
            opt=max(sum(value(i,d) for i,d in zip(hrs,dr)) for hrs in combinations(allowed,2) for dr in product((0,1),repeat=2))
            self.assertAlmostEqual(sum(v for _,_,v in chosen),opt)
            self.assertEqual(len({i for i,_,_ in chosen}),2)
        p=np.tile([.25]*4,(4,1));chosen,rec=ordering(p,stamps,keys,"exclusive",2)
        top=sorted((min((keys[i][d],i,d) for d in (0,1)) for i in range(4)))[:2]
        self.assertEqual([(i,d) for i,d,_ in chosen],[(i,d) for _,i,d in top])
        self.assertEqual(rec["direction_ties"],4);self.assertEqual(rec["score_tie_unselected_at_boundary"],2)

    def test_partial_opposing_on_shared_hours_and_attribution(self):
        y=np.array([[1,-1],[-1,0],[-1,-1],[1,1],[0,1]])
        ok,complete,state=disposition(y);a=np.array([0,0,2,1,0]);b=np.array([1,2,0,1,1])
        legal=[np.flatnonzero(x) for x in ok]
        for hit in (HIT_EXCLUSIVE,HIT_MARGINAL):
            d=paired_schedule(a,b,ok,complete,state,hit);vals=[]
            for completion in product(*legal):
                x=np.asarray(completion);vals.append(int((hit[a,x]-hit[b,x]).sum()))
            self.assertEqual((d["lower"],d["upper"]),(min(vals),max(vals)))
            self.assertEqual(d["shared_slot"],1);self.assertEqual(d["opposite_on_shared"],2)
            self.assertEqual(d["first_only_hours"],1);self.assertEqual(d["second_only_hours"],1)
            for key in ("lower","upper"):self.assertEqual(d[key],sum(v[key] for v in d["parts"].values()))
        # North already busy: grow selects north, root south; no feasible completion makes root score an exclusive hit.
        d=paired_schedule(a[:1],b[:1],ok[:1],complete[:1],state[:1],HIT_EXCLUSIVE)
        self.assertEqual((d["lower"],d["upper"]),(0,1))
        d=paired_schedule(a[:1],a[:1],ok[:1],complete[:1],state[:1],HIT_EXCLUSIVE)
        self.assertEqual((d["lower"],d["upper"]),(0,0))

    def test_joint_loss_feasible_bounds_and_direct_partial_marginal(self):
        y=np.array([[0,0],[1,0],[0,1],[1,1],[1,-1],[-1,0],[-1,-1],[1,0],[1,1],[0,0]],dtype=np.int8)
        p=np.tile([.4,.20,.15,.25],(10,1));q=np.tile([.4,.30,.05,.25],(10,1))
        probs={a:p.copy() if a=="grow" else q.copy() for a in ARMS}
        schedules={(s,a):np.array([0]+[2]*9) for s in DESIGNS for a in ARMS}
        g=evaluate(y,probs,schedules,np.array(["2000-01"]*len(y)))
        self.assertEqual((g["complete_pairs"],g["complete_discordant"],g["budget"]),(7,3,1))
        self.assertEqual(g["arms"]["grow"]["direct_marginals"]["northbound"]["partial_only_labels"],1)
        ok,comp,states=disposition(y);pair=g["comparisons"]["grow_minus_root"]["loss"]
        # Direct scalar formulas do not use the scoring implementation.
        def individual(v,state,name):
            north,south=LABELS[state]
            if name=="joint":return -math.log(v[state])
            if name=="conditional":return -math.log(v[state]/(v[1]+v[2])) if state in (1,2) else 0.
            return -.5*(math.log(v[1]+v[3] if north else v[0]+v[2])+math.log(v[2]+v[3] if south else v[0]+v[1]))
        for name in LOSSES:
            possible=[]
            for completion in product(*(np.flatnonzero(row) for row in ok)):
                possible.append(sum(individual(p[i],state,name)-individual(q[i],state,name) for i,state in enumerate(completion)))
            self.assertAlmostEqual(pair[name]["lower_nats"],min(possible))
            self.assertAlmostEqual(pair[name]["upper_nats"],max(possible))
        self.assertAlmostEqual(pair["joint"]["observed_nats"],pair["conditional"]["observed_nats"])
        self.assertEqual(len(g["comparisons"]),78)

    def test_all_six_witnesses_attain_separate_bounds(self):
        y=np.array([[1,-1]]+[[1,0]]*9,dtype=np.int8)
        p=np.tile([.4,.20,.15,.25],(10,1));q=np.tile([.4,.30,.05,.25],(10,1))
        probs={a:p.copy() if a=="grow" else q.copy() for a in ARMS}
        panel=Panel("2001-01","issue",tuple(str(i) for i in range(10)),y,probs)
        plans={(design,a):((0,int(a=="grow"),.3),) for design in DESIGNS for a in ARMS}
        group,_,witness=clock_results({panel.month:panel},{panel.month:plans},"delayed")
        by_name={w["quantity"]:w for w in witness}
        self.assertEqual(len(witness),6)
        self.assertEqual(set(by_name),{prefix+"_"+name for prefix,names in (("schedule",DESIGNS),("loss",LOSSES)) for name in names})
        z=group["all"]["comparisons"]["grow_minus_root"]
        for name in DESIGNS:
            w=by_name["schedule_"+name];v=z["schedules"][name]
            self.assertEqual(w["first_choice"],"southbound")
            for bound,k in (("lower","min_delta"),("upper","max_delta")):
                self.assertEqual(v[bound],v["observed_complete_hit_difference"]+w[k])
        for name in LOSSES:
            w=by_name["loss_"+name];v=z["loss"][name]
            self.assertEqual(w["first_choice"],"")
            for bound,k in (("lower_nats","min_delta"),("upper_nats","max_delta")):
                self.assertAlmostEqual(v[bound],v["observed_nats"]+w[k])
        self.assertNotEqual(by_name["schedule_marginal"]["min_delta"],by_name["loss_marginal"]["min_delta"])

    def test_no_complete_or_discordant_evidence(self):
        for y in (np.array([[1,-1]]*10),np.array([[0,0]]*10)):
            p={a:np.tile([.25]*4,(10,1)) for a in ARMS}
            ix=np.array([0]+[2]*9);slots={(s,a):ix for s in DESIGNS for a in ARMS}
            g=evaluate(y,p,slots,np.array(["2000-01"]*10));d=g["comparisons"]["grow_minus_root"]
            self.assertIsNone(d["loss"]["conditional"]["nats_per_discordant_pair"])
            self.assertEqual(d["schedules"]["exclusive"]["lower"],0)
            self.assertEqual(d["schedules"]["exclusive"]["upper"],0)
            if y[0,1]<0:
                self.assertIsNone(d["loss"]["joint"]["observed_nats"])
                self.assertEqual(g["arms"]["grow"]["schedules"]["marginal"]["all"]["identified_hits"],1)


if __name__=="__main__":unittest.main()
