"""Independent delayed-tree and sharp single-hour-completion checks."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import unittest
import numpy as np
import tree_fixture as f

HERE=Path(__file__).resolve().parent
REPORT={}
def close(a,b,eps=3e-10):np.testing.assert_allclose(a,b,rtol=0,atol=eps)
def eq(a,b):assert a==b,(a,b)

def rank(got,e):
    eq(f.canonical(got['incumbent_tree']),e['S']);eq(f.canonical(got['winner_tree']),e['T'])
    eq(got['strict'],e['action'] is not None);eq(got['edit'],e['action']);eq(f.canonical(got['parent_tree']),e['parent'])
    close(got['incumbent_loss'],e['ls']);close(got['winner_loss'],e['lt'])
    for k,field in (('candidate_count','count'),('eligible_splits','eligible'),('ineligible_splits','ineligible'),('distinct_partitions','partitions')):
        eq(got[k],e[field])


def check(mode,d,rows,preds=(0,1,2)):
    from tree_head import JointTreeHead
    o=f.Oracle(mode,preds);h=JointTreeHead(3,mode,d,f.W,allowed_predicates=preds)
    samples=[];issued=[]
    for op,t,terminal in f.clock(len(rows),d):
        q,x,y=rows[t]
        if op=='issue':
            q0,x0=q.copy(),x.copy();v=o.issue(t,q,x);p=h.issue(t,q0,x0)
            eq(p.block_id,t)
            eq(f.canonical(p.tree),None if mode=='bank' else v['tree'])
            if mode=='bank' and t>=f.W:close(p.bank_weights,v['weights'],3e-13)
            close(p.probabilities,v['p'],2e-14)
            if mode!='bank':close(p.probabilities[:,[0,3]],q[:,[0,3]],0.)
            eq(f.canonical(p.nominee_tree),v['new']);eq(f.canonical(p.shadow_tree),v['T'])
            eq(p.shadow_index,v['idx']);eq(p.pending_review_block,v['pending'])
            if v['T'] is not None:
                close(p.shadow_probabilities,v['sh'],2e-14)
                eq(f.canonical(p.parent_tree),o.pending['parent'])
                if p.parent_tree is not None:
                    pp=f.forecasts(q,f.choose(o.pending['parent'],x));close(p.parent_probabilities,pp,2e-14)
            else:assert p.shadow_probabilities is None
            if v['rank'] is None:assert p.ranking is None
            else:rank(p.ranking,v['rank'])
            if t==f.W and mode not in ('bank','base'):
                c=h.commission_receipt;eq(f.canonical(c['tree']),o.start);eq(f.canonical(c['root_tree']),o.root)
                eq(list(c['arrived_warm_block_ids']),list(range(t-d+1)));eq(list(c['pending_warm_block_ids']),list(range(t-d+1,t)))
                rank(c['root_ranking'],o.root_rank)
                for a,b in zip(c['warm_rankings'],o.warm_ranks,strict=True):rank(a,b)
            issued.append((p,p.probabilities.copy()));q0[:]=.25;x0[:]=0
            if t in (f.W,8,14,len(rows)-1):
                samples.append(dict(t=t,tree=v['tree'],nominee=v['new'],p=v['p'][0].tolist()))
        else:
            stage,e=o.release(t,y,terminal);rec=h.release(t,y,terminal=terminal)
            eq(rec['complete_count'],int(np.isin(y,(0,1)).all(axis=1).sum()))
            eq(rec['discordant_count'],int((np.isin(y,(0,1)).all(axis=1)&(y[:,0]!=y[:,1])).sum()))
            if stage is None:assert rec['progress'] is None
            else:
                g=rec['progress'];eq((g['origin'],g['shadow_index'],g['used'],g['discarded']),(stage['origin'],stage['idx'],stage['used'],not stage['used']))
                if stage['used']:
                    close(g['gain'],stage['gain']);close(g['cumulative_gain'],stage['cg'])
                else:assert g['gain'] is None
            if e is None:assert rec['review'] is None
            else:
                rr=rec['review']
                for k,k2 in (('origin','origin'),('block_id','t'),('reason','reason'),('qualified','qualified'),('installed','installed'),
                             ('terminal','tail'),('effective_issue_id','effective'),('edit','action'),('cumulative_complete','complete'),('cumulative_discordant','discord')):
                    eq(rr[k],e[k2])
                eq(list(rr['issued_issue_ids']),e['sent']);eq(list(rr['discarded_issue_ids']),e['discard'])
                close(rr['cumulative_gain'],e['gain'])
                if e['parent'] is not None:close(rr['split_gain_over_parent'],e['pg'])
            if mode in f.GATED:
                service=[v for v in o.service if v['t']==t]
                vals=[v for v in rec['split_service'] if v['source'] not in ('warm','warm_split')]
                for a,b in zip(vals,service,strict=True):close(a['gain_over_parent'],b['gain'])
    assert all(np.array_equal(p.probabilities,old) for p,old in issued)
    return o,dict(root=o.root,initial=o.start,sample=samples,events=o.events)

class Tests(unittest.TestCase):
    def test_full_native_trajectory(self):
        checks=Counter();docs=json.loads((HERE/'tree_fixture.json').read_text());rows=f.data()
        for d in (2,1):
            for m in f.MODES:
                o,doc=check(m,d,rows,(0,) if m=='named' else (0,1,2))
                eq(json.loads(json.dumps(doc)),docs[str(d)][m])
                if m in ('conditional','marginal'):
                    eq({e['action'] for e in o.events if e['installed']},{'split','merge','refit'})
                    assert any(e['discard'] for e in o.events) if d==2 else True
                checks.update(e['action'] for e in o.events if e['installed'])
                checks['fresh_stages']+=len(o.progress);checks['parent_confirmations']+=sum(e['parent'] is not None for e in o.events)
        REPORT['trajectories']=dict(checks)
    def test_zero_support_terminal_and_ties(self):
        rows=f.data('empty');missing=check('conditional',2,rows)[0]
        assert any(e['reason']=='horizon' and not e['complete'] for e in missing.events)
        for d in (2,1):
            o,_=f.run('conditional',d,f.data())
            end=next(e['t']+1 for e in o.events if e['qualified'])
            cut,_=check('conditional',d,f.data()[:end])
            assert any(e['qualified'] and e['tail'] and not e['installed'] for e in cut.events)
        q=np.tile([.25,.25,.25,.25],(4,1));x=np.array([[0,0,0],[0,0,0],[1,1,0],[1,1,0]])
        # Equal predicates cannot earn extra permissions, and concordant-only
        # right children cannot be split by either ranking objective.
        for m in ('conditional','marginal'):
            o=f.Oracle(m);y=np.array([[1,0],[1,0],[0,0],[1,1]])
            table=f.Table(q,x,y,np.ones(4),m=='marginal')
            e=o.edit(table);eq(e['eligible'],0);eq(e['count'],11)
            table=f.Table(q,x,np.array([[0,1],[0,1],[1,0],[1,0]]),np.ones(4),m=='marginal')
            e=o.edit(table);eq(e['T'][1],0);eq(e['eligible'],2);eq(e['partitions'],1)
            o.tree=(1,0,f.ZERO,f.ZERO)
            flat=f.Table(q,x,np.full((4,2),np.nan),np.ones(4),m=='marginal')
            eq(o.edit(flat)['T'],o.tree)
        REPORT['terminal_upper_clocks']=[2,1]
    def test_sharp_pair_completions_and_objective(self):
        q=np.array([[.1,.2,.05,.65],[.15,.52,.28,.05],[.2,.27,.49,.04],[.25,.25,.25,.25]])
        e=f.assignments(q,15,2);b=f.assignments(q,15,2,obj='busy')
        eq(e,[(1,0),(2,1)]);assert set(e)!=set(b)
        joint=np.array([[0,np.nan],[np.nan,1],[np.nan,np.nan],[1,0]])
        left={0:0,1:1,2:0,3:0};right={0:1,1:0,2:1}
        ans=f.completion_bounds(joint,left,right)
        # One opposite direction is suppressed by the known zero; the shared
        # fully missing hour can contribute only -1, 0 or +1.
        eq(ans,(-1,3))
        REPORT['joint_completion_hit_difference']=ans
        # Full-grid log losses are differences for the SAME binary pair completion.
        r=q.copy();p0=f.forecasts(q,np.array([0,10,8,3]));vals=[]
        from itertools import product
        allowed=[[(a,b) for a,b in product((0,1),repeat=2)
                   if all(v not in (0.,1.) or v==g for v,g in zip(pair,(a,b)))] for pair in joint]
        def scores(rows):
            states=rows[:,0]+2*rows[:,1]
            j=np.log(r[np.arange(len(r)),states])-np.log(p0[np.arange(len(r)),states])
            return np.stack((j,f.score(p0,rows)-f.score(r,rows),f.score(p0,rows,True)-f.score(r,rows,True)),axis=1)
        for y in product(*allowed):vals.append(scores(np.array(y)).sum(axis=0))
        low=[];high=[]
        for i,row in enumerate(allowed):
            allv=[scores(np.broadcast_to(state,(len(joint),2)))[i] for state in row]
            low.append(np.min(allv,axis=0));high.append(np.max(allv,axis=0))
        close(np.min(vals,axis=0),np.sum(low,axis=0));close(np.max(vals,axis=0),np.sum(high,axis=0))
        REPORT['joint_conditional_marginal_loss_completion_ranges']=np.stack((np.min(vals,axis=0),np.max(vals,axis=0))).tolist()

if __name__=='__main__':
    ok=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful()
    if ok:
        files=('tree_head.py','tree_fixture.py','test_tree_head.py','tree_fixture.json')
        (HERE/'verification.json').write_text(json.dumps(dict(passed=True,checks=REPORT,sha256={v:hashlib.sha256((HERE/v).read_bytes()).hexdigest() for v in files}),indent=2)+'\n')
    raise SystemExit(not ok)
