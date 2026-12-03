"""Exhaustive four-state paired checks and equal-probability schedule fixtures."""
import hashlib
import itertools
import math
import unittest
import numpy as np
import outcomes as o


class RegisteredTests(unittest.TestCase):
    def test_gain_and_classes(self):
        m=np.array([.8,.2,.8,.3,.5]);h=np.full(5,.5)
        y=np.array([1,0,0,-1,-1]);mask=np.array([1,1,1,1,0],bool)
        r=o.north_score(o.north_loss(h)-o.north_loss(m),y,mask)
        self.assertEqual((r['valid'],r['missing'],r['by_class']['busy']['n'],r['by_class']['quiet']['n']),(3,1,1,2))
        self.assertAlmostEqual(r['observed_nats'],2*math.log(.8/.5)+math.log(.2/.5))
        self.assertAlmostEqual(r['lower_nats'],r['observed_nats']+math.log(.3/.5));self.assertAlmostEqual(r['upper_nats'],r['observed_nats']+math.log(.7/.5))
        no=o.north_score(o.north_loss(m),y,mask&False)
        self.assertIsNone(no['observed_nats']);self.assertIsNone(no['nats_per_valid']);self.assertEqual(no['additive_nats'],0)
        for t in ('2018-01-01','2018-06-16','2021-12-31'):
            self.assertEqual(o.audit_day(t),hashlib.sha256(('R22-north-audit|'+t).encode()).digest()[0]<64)

    def test_exact_scalar_and_north_south_ties(self):
        t=[f'2018-01-01T{i:02d}:00:00-08:00' for i in range(20)]
        keys=o.hashes(t);q=np.tile([.35,.25,.25,.15],(20,1))
        m=np.full(20,.4);m[8]=np.nextafter(.4,1.);m[11]=np.nextafter(.4,1.)
        ids,_=o.rank(q,m,t,keys,'north');self.assertEqual({i for i,_,_ in ids},{8,11})
        self.assertEqual(keys[8][0],hashlib.sha256(('BGT-R15-allocation-v1|'+t[8]+'|north').encode()).digest())
        ids,diag=o.rank(q,m,t,keys,'exclusive')
        pred=sorted(min((keys[i][d],t[i],o.DIRECTIONS[d],i,d) for d in range(2)) for i in range(20))[:2]
        self.assertEqual([(i,d) for i,d,_ in ids],[(i,d) for _,_,_,i,d in pred]);self.assertEqual(diag['within_hour_direction_ties'],20)

    def test_exhaustive_full_bounds_and_witness(self):
        y=np.asarray([[1,0],[0,-1],[-1,1],[-1,-1],[1,1]])
        qs=np.tile([.35,.15,.15,.35],(5,1));cs=np.tile([.2,.1,.3,.4],(5,1))
        m=np.full(5,.5);n=np.full(5,.5)
        a={'north':np.array([2,0,0,2,2]),'exclusive':np.array([2,0,1,2,2])}
        b={'north':np.array([2,0,2,0,2]),'exclusive':np.array([2,1,2,0,2])}
        mask=np.array([1,1,1,1,0],bool);r=o.compare((qs,m),(cs,n),y,mask,a,b)
        states=[(0,0),(1,0),(0,1),(1,1)]
        legal=[[i for i,x in enumerate(states) if all(j<0 or j==k for j,k in zip(row,x))] for row in y]
        for design in o.DESIGNS:
            vals=[]
            for fill in itertools.product(*legal):
                def hits(ix):
                    return sum(int(d<2 and states[z][d]==1 and (design=='north' or sum(states[z])==1)) for d,z in zip(ix,fill))
                vals.append(hits(a[design])-hits(b[design]))
            self.assertEqual((r['schedules'][design]['lower'],r['schedules'][design]['upper']),(min(vals),max(vals)))
        totals=[sum(math.log(qs[i,z]/cs[i,z]) for i,z in enumerate(fill)) for fill in itertools.product(*legal)]
        self.assertAlmostEqual(min(totals),r['joint']['lower_nats']);self.assertAlmostEqual(max(totals),r['joint']['upper_nats'])
        w=o.primary_witness('permanent','delayed',range(5),['2018-03']*5,y,mask,{'guarded':qs,'unguarded':cs},{'guarded':m,'unguarded':n},
                        {(d,arm):sel[d] for arm,sel in [('guarded',a),('unguarded',b)] for d in o.DESIGNS})
        for name,k in [('joint_loss',r['joint']),('all_north_loss',r['north']['all']),('withheld_north_loss',r['north']['withheld']),
                       ('north_hits',r['schedules']['north']),('exclusive_hits',r['schedules']['exclusive'])]:
            row=[z for z in w if z['quantity']==name];start=k.get('additive_nats',k.get('additive_observed_hit_gain'))
            for side,tag in [('min_gain','lower'),('max_gain','upper')]:
                self.assertAlmostEqual(start+sum(z[side] for z in row),k[tag if tag in k else tag+'_nats'])

    def test_lift_identity_and_b_only(self):
        m=np.array([.9,.65,.55,.1,.2]);n=np.array([.3,.5,.8,.7,.2]);y=np.asarray([[0,0],[1,0],[0,1],[1,1],[-1,1]])
        def lift(w):return np.column_stack((.7*(1-w),.4*w,.3*(1-w),.6*w))
        ix=np.ones(5,dtype=bool);sel={s:np.full(5,2) for s in o.DESIGNS};r=o.compare((lift(m),m),(lift(n),n),y,ix,sel,sel)
        self.assertEqual(r['north']['all']['valid'],4);self.assertAlmostEqual(r['north']['all']['observed_nats'],r['joint']['observed_nats'])
        self.assertIsNone(r['schedules']['north']['observed_hit_gain'])


if __name__=='__main__':unittest.main()
