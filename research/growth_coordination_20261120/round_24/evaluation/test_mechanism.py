"""Exercise the archived-service reader with invented data and native evidence; no field source is opened."""
import json
import math
from pathlib import Path
import sys
import unittest
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parent/'prototype'))
import mechanism as m
import residual_fixture as f
from residual_head import ResidualHead

def fixture(profile,arm,clock,count=19):
    d=m.CLOCKS[clock];w=5
    mode={'fixed_stump':'immediate_stump','fixed_pair':'immediate_pair'}.get(arm,arm)
    h=ResidualHead(3,mode,d,w)
    inputs=f.data(profile,blocks=count);blocks={};rec=[];shadows={}
    for t,(q,b,x,y) in enumerate(inputs):
        held=y<0
        z=np.where(held,np.arange(len(y))%2,y) if profile!='empty' else y.copy()
        blocks[t]=m.Block(f"test-{t:02}",[],b,x,y,z,held,{})
    for k,t,tail in f.clock(count,d):
        q,b,x,y=inputs[t]
        if k=='release':
            rel=h.release(t,y,terminal=tail)
            rec.append(dict(kind='release',block=t,terminal=tail,arms={arm:rel}))
        else:
            p=h.issue(t,b,x,joint=q)
            note={k:getattr(p,k) for k in ('state','role_states','ranking','review_origin','shadow_index','pending_review_block')}
            rec.append(dict(kind='issue',block=t,arms={arm:note}));blocks[t].original[arm]=p.a_probabilities
            if p.shadow_index is not None:
                for name,vec in p.role_a_probabilities.items():shadows[clock,t,arm,p.review_origin,name]=vec
    tables,summary=m.analyze(arm,clock,blocks,json.loads(json.dumps(rec)),shadows,warm=w)
    assert not shadows
    return tables,summary


class MechanismTests(unittest.TestCase):
    def test_live_dispositions_and_telescope(self):
        for clock in m.CLOCKS:
            for name in ('parity','empty','fallback','veto_x','veto_z'):
                with self.subTest(clock=clock,profile=name):
                    (o,s,r,v),summary=fixture(name,'direct',clock)
                    if name=='parity':
                        self.assertEqual(r[0]['decision'],'T');self.assertEqual(len(m.state(json.loads(r[0]['nominee_state']))[0]),2)
                    if name=='fallback':self.assertEqual(r[0]['decision'],'R')
                    if name=='empty':self.assertTrue(all(z['known']==0 and z['service_months']==0 for z in r))
                    if name.startswith('veto_'):self.assertIn('ts0' if name=='veto_x' else 'ts1',json.loads(r[0]['vetoes']))
            for arm in ('fixed_pair','fixed_stump','global','staged'):
                tables,summary=fixture('rotation',arm,clock)
                self.assertTrue(tables[0] and tables[3])

    def test_terminal_no_service(self):
        for n in (8,9):
            for c in m.CLOCKS:
                (o,s,r,v),summary=fixture('parity','direct',c,n)
                self.assertTrue(r[-1]['terminal']);self.assertEqual(r[-1]['service_months'],0)
                self.assertIsNone(r[-1]['first_held_gain']);self.assertEqual(r[-1]['decision'],'censored' if n==8 else 'T')

    def test_thresholds(self):
        g=dict(m.THRESHOLDS)
        self.assertEqual(m.role_and_veto(g,True),('T',[]))
        for k in ('ti','tr','ts0','ts1'):
            small=dict(g);small[k]=math.nextafter(g[k],0.)
            self.assertEqual(m.role_and_veto(small,True),('R',[k]))

if __name__=='__main__':unittest.main()
