"""Direct compatible-set likelihood, crossed gate and complete-telemetry legacy checks."""
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest
import numpy as np
import meter_fixture as f
o19=f.old;HERE=f.HERE;REPORT={}
def close(a,b,tol=3e-10):np.testing.assert_allclose(a,b,rtol=0,atol=tol)
def eq(a,b):assert a==b,(a,b)
def tree(v):return o19.canonical(v)
def rank(r,e):
    eq(tree(r['incumbent_tree']),e['S']);eq(tree(r['winner_tree']),e['T']);eq(tree(r['parent_tree']),e['parent'])
    eq(r['strict'],e['action'] is not None);eq(r['edit'],e['action'])
    for k,b in [('candidate_count','count'),('eligible_splits','eligible'),('ineligible_splits','ineligible'),('distinct_partitions','partitions')]:eq(r[k],e[b])
    close(r['incumbent_loss'],e['ls']);close(r['winner_loss'],e['lt'])

def test_path(m,d,rows,complete=False):
    from meter_head import MeterTreeHead
    h=MeterTreeHead(3,m,d,o19.W);o=f.Oracle(m);old=None
    if complete:
        from tree_head import JointTreeHead
        old=JointTreeHead(3,f.mapped[m],d,o19.W)
    samples=[];issued=[];npar=0
    for op,t,terminal in o19.clock(len(rows),d):
        q,x,y=rows[t]
        if op=='issue':
            a,b=q.copy(),x.copy();p=h.issue(t,a,b);v=o.issue(t,q,x)
            eq(tree(p.tree),None if m in f.BANK else v['tree']);close(p.probabilities,v['p'],2e-14)
            eq(tree(p.nominee_tree),v['new']);eq(tree(p.shadow_tree),v['T']);eq(p.shadow_index,v['idx']);eq(p.pending_review_block,v['pending'])
            if p.ranking is None:assert v['rank'] is None
            else:rank(p.ranking,v['rank'])
            if p.bank_weights is not None:close(p.bank_weights,v['weights'],3e-13)
            if v['sh'] is not None:
                close(p.shadow_probabilities,v['sh'],2e-14);eq(tree(p.parent_tree),o.pending['parent'])
                if p.parent_tree is not None:
                    close(p.parent_probabilities,o19.forecasts(q,o19.choose(o.pending['parent'],x)),2e-14);npar+=1
            if t==o19.W and m not in ('base',*f.BANK):
                c=h.commission_receipt;eq(tree(c['root_tree']),o.root);eq(tree(c['tree']),o.start)
                rank(c['root_ranking'],o.root_rank)
                for rr,er in zip(c['warm_rankings'],o.warm_ranks,strict=True):rank(rr,er)
            if old:
                pp=old.issue(t,q,x);close(pp.probabilities,p.probabilities,3e-14)
                eq(tree(pp.tree),tree(p.tree));eq(tree(pp.nominee_tree),tree(p.nominee_tree));eq(tree(pp.shadow_tree),tree(p.shadow_tree))
                if pp.bank_weights is not None:close(pp.bank_weights,p.bank_weights,2e-13)
            if t in (o19.W,9,18,len(rows)-1):samples.append(dict(t=t,tree=v['tree'],new=v['new'],p=v['p'][0].tolist()))
            issued.append((p,p.probabilities.copy()));a[:]=.25;b[:]=0
        else:
            prev=o.queue[t]
            stage,event=o.release(t,y,terminal);r=h.release(t,y.copy(),terminal=terminal)
            for k,v in f.census(y).items():eq(r[k],v)
            norm=np.where(np.isin(y,(0,1)),y,-1).astype('i1')
            eq(r['feedback_sha256'],hashlib.sha256(norm.tobytes()).hexdigest())
            valid=np.isin(y,(0,1));raw=f.raw(prev[2],y);ss=r['served_scores']
            close(ss['complete_loss'],f.losses(prev[2],y,False).sum());close(ss['observed_loss'],raw.sum())
            close(ss['single_loss'],raw[valid.sum(axis=1)==1].sum());close(ss['complete_joint_loss'],raw[valid.all(axis=1)].sum())
            eq(r['reading_zero_count'],int((y==0).sum()));eq(r['reading_one_count'],int((y==1).sum()))
            if old:
                rr=old.release(t,y.copy(),terminal=terminal)
                eq(rr['review'] is None,r['review'] is None)
                if rr['review']:
                    for k in ('origin','reason','qualified','installed','effective_issue_id'):eq(rr['review'][k],r['review'][k])
            eq(stage is None,r['progress'] is None);eq(event is None,r['review'] is None)
            if stage:
                pr=r['progress'];eq(pr['used'],stage['used']);eq(pr['discarded'],not stage['used'])
                if stage['used']:
                    close(pr['incumbent_loss'],stage['incumbent']);close(pr['nominee_loss'],stage['nominee'])
                    close(pr['gain'],stage['gain']);close(pr['cumulative_gain'],stage['cg'])
                    close(pr['incumbent_observed_loss'],stage['observed_incumbent']);close(pr['nominee_observed_loss'],stage['observed_nominee'])
                    if prev[4] is not None:close(pr['parent_loss'],f.losses(prev[4],y,m in f.GATE_O).sum())
                else:assert pr['gain'] is None
            if event:
                e=r['review']
                for k,b in [('origin','origin'),('block_id','t'),('reason','reason'),('installed','installed'),('qualified','qualified'),
                            ('effective_issue_id','effective'),('terminal','tail'),('edit','action')]:eq(e[k],event[b])
                eq(list(e['issued_issue_ids']),event['sent']);eq(list(e['discarded_issue_ids']),event['discard']);close(e['cumulative_gain'],event['gain'])
                if event['parent'] is not None:close(e['split_gain_over_parent'],event['pg'])
    assert all(np.array_equal(p.probabilities,original) for p,original in issued)
    return o,dict(samples=samples,root=o.root,initial=o.start,events=o.events),npar

