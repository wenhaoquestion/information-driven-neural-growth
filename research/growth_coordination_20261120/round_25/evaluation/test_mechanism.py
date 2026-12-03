"""Invented field-calendar blocks cover impossible cells, nominee displacement, first service, and terminal closure."""
import json
from pathlib import Path
import sys
import unittest
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'prototype'),str(HERE.parents[1]/'round_24/prototype')]
import mechanism as m
from domain_head import DomainHead, audit_opening
from residual_head import ResidualHead

ALLOWED=(6,16,23,24,25)
PARITY=[(6,16)]


def exercise(mode,clock,*,empty=False,total=17,warm=5):
    d=m.CLOCKS[clock]
    domain_mode=mode.startswith('domain_') or mode=='band'
    translated={'fixed_pair':'immediate_pair','domain_fixed_pair':'immediate_pair','fixed_stump':'immediate_stump','band':'immediate_band'}.get(mode,mode.removeprefix('domain_'))
    cert=DomainHead(26,translated,d,warm,domain=m.CERT,allowed_predicates=ALLOWED,band_pairs=PARITY)
    head=cert if domain_mode else ResidualHead(26,translated,d,warm,allowed_predicates=ALLOWED)
    bx={};records=[];shadows={};detached={}
    for t in range(total):
        x=np.repeat(m.CERT,4,axis=0);n=len(x);b=np.full(n,(.47,.5,.53,.49)[t%4]);frac=np.tile(np.arange(4),72)
        y=(frac<np.where(x[:,6] & (1-x[:,16]),4,1)).astype('i1')
        held=(np.arange(n)+t)%11==0
        z=y.copy();y[held]=-1
        if empty:y[:]=-1
        bx[t]=m.Block('M'+str(t),[],b,x,y,z,held,{})
    def release(t,terminal):
        r=head.release(t,bx[t].feedback,terminal=terminal)
        records.append(dict(kind='release',block=t,terminal=terminal,arms={mode:r}))
    for t,v in bx.items():
        if t>=d:release(t-d,False)
        if not domain_mode and mode in ('direct','staged','fixed_pair') and t>=warm and (t-warm)%(3+d)==0:
            detached[t]=audit_opening(head,cert)
        item=head.issue(t,v.b,v.x);v.original[mode]=item.a_probabilities
        fields=("state","ranking","role_states","review_origin","shadow_index","pending_review_block")
        records.append(dict(kind='issue',block=t,arms={mode:{k:getattr(item,k) for k in fields}}))
        if item.shadow_index:
            for role,p in item.role_a_probabilities.items():shadows[clock,t,mode,item.review_origin,role]=p
    for t in range(total-d,total):release(t,True)
    records=json.loads(json.dumps(records))
    m.old.openings=m.checked_open
    tables,summary=m.old.analyze(mode,clock,bx,records,shadows,warm=warm)
    assert not shadows
    by={r["block"]:r for r in records if r["kind"]=="issue"}
    closes={r["origin"]:r for r in tables[2]}
    dis=[]
    for row in tables[0]:
        t=row['origin'];rank=by[t]['arms'][mode]['ranking']
        if t in detached:
            rr=json.loads(json.dumps(detached[t]['ranking']));m.check_rank(t,mode,clock,bx,rr)
            assert m.state(rr['comparison']['four_cell_state'])==m.state(rank['challenger_state']);rank=rr
        if 'comparison' in rank:dis.append(m.displacement(mode,clock,t,rank,bx,closes.get(t)))
    return tables,summary,dis


class Tests(unittest.TestCase):
    def test_native_domain_and_old_histories(self):
        for c in m.CLOCKS:
            for arm in m.ARMS:
                with self.subTest(clock=c,arm=arm):
                    tables,stats,dis=exercise(arm,c)
                    self.assertGreater(stats['verified_openings'],1)
                    if arm in ('domain_direct','direct'):
                        self.assertTrue(dis[0]['changes_nominee'])
                        self.assertTrue(dis[0]['is_new_three_region'])
                        self.assertEqual(dis[0]['domain_confirmation_choice'],'T')
                        if arm=='domain_direct':
                            self.assertEqual(tables[2][0]['decision'],'T')
                            self.assertTrue(tables[2][0]['installed'])
                            self.assertGreater(tables[2][0]['service_months'],0)

    def test_no_support_and_terminal(self):
        for c in m.CLOCKS:
            for empty,n in ((True,9),(False,8),(False,9)):
                tables,stats,dis=exercise('domain_direct',c,empty=empty,total=n)
                self.assertEqual(tables[2][-1]['service_months'],0)
                self.assertIsNone(tables[2][-1]['first_held_gain'])
                self.assertEqual(tables[2][-1]['decision'],'I' if empty else 'censored' if n==8 else 'T')
                self.assertEqual(tables[2][-1]['terminal'],True)
                if empty:self.assertEqual(tables[0][0]['eligible'],0)
    def test_projected_cells_and_equal_partition(self):
        for a,b in (((23,24),(24,25)),((23,25),(24,25))):self.assertEqual(m.geometry(a,m.CERT)[1],m.geometry(b,m.CERT)[1])
        self.assertEqual(m.geometry((6,16),m.CERT)[0],(0,2,3))
        self.assertEqual(m.geometry((6,23),m.CERT)[0],(0,1,2,3))


if __name__=='__main__':unittest.main()
