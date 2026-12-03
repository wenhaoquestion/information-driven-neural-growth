"""Check frozen tree choices, original A rates, conditional lift and prospective support/evidence."""
from collections import Counter
import hashlib
import json
import unittest
import numpy as np
import a_fixture as f
HERE=f.HERE;old=f.old;REPORT={}
def close(a,b,tol=3e-10):np.testing.assert_allclose(a,b,rtol=0,atol=tol)
def eq(a,b):assert a==b,(a,b)
def check_rank(rec,e):
    for k,v in [('incumbent_tree','S'),('winner_tree','T'),('parent_tree','parent')]:eq(old.canonical(rec[k]),e[v])
    for k,v in [('edit','action'),('candidate_count','count'),('eligible_splits','eligible'),('ineligible_splits','ineligible'),('distinct_partitions','partitions')]:eq(rec[k],e[v])
    close(rec['incumbent_loss'],e['ls']);close(rec['winner_loss'],e['lt'])

def check(m,d,rows):
    from a_head import ATreeHead
    h=ATreeHead(3,m,d,old.W);o=f.Oracle(m);sp=[];npa=0;pp=[]
    for op,t,terminal in old.clock(len(rows),d):
        q,a,x,y=rows[t]
        if op=='issue':
            aa,qq,xx=a.copy(),q.copy(),x.copy();p=h.issue(t,qq,xx,m=aa);v=o.issue(t,q,a,x)
            forecast_tol=3e-13 if m=='bank' else 2e-14
            close(p.a_probabilities,v['a'],forecast_tol);close(p.probabilities,v['p'],forecast_tol);eq(old.canonical(p.tree),None if m=='bank' else v['tree'])
            p_b_if_a=p.probabilities[:,3]/(p.probabilities[:,1]+p.probabilities[:,3])
            p_b_if_quiet=p.probabilities[:,2]/(p.probabilities[:,0]+p.probabilities[:,2])
            close(p_b_if_a,q[:,3]/(q[:,1]+q[:,3]),2e-15);close(p_b_if_quiet,q[:,2]/(q[:,0]+q[:,2]),2e-15)
            if v['weights'] is not None:close(p.bank_weights,v['weights'],6e-13)
            if v['rank'] is None:assert p.ranking is None
            else:check_rank(p.ranking,v['rank'])
            if t==old.W and m not in ('base','bank'):
                c=h.commission_receipt;eq(old.canonical(c['root_tree']),o.root);eq(old.canonical(c['tree']),o.start)
                check_rank(c['root_ranking'],o.root_rank)
                for actual,er in zip(c['warm_rankings'],o.warm_ranks,strict=True):check_rank(actual,er)
            for key,s in [('nominee_tree',v['new']),('shadow_tree',v['T'])]:eq(old.canonical(getattr(p,key)),s)
            eq(p.shadow_index,v['idx']);eq(p.pending_review_block,v['pending'])
            if v['sh'] is not None:
                close(p.shadow_a_probabilities,v['sh'],2e-14);close(p.shadow_probabilities,v['sh_joint'],2e-14)
                if v['parent_a'] is not None:
                    npa+=1;close(p.parent_a_probabilities,v['parent_a'],2e-14);close(p.parent_probabilities,f.lift(q,v['parent_a']),2e-14)
            if t in (old.W,old.W+4,old.W+5,old.W+17,len(rows)-1):sp.append(dict(t=t,tree=v['tree'],a=float(v['a'][0]),joint=v['p'][0].tolist(),nominee=v['new']))
            pp.append((p,p.a_probabilities.copy()));aa[:]=.341;qq[:]=.25;xx[:]=0
        else:
            prev=o.queue[t];stage,event=o.release(t,y,terminal);r=h.release(t,y,terminal=terminal)
            valid=np.isin(y,(0,1));complete=valid.all(axis=1);alpha=prev[3]
            eq(r['known_a_count'],int(valid[:,0].sum()));eq(r['a_zero_count'],int((y[:,0]==0).sum()))
            eq(r['b_only_count'],int((~valid[:,0]&valid[:,1]).sum()));eq(r['neither_count'],int((~valid.any(axis=1)).sum()))
            loss=f.loss(alpha,y);scores=r['served_scores']
            for k,val in [('a_loss',loss.sum()),('a_zero_loss',loss[y[:,0]==0].sum()),('a_one_loss',loss[y[:,0]==1].sum()),('complete_a_loss',loss[complete].sum())]:close(scores[k],val)
            eq(stage is None,r['progress'] is None);eq(event is None,r['review'] is None)
            if stage:
                st=r['progress'];eq(st['used'],stage['used']);eq(st['discarded'],not stage['used'])
                if stage['used']:
                    close(st['gain'],stage['gain']);close(st['cumulative_gain'],stage['cg']);eq(st['cumulative_known_a'],stage['info'])
                    if not valid[:,0].any():eq(st['gain'],0.)
                else:assert st['gain'] is None
            if event:
                e=r['review'];close(e['cumulative_gain'],event['gain'])
                for k,k2 in [('reason','reason'),('origin','origin'),('installed','installed'),('qualified','qualified'),('effective_issue_id','effective'),('cumulative_known_a','info'),('edit','action')]:eq(e[k],event[k2])
                eq(list(e['issued_issue_ids']),event['sent']);eq(list(e['discarded_issue_ids']),event['discard'])
                if event['parent'] is not None:close(e['split_gain_over_parent'],event['pg'])
    assert all(np.array_equal(p.a_probabilities,ref) for p,ref in pp)
    return o,dict(initial=o.start,root=o.root,samples=sp,events=o.events),npa