class Tests(unittest.TestCase):
    def test_full_paths(self):
        doc=json.loads((HERE/'meter_fixture.json').read_text());counts=Counter()
        for d in (2,1):
            signature={}
            for m in f.MODES:
                o,v,npcheck=test_path(m,d,f.data())
                eq(json.loads(json.dumps(v)),doc[str(d)][m]);counts['parent_forecasts']+=npcheck
                counts['authoritative_stages']+=sum(p['used'] for p in o.progress);counts['discarded_stages']+=sum(not p['used'] for p in o.progress)
                for e in o.events:
                    if e['installed']:counts[e['action']]+=1
                signature[m]=[(e['origin'],e['T'],e['reason']) for e in o.events]
                test_path(m,d,f.data('complete'),True);counts['full_telemetry_legacy_trajectories']+=1
            assert len({str(signature[m]) for m in ('cc','co','oc','oo')})==4
            # A final positive evaluation after the last issue cannot change service.
            for m in ('cc','oo'):
                original=f.run(m,d,f.data())[0]
                stop=next(e['t']+1 for e in original.events if e['qualified'])
                o,_,_=test_path(m,d,f.data()[:stop])
                assert any(e['qualified'] and e['tail'] and not e['installed'] for e in o.events)
        REPORT['paths']=counts
    def test_singleton_scores_and_support(self):
        p=np.tile((.16,.50,.23,.11),(9,1));yy=np.array([[0,0],[1,0],[0,1],[1,1],[0,-1],[1,-1],[-1,0],[np.nan,1],[np.nan,-1]])
        close(np.exp(-f.raw(p,yy)),[.16,.50,.23,.11,.39,.61,.66,.34,1.],1e-15)
        x=np.array([[0,0],[0,0],[0,0],[0,0],[1,1],[1,1],[1,1],[1,1],[1,1]])
        tab=f.Table(p,x,yy,np.ones(len(p)),True);o=f.Oracle('oo',(0,1),2)
        a=o.edit(tab);eq(a['eligible'],0);eq(a['ineligible'],2);eq(a['count'],11)
        yy[4]=[0,1];a=o.edit(f.Table(p,x,yy,np.ones(len(p)),True));eq(a['eligible'],2);eq(a['partitions'],1)
        REPORT['single_north_zero_nll']=float(-np.log(.39));REPORT['single_south_zero_nll']=float(-np.log(.66))
        REPORT['fully_missing_row_nll']=0.

if __name__=='__main__':
    ok=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful()
    if ok:
        files=[HERE/n for n in ('meter_fixture.py','meter_fixture.json','test_meter_head.py','meter_head.py')]+[f.PRIOR,f.PRIOR.parent/'tree_head.py']
        report=dict(status='PASS',sha256={str(p.relative_to(HERE.parents[1])):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},checks=REPORT)
        (HERE/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
    raise SystemExit(not ok)
