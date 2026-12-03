"""Check each original forecast, frozen history, prospective three-way evidence and next service."""
from collections import Counter
import hashlib
import json
import unittest
import numpy as np
import gate_fixture as f
a=f.a;old=f.old;HERE=f.HERE;REPORT=Counter()
def eq(x,y):assert x==y,(x,y)
def near(x,y,tol=1e-10):
    if y is None:eq(x,None)
    else:np.testing.assert_allclose(x,y,atol=tol,rtol=0)
def tree(x,y):eq(old.canonical(x),y)
def checkrank(z,e):
    for k,j in [('incumbent_tree','S'),('winner_tree','T'),('parent_tree','parent')]:tree(z[k],e[j])
    for k,j in [('edit','action'),('candidate_count','count'),('eligible_splits','eligible'),('ineligible_splits','ineligible'),('distinct_partitions','partitions')]:eq(z[k],e[j])
    near(z['incumbent_loss'],e['ls']);near(z['winner_loss'],e['lt'])
def check(policy,d,rows,width=3,warm=old.W):
    from gate_head import GateHead
    h=GateHead(width,policy,d,warm);o=f.Oracle(policy,range(width),width,warm);services={};samples=[]
    for op,t,tail in old.clock(len(rows),d):
        q,m,x,y=rows[t]
        if op=='issue':
            qq,mm,xx=q.copy(),m.copy(),x.copy();p=h.issue(t,qq,xx,m=mm);v=o.issue(t,q,m,x);qq[:]=.25;mm[:]=.333;xx[:]=0
            tol=3e-13 if policy=='bank' else 3e-15
            near(p.probabilities,v['p'],tol);near(p.a_probabilities,v['a'],tol)
            if v['weights'] is not None:near(p.bank_weights,v['weights'],7e-13)
            tree(p.tree,None if policy=='bank' else v['tree']);tree(p.nominee_tree,v['new']);tree(p.shadow_tree,v['T']);eq(p.shadow_index,v['idx']);eq(p.pending_review_block,v['pending'])
            near(p.shadow_probabilities,v['sh_joint'],3e-15);near(p.shadow_a_probabilities,v['sh'],3e-15);near(p.parent_a_probabilities,v['parent_a'],3e-15)
            near(p.parent_probabilities,None if v['parent_a'] is None else a.lift(q,v['parent_a']),3e-15)
            if v['rank'] is not None:checkrank(p.ranking,v['rank'])
            else:eq(p.ranking,None)
            if t==warm and policy not in ('base','bank'):
                cut=h.commission_receipt;tree(cut['tree'],o.start);tree(cut['root_tree'],o.root);checkrank(cut['root_ranking'],o.root_rank)
                for z,e in zip(cut['warm_rankings'],o.warm_ranks,strict=True):checkrank(z,e)
            if v['compare']:
                e=v['compare'];c=[j for j in p.service_comparisons if j['origin']==e['origin']];eq(len(c),1);s=c[0]
                eq(s['block_id'],t);eq(s['source'],dict(T='confirmed',P='fallback',I='retained')[e['role']]);eq(s['decision_role'],e['role'])
                tree(s['served_tree'],v['tree']);losses={}
                for name,key in [('incumbent','I'),('parent','P'),('nominee','T')]:
                    tr=e[key];tree(s[name+'_tree'],tr);av=a.rate(m,old.choose(tr,x))
                    near(s[name+'_a_probabilities'],av,4e-15);near(s[name+'_probabilities'],a.lift(q,av),4e-15)
                    losses[name]=float(a.loss(av,y).sum())
                services[t]=(e['origin'],losses);REPORT['next_'+s['source']]+=1
            if t>=warm and (v['new'] is not None or v['compare']):samples.append(dict(t=t,I=v['tree'],T=v['new'],a=float(v['a'][0]),joint=v['p'][0].tolist()))
        else:
            r=h.release(t,y,terminal=tail);st,e=o.release(t,y,tail)
            eq(r['known_a_count'],int(np.isin(y[:,0],(0,1)).sum()));eq(st is None,r['progress'] is None);eq(e is None,r['review'] is None)
            if t in services:
                orig,ll=services[t];s=next(v for v in r['split_service'] if v['origin']==orig)
                for k in ('incumbent','parent','nominee'):near(s[k+'_loss'],ll[k])
            if st:
                s=r['progress'];eq(s['used'],st['used']);eq(s['discarded'],not st['used']);eq(s['shadow_index'],st['idx'])
                if st['used']:
                    for k,j in [('gain_ti','gain'),('gain_tp','tp'),('gain_pi','pi'),('cumulative_gain_ti','cg'),('cumulative_gain_tp','cp'),('cumulative_gain_pi','pc'),
                                ('incumbent_loss','inc'),('parent_loss','parent'),('nominee_loss','trial')]:near(s[k],st[j])
                else:eq(s['gain_ti'],None);REPORT['discarded']+=1
            if e:
                s=r['review']
                for k,j in [('block_id','t'),('origin','origin'),('edit','edit'),('terminal','tail'),('decision_role','role'),('reason','reason'),('installed','installed'),
                            ('effective_issue_id','effective'),('issued_issue_ids','sent'),('discarded_issue_ids','discard'),('dispositions','choices')]:eq(s[k],e[j])
                eq(s['installed_role'],e['role'] if e['installed'] else None);tree(s['post_tree'],o.tree)
                for k,j in [('gain_ti','ti'),('gain_tp','tp'),('gain_pi','pi')]:near(s[k],e[j])
                if e['edit']=='split':near(s['gain_ti'],s['gain_tp']+s['gain_pi']);REPORT[e['reason']+'_'+e['role']]+=1
    return dict(root=o.root,events=o.events,samples=samples)