class Tests(unittest.TestCase):
    def test_all(self):
        doc=json.loads((HERE/'a_fixture.json').read_text());count=Counter()
        for d in (2,1):
            for m in f.MODES:
                o,r,n=check(m,d,f.data());eq(json.loads(json.dumps(r)),doc[str(d)][m])
                count['parent_forecasts']+=n;count['used']+=sum(z['used'] for z in o.progress)
                count['discarded']+=sum(not z['used'] for z in o.progress)
                for e in o.events:
                    if e['installed']:count[e['action']]+=1
        REPORT['trajectories']=count
    def test_outage_edges(self):
        from a_head import ATreeHead
        for d in (2,1):
            rr=f.data('recovery');cut=old.W+3+d;back=old.W+16+d
            for t in (cut-1,cut,back-1,back):
                lo=t-d-3;xs=np.concatenate([z[2] for z in rr[lo:t-d+1]]);ys=np.concatenate([z[3] for z in rr[lo:t-d+1]])
                ms=np.concatenate([z[1] for z in rr[lo:t-d+1]])
                e=f.Oracle('legacy').edit(f.Table(ms,xs,ys,np.ones(len(ms)),True))
                assert (e['eligible']>0)==(t==cut-1 or t==back),(t,d,e)
                # Preserve the exact same pre-issue history but prevent prior nominations.
                head=ATreeHead(3,'legacy',d,t)
                for op,b,term in old.clock(t+1,d):
                    q,a,x,y=rr[b]
                    if op=='issue':
                        p=head.issue(b,q,x,m=a)
                        if b==t:
                            eq(p.ranking['eligible_legacy_splits'],e['eligible']);assert p.ranking['eligible_a_splits']>0
                    else:head.release(b,y,terminal=term)
            full=f.run('a_support',d,rr)[0];ending=next(e['t']+1 for e in full.events if e['qualified'])
            tail,_,_=check('a_support',d,rr[:ending]);assert any(e['qualified'] and not e['installed'] and e['tail'] for e in tail.events)
        REPORT['no_legacy_warm_support_from_issue']={str(d):old.W+d+3 for d in (1,2)}
        REPORT['recovered_support_on_issue']={str(d):old.W+16+d for d in (1,2)}
    def test_direct_tie_and_missing(self):
        from a_head import ATreeHead
        q=np.array([[.16,.50,.23,.11],[.21,.24,.3,.25]]);a=np.array([.375,.375]);x=np.array([[0],[1]])
        h=ATreeHead(1,'base',1,1);p=h.issue(0,q,x,m=a)
        assert p.a_probabilities.tobytes()==a.tobytes();close(p.probabilities,f.lift(q,a),2e-15)
        data=np.array([[0,-1],[-1,1]])
        rr=h.release(0,data,terminal=True);eq(rr['a_zero_count'],1);eq(rr['known_a_count'],1)
        close(rr['served_scores']['a_loss'],-np.log(.625),1e-15)
        hh=ATreeHead(1,'base',1,1);assert np.array_equal(hh.issue(0,q,x).probabilities,q)
        REPORT['single_measured_zero_nll']=float(-np.log(.625))
        REPORT['b_only_evidence_nats']=0.
if __name__=='__main__':
    ok=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful()
    if ok:
        paths=[HERE/n for n in ('a_fixture.py','a_fixture.json','test_a_head.py','a_head.py')]+[f.PRIOR,f.PRIOR.parent/'tree_head.py']
        (HERE/'verification.json').write_text(json.dumps(dict(status='PASS',checks=REPORT,sha256={str(p.relative_to(HERE.parents[1])):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    raise SystemExit(not ok)
