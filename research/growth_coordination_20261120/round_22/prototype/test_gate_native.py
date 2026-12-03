"""Original forecast, prospective boundary, service and memory contracts."""
import hashlib
import json
import math
from pathlib import Path
import unittest

import numpy as np
import gate_head as h

HERE = Path(__file__).resolve().parent
CHECKS = {}


def labels(nlow, ones_low, ones_high, n=128):
    y = np.zeros((n, 2), dtype=np.int8)
    y[:, 1] = -1
    y[:ones_low, 0] = y[nlow:nlow + ones_high, 0] = 1
    return y


def predict_direct(tree, m, x):
    if tree[0] == 0:
        odds = m/(1-m) * np.exp(h.OFFSETS[tree[1]])
        return odds/(1+odds)
    return np.where(x[:,tree[1]], predict_direct(tree[3],m,x), predict_direct(tree[2],m,x))


def nll(prob, y):
    known = y[:,0] >= 0
    return -float(np.log(np.where(y[known,0],prob[known],1-prob[known])).sum())


class NativeTests(unittest.TestCase):
    def test_original_control_equivalence(self):
        rng = np.random.default_rng(168515)
        tape = []
        for t in range(29):
            x = rng.integers(0,2,(37,2)); q = rng.dirichlet([1,2,3,4],37); m = rng.uniform(.1,.8,37)
            y = np.column_stack((x[:,t//11%2],x[:,0])); y[t%4::5,0] = -1; y[::3,1] = -1
            tape.append((q,x,m,y))
        paths = stages = comparisons = 0
        for mode in ('base','warm_root','warm_tree','topology','immediate','original','root','bank'):
            for delay in (1,2):
                ref = h.previous.ATreeHead(2,'a_support' if mode=='original' else mode,delay,4)
                head = h.GateHead(2,mode,delay,4)
                def release(i,term):
                    a,b = [g.release(i,tape[i][3],terminal=term) for g in (ref,head)]
                    self.assertEqual(a['served_scores'],b['served_scores'])
                    for field in ('progress','review'):
                        aa,bb = a[field], b[field]
                        self.assertEqual(aa is None, bb is None)
                        if aa:
                            for key in ('cumulative_gain','parent_loss','panels_used','installed','effective_issue_id','reason'):
                                if key in aa:self.assertEqual(aa[key],bb[key])
                for t,(q,x,m,y) in enumerate(tape):
                    if t>=delay:release(t-delay,False)
                    a,b = [g.issue(t,q,x,m=m) for g in (ref,head)]
                    for attr in ('tree','shadow_tree','parent_tree','ranking'):self.assertEqual(getattr(a,attr),getattr(b,attr))
                    for attr in ('probabilities','a_probabilities','shadow_probabilities','shadow_a_probabilities',
                                 'parent_probabilities','parent_a_probabilities','bank_weights'):
                        np.testing.assert_array_equal(getattr(a,attr),getattr(b,attr))
                    stages += int(b.shadow_tree is not None)
                    for rec in b.service_comparisons:
                        comparisons += 1
                        for name in ('incumbent','parent','nominee'):
                            vec = predict_direct(rec[name+'_tree'],m,x)
                            np.testing.assert_allclose(vec,rec[name+'_a_probabilities'],rtol=2e-15,atol=2e-16)
                            np.testing.assert_allclose(rec[name+'_probabilities'][:,[1,3]].sum(axis=1),vec,rtol=2e-15,atol=2e-16)
                        self.assertEqual(rec['served_tree'],b.tree)
                for t in range(len(tape)-delay,len(tape)):release(t,True)
                self.assertEqual(head.accounting()['pending_payload_bytes'],0)
                paths += 1
        self.assertGreater(comparisons,0)
        CHECKS['original_controls'] = dict(mode_clock_paths=paths,bit_identical_served_issues=paths*len(tape),
                                           shadow_issues=stages,matched_next_panel_comparisons=comparisons)

    def test_threshold_equalities(self):
        A,B = math.log(20),math.log(10)
        below = lambda v:np.nextafter(v,-np.inf)
        cases = [(A,B,A-B,('T','T','T','T')), (A,below(B),A-below(B),('T','I','T','I')),
                 (below(A),0,A,('P','P','I','I')), (0,0,below(A),('I',)*4),
                 (A,0,A,('T','P','T','I')), (A,A,0,('T',)*4)]
        for a,b,c,expected in cases:self.assertEqual(tuple(h.split_dispositions(a,b,c).values()),expected)
        self.assertEqual(h._close(-A,A,1,2,False,1),'lower')
        self.assertIsNone(h._close(np.nextafter(-A,0),A,1,2,False,1))
        self.assertEqual(h._close(A,A,4,2,True,4),'upper')
        self.assertEqual(h._close(0,A,4,0,True,4),'horizon')
        CHECKS['exact_thresholds'] = dict(disposition_rows=len(cases),clock_cases=4)

    def test_original_trial_and_first_service(self):
        x = np.repeat([0,1],64).reshape(-1,1)
        q = np.tile([.19,.12,.38,.31],(128,1)); m=np.full(128,.5); hist=labels(64,33,60)
        # Actual labels and frozen probability issues determine all gains.
        cases = [('structural',20,64,'upper','TTTT',1),
                 ('parent_vs_split',38,46,'upper','TPTI',1),
                 ('parent_on_lower',45,39,'lower','PPII',1),
                 ('parent_at_horizon',38,43,'horizon','PPII',4),
                 ('rejected',0,0,'lower','IIII',1),
                 ('b_only',-1,-1,'horizon','IIII',4)]
        coverage={}; nstage=next_services=discarded=0; maxerr=0.
        for name,l,r,reason,roles,count in cases:
            y=labels(64,max(l,0),max(r,0))
            if l<0:y[:,0]=-1;y[:,1]=x[:,0]
            for mode,chosen in zip(h.MATCHED,roles):
                for d in (1,2):
                    for terminal_close in (False,True):
                        head = h.GateHead(1,mode,d,0)
                        panels={}; total=np.zeros(3); released={}; closed=False
                        def settle(t,terminal):
                            nonlocal nstage,closed,maxerr,discarded
                            yy=hist if t<d else y
                            rec=head.release(t,yy,terminal=terminal)
                            released[t]=rec; p=panels[t]; s=rec['progress']
                            if p.review_origin==d:
                                if s['discarded']:
                                    discarded+=1;self.assertIsNone(s['gain_ti'])
                                else:
                                    ps=[p.a_probabilities,p.parent_a_probabilities,p.shadow_a_probabilities]
                                    ll=np.array([nll(v,yy) for v in ps])
                                    np.testing.assert_allclose(ll,[s['incumbent_loss'],s['parent_loss'],s['nominee_loss']],atol=4e-13,rtol=0)
                                    total[:]+=ll;nstage+=1
                            v=rec['review']
                            if v and v['origin']==d:
                                self.assertEqual((v['reason'],v['panels_used'],v['decision_role']),(reason,count,chosen))
                                self.assertEqual(tuple(v['dispositions'][k] for k in h.MATCHED),tuple(roles))
                                self.assertEqual(v['installed_role'],chosen if not terminal and chosen!='I' else None)
                                a,b,c=total
                                err=max(abs(i-j) for i,j in zip((v['gain_ti'],v['gain_tp'],v['gain_pi']),(a-c,b-c,a-b)))
                                maxerr=max(err,maxerr); self.assertLess(err,9e-13)
                                self.assertAlmostEqual(v['gain_ti'],v['gain_tp']+v['gain_pi'],places=11)
                                self.assertEqual(v['terminal'],terminal_close)
                                closed=True
                                self.assertEqual(v['post_tree'],head.tree)
                            return rec

                        # The final authoritative feedback arrives at issue 2d+c-1.
                        first_service=2*d+count-1
                        end=first_service if terminal_close else first_service+1
                        different_m=np.linspace(.18,.88,128)
                        for t in range(end):
                            if t>=d:settle(t-d,False)
                            mm=different_m if t==first_service else m
                            p=head.issue(t,q,x,m=mm);panels[t]=p
                            if t==first_service:
                                c,=p.service_comparisons;next_services+=1
                                self.assertEqual((c['origin'],c['decision_role'],c['served_tree']),(d,chosen,p.tree))
                                for prefix in ('incumbent','parent','nominee'):
                                    scalar=c[prefix+'_a_probabilities'];joint=c[prefix+'_probabilities']
                                    oracle=predict_direct(c[prefix+'_tree'],mm,x)
                                    np.testing.assert_allclose(scalar,oracle,atol=2e-16,rtol=3e-15)
                                    np.testing.assert_allclose(joint[:,[1,3]].sum(axis=1),oracle,atol=2e-16,rtol=3e-15)
                                    self.assertFalse(scalar.flags.writeable);self.assertFalse(joint.flags.writeable)
                                actual={'T':'nominee','P':'parent','I':'incumbent'}[chosen]
                                np.testing.assert_array_equal(c[actual+'_a_probabilities'],p.a_probabilities)
                        for t in range(end-d,end):
                            rec=settle(t,True)
                            for j in rec['split_service']:
                                self.assertEqual(j['gain_ti'],j['incumbent_loss']-j['nominee_loss'])
                        self.assertTrue(closed)
                        acc=head.accounting()
                        self.assertEqual(acc['pending_payload_bytes'],0)
                        self.assertEqual(acc['pending_blocks'],[])
                        coverage[name]=coverage.get(name,0)+1
        CHECKS['original_trial'] = dict(trace_counts=coverage,original_stages_priced=nstage,matched_first_services=next_services,
                                        discarded_original_shadows=discarded,max_abs_accumulated_loss_error=maxerr)

    def test_identical_functions_and_administrative_censor(self):
        q=np.full((128,4),.25);rows=0
        for delay in (1,2):
            for mode in h.MATCHED:
                for target in ('parent_incumbent','parent_nominee','censor'):
                    nx=64 if target!='parent_nominee' else 18
                    x=(np.arange(128)>=nx).astype(int).reshape(-1,1)
                    y=labels(nx,10,54) if target=='parent_incumbent' else labels(nx,1,108) if target=='parent_nominee' else labels(nx,33,60)
                    head=h.GateHead(1,mode,delay,0); origin=delay
                    for t in range(delay+1):
                        if t==delay:head.release(0,y)
                        xx=np.ones_like(x) if target=='parent_nominee' and t==delay else x
                        p=head.issue(t,q,xx)
                    self.assertEqual(p.ranking['edit'],'split')
                    if target=='parent_incumbent':
                        self.assertEqual(p.tree,p.parent_tree);self.assertIs(p.a_probabilities,p.parent_a_probabilities)
                    if target=='parent_nominee':
                        self.assertNotEqual(p.shadow_tree,p.parent_tree)
                        np.testing.assert_array_equal(p.shadow_a_probabilities,p.parent_a_probabilities)
                    for t in range(1,delay):head.release(t,y,terminal=True)
                    observed=np.full((128,2),-1) if target=='censor' else np.column_stack((y[:,0] if target=='parent_incumbent' else np.ones(128),np.full(128,-1)))
                    rec=head.release(origin,observed,terminal=True);v=rec['review']
                    self.assertIsNone(v['installed_role']);self.assertIsNone(v['effective_issue_id'])
                    if target=='parent_incumbent':
                        self.assertEqual(v['gain_ti'],v['gain_tp']);self.assertEqual(v['gain_pi'],0.)
                        self.assertEqual(v['dispositions']['guarded'],v['dispositions']['unguarded'])
                    elif target=='parent_nominee':
                        self.assertEqual(v['gain_tp'],0.);self.assertEqual(v['dispositions']['guarded'],'P')
                    else:
                        self.assertEqual(v['reason'],'terminal_censored')
                        self.assertEqual(v['decision_role'],'censored');self.assertIsNone(v['decision_tree'])
                        self.assertEqual(set(v['dispositions'].values()),{'censored'})
                    rows+=1
        CHECKS['alias_and_censor'] = dict(terminal_paths=rows,checks=['P identical to I','T equals P on all issued rows','administrative before four'])


if __name__=='__main__':
    out=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(NativeTests))
    if not out.wasSuccessful():raise SystemExit(1)
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    payload=dict(status='PASS',engine_sha256=digest(h.__file__),test_sha256=digest(__file__),
                 dependency_sha256={'a_head.py':digest(h.previous.__file__),'tree_head.py':digest(h.old.__file__)},checks=CHECKS)
    (HERE/'native_verification.json').write_text(json.dumps(payload,indent=2)+'\n')
