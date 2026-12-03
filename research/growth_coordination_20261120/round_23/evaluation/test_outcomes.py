"""Exhaustive four-state paired checks and equal-probability schedule fixtures."""
import hashlib
import itertools
import math
import unittest
import numpy as np
import outcomes as o


class RegisteredTests(unittest.TestCase):
    def setUp(self):
        token=o.SITE.set(o.SITES["fremont"]);self.addCleanup(o.SITE.reset,token)

    def test_both_site_ids_and_calibration(self):
        for name in ("fremont","thomas"):
            token=o.SITE.set(o.SITES[name])
            try:
                site=o.SITES[name];t="2024-02-01T00:00:00-08:00"
                self.assertEqual(o.hashes([t])[0],tuple(hashlib.sha256(("BGT-R15-allocation-v1|"+t+"|"+field).encode()).digest() for field in site.fields))
                self.assertEqual(o.audit_day(t),hashlib.sha256(("R23-A|"+site.resource+"|2024-02-01").encode()).digest()[0]<64)
            finally:o.SITE.reset(token)
        m=np.array([.1,np.nextafter(.1,0),.8,.91,.05]);bits=np.array([1,0,1,0,-1])
        r=o.calibration(m,bits,np.ones(5,bool))
        self.assertEqual([z["n"] for z in r["bins"]],[1,1,0,0,0,0,0,0,1,1])
        self.assertEqual(r["n"],4);self.assertEqual(r["busy"],2)
        self.assertAlmostEqual(r["brier"],sum((x-y)**2 for x,y in zip(m[:4],bits[:4]))/4)
        self.assertAlmostEqual(r["ece"],sum(abs(x-y) for x,y in zip(m[:4],bits[:4]))/4)
        self.assertIsNone(o.calibration(m,bits,np.zeros(5,bool))["ece"])

    def test_gain_and_classes(self):
        m=np.array([.8,.2,.8,.3,.5]);h=np.full(5,.5)
        y=np.array([1,0,0,-1,-1]);mask=np.array([1,1,1,1,0],bool)
        r=o.a_score(o.a_loss(h)-o.a_loss(m),y,mask)
        self.assertEqual((r['valid'],r['missing'],r['by_class']['busy']['n'],r['by_class']['quiet']['n']),(3,1,1,2))
        self.assertAlmostEqual(r['observed_nats'],2*math.log(.8/.5)+math.log(.2/.5))
        self.assertAlmostEqual(r['lower_nats'],r['observed_nats']+math.log(.3/.5));self.assertAlmostEqual(r['upper_nats'],r['observed_nats']+math.log(.7/.5))
        no=o.a_score(o.a_loss(m),y,mask&False)
        self.assertIsNone(no['observed_nats']);self.assertIsNone(no['nats_per_valid']);self.assertEqual(no['additive_nats'],0)
        for t in ('2018-01-01','2018-06-16','2021-12-31'):
            self.assertEqual(o.audit_day(t),hashlib.sha256(('R23-A|65db-xm6k|'+t).encode()).digest()[0]<64)

    def test_exact_scalar_and_a_south_ties(self):
        t=[f'2018-01-01T{i:02d}:00:00-08:00' for i in range(20)]
        keys=o.hashes(t);q=np.tile([.35,.25,.25,.15],(20,1))
        m=np.full(20,.4);m[8]=np.nextafter(.4,1.);m[11]=np.nextafter(.4,1.)
        ids,_=o.rank(q,m,t,keys,'a');self.assertEqual({i for i,_,_ in ids},{8,11})
        self.assertEqual(keys[8][0],hashlib.sha256(('BGT-R15-allocation-v1|'+t[8]+'|fremont_bridge_sb').encode()).digest())
        ids,diag=o.rank(q,m,t,keys,'exclusive')
        pred=sorted(min((keys[i][d],t[i],o.SITE.get().fields[d],i,d) for d in range(2)) for i in range(20))[:2]
        self.assertEqual([(i,d) for i,d,_ in ids],[(i,d) for _,_,_,i,d in pred]);self.assertEqual(diag['within_hour_direction_ties'],20)

    def test_exhaustive_full_bounds_and_witness(self):
        y=np.asarray([[1,0],[0,-1],[-1,1],[-1,-1],[1,1]])
        qs=np.tile([.35,.15,.15,.35],(5,1));cs=np.tile([.2,.1,.3,.4],(5,1))
        m=np.full(5,.5);n=np.full(5,.5)
        a={'a':np.array([2,0,0,2,2]),'exclusive':np.array([2,0,1,2,2])}
        b={'a':np.array([2,0,2,0,2]),'exclusive':np.array([2,1,2,0,2])}
        mask=np.array([1,1,1,1,0],bool);r=o.compare((qs,m),(cs,n),y,mask,a,b)
        states=[(0,0),(1,0),(0,1),(1,1)]
        legal=[[i for i,x in enumerate(states) if all(j<0 or j==k for j,k in zip(row,x))] for row in y]
        for design in o.DESIGNS:
            vals=[]
            for fill in itertools.product(*legal):
                def hits(ix):
                    return sum(int(d<2 and states[z][d]==1 and (design=='a' or sum(states[z])==1)) for d,z in zip(ix,fill))
                vals.append(hits(a[design])-hits(b[design]))
            self.assertEqual((r['schedules'][design]['lower'],r['schedules'][design]['upper']),(min(vals),max(vals)))
        totals=[sum(math.log(qs[i,z]/cs[i,z]) for i,z in enumerate(fill)) for fill in itertools.product(*legal)]
        self.assertAlmostEqual(min(totals),r['joint']['lower_nats']);self.assertAlmostEqual(max(totals),r['joint']['upper_nats'])
        w=o.primary_witness('permanent','delayed',range(5),['2018-03']*5,y,mask,{'guarded':qs,'unguarded':cs},{'guarded':m,'unguarded':n},
                        {(d,arm):sel[d] for arm,sel in [('guarded',a),('unguarded',b)] for d in o.DESIGNS})
        for name,k in [('joint_loss',r['joint']),('all_a_loss',r['a']['all']),('withheld_a_loss',r['a']['withheld']),
                       ('a_hits',r['schedules']['a']),('exclusive_hits',r['schedules']['exclusive'])]:
            row=[z for z in w if z['quantity']==name];start=k.get('additive_nats',k.get('additive_observed_hit_gain'))
            for side,tag in [('min_gain','lower'),('max_gain','upper')]:
                self.assertAlmostEqual(start+sum(z[side] for z in row),k[tag if tag in k else tag+'_nats'])

    def test_no_target_label_identification_is_not_a_measured_tie(self):
        y=np.full((12,2),-1,np.int8);audit=np.ones(12,bool)
        m={a:np.full(12,.25) for a in o.ARMS}
        q={a:np.column_stack((.6*(1-v),.5*v,.4*(1-v),.5*v)) for a,v in m.items()}
        shift=np.array([0]+[2]*11);sl={(d,a):shift.copy() for d in o.DESIGNS for a in o.ARMS}
        def check(g):
            self.assertEqual(g["complete"],0)
            v=g["comparisons"]["guarded_vs_unguarded"]
            for score in (*v["a"].values(),v["joint"]):
                self.assertIsNone(score["observed_nats"]);self.assertEqual(score["additive_nats"],0)
            p=v["a"]["withheld"];self.assertEqual((p["intended"],p["valid"],p["missing"]),(12,0,12))
            self.assertIsNone(p["nats_per_valid"])
            for z in p["by_class"].values():
                self.assertIsNone(z["nats"]);self.assertIsNone(z["nats_per_valid"]);self.assertEqual(z["n"],0)
            for h in v["schedules"].values():
                self.assertIsNone(h["observed_hit_gain"]);self.assertEqual(h["additive_observed_hit_gain"],0)
            return p,v["schedules"]["a"]
        p,h=check(o.evaluate_group(y,audit,q,m,sl))
        self.assertEqual((p["lower_nats"],p["upper_nats"],h["lower"],h["upper"]),(0,0,0,0))
        m["unguarded"]=np.full(12,.75);v=m["unguarded"]
        q["unguarded"]=np.column_stack((.6*(1-v),.5*v,.4*(1-v),.5*v))
        for design in o.DESIGNS:sl[design,"unguarded"]=np.array([2,0]+[2]*10)
        p,h=check(o.evaluate_group(y,audit,q,m,sl))
        self.assertLess(p["lower_nats"],0);self.assertGreater(p["upper_nats"],0);self.assertEqual((h["lower"],h["upper"]),(-1,1))

    def test_competition_ranks_and_missing_rank(self):
        y=np.array([[1,-1],[1,0],[1,1],[-1,1]]);mask=np.ones(4,bool)
        m={a:np.full(4,.75 if a in ("guarded","unguarded") else .25) for a in o.ARMS}
        q={a:np.column_stack((.6*(1-v),.4*v,.4*(1-v),.6*v)) for a,v in m.items()}
        slots={(k,a):np.full(4,2) for k in o.DESIGNS for a in o.ARMS}
        g=o.evaluate_group(y,mask,q,m,slots)["arms"]
        self.assertEqual([g[a]["a"]["withheld"]["rank"] for a in ("guarded","unguarded","bank")],[1,1,3])
        self.assertTrue(all(z["a"]["nonwithheld"]["rank"] is None for z in g.values()))
        self.assertIsNone(g["guarded"]["calibration"]["nonwithheld"]["ece"])

    def test_lift_identity_and_b_only(self):
        m=np.array([.9,.65,.55,.1,.2]);n=np.array([.3,.5,.8,.7,.2]);y=np.asarray([[0,0],[1,0],[0,1],[1,1],[-1,1]])
        def lift(w):return np.column_stack((.7*(1-w),.4*w,.3*(1-w),.6*w))
        ix=np.ones(5,dtype=bool);sel={s:np.full(5,2) for s in o.DESIGNS};r=o.compare((lift(m),m),(lift(n),n),y,ix,sel,sel)
        self.assertEqual(r['a']['all']['valid'],4);self.assertAlmostEqual(r['a']['all']['observed_nats'],r['joint']['observed_nats'])
        self.assertIsNone(r['schedules']['a']['observed_hit_gain'])


if __name__=='__main__':unittest.main()