class TestGate(unittest.TestCase):
    def test_boundaries(self):
        from gate_head import split_dispositions
        for name,ti,tp,pi,expect in f.boundary():eq(split_dispositions(ti,tp,pi),expect)
        REPORT['exact_and_adjacent_thresholds']=len(f.boundary())
    def test_paths(self):
        doc=json.loads((HERE/'gate_fixture.json').read_text());canon=lambda z:json.loads(json.dumps(z))
        eq(doc['boundaries'],canon(f.boundary()))
        for d in (2,1):
            for mode in f.MODES:eq(canon(check(mode,d,a.data())),doc['trajectories'][str(d)][mode])
            for profile,by_clock in doc['targeted'].items():
                rows=f.designed(profile,d)
                for mode in f.MATCHED:
                    z=check(mode,d,rows,1,18);eq(canon(z),by_clock[str(d)][mode])
                    e=z['events'][0]
                    if profile=='horizon_fallback':eq((e['reason'],e['role']),('horizon','I' if mode.endswith('no_fallback') else 'P'))
                    if profile=='same_forecasts':eq(e['tp'],0.)
        assert REPORT['next_fallback']>0 and REPORT['next_confirmed']>0 and REPORT['next_retained']>0 and REPORT['discarded']>0
    def test_terminal(self):
        for d in (1,2):
            rows=f.designed('intermediate',d)
            for n,expected in [(19,'censored'),(28,'pending')]:
                e=check('original',d,rows[:n],1,18)['events'][0]
                eq(e['reason'],'upper');eq(set(e['choices'].values()),{expected})
            for mode in f.MATCHED:
                for profile,reason in [('common','upper'),('growth','upper'),('reject','lower'),('empty','terminal_censored')]:
                    z=check(mode,d,f.designed(profile,d)[:19],1,18);e=z['events'][0];eq(e['reason'],reason);eq(e['tail'],True);eq(e['effective'],None);eq(e['installed'],False)
if __name__=='__main__':
    ok=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestGate)).wasSuccessful()
    if ok:
        paths=[HERE/n for n in ('gate_fixture.py','gate_fixture.json','test_gate_head.py','gate_head.py')]+[f.PRIOR,f.PRIOR.parent/'a_head.py',a.PRIOR,a.PRIOR.parent/'tree_head.py']
        (HERE/'verification.json').write_text(json.dumps(dict(status='PASS',checks=REPORT,sha256={str(p.relative_to(HERE.parents[1])):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    raise SystemExit(not ok)
