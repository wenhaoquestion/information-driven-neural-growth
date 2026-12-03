"""Contract checks for the direct A probability, four-state lift and outage controls."""
from pathlib import Path
import hashlib
import json
import unittest

import numpy as np
import a_head as h

HERE=Path(__file__).resolve().parent
REPORT={}


def loss(p,y):
    active=y>=0
    return float(-np.log(np.where(y[active]==1,p[active],1-p[active])).sum())


class AHeadTests(unittest.TestCase):
    def test_lift_and_complete_identity(self):
        rng=np.random.default_rng(173199);q=rng.dirichlet([.6,1.2,.8,1.1],size=257)
        m=rng.uniform(.03,.96,len(q));x=rng.integers(0,2,(len(q),3));ya=rng.integers(0,2,len(q));yb=rng.integers(0,2,len(q))
        np.testing.assert_array_equal(h.lift_joint(q,q[:,1]+q[:,3]),q)
        max_gain=0.;max_cond=0.
        for k,b in enumerate(h.OFFSETS):
            a=h.predict_a((0,k),m,x);p=h.predict((0,k),q,x,m=m)
            oracle=1/(1+np.exp(-(np.log(m)-np.log1p(-m)+b)))
            np.testing.assert_allclose(a,oracle,atol=2e-16,rtol=2e-15)
            np.testing.assert_allclose(p.sum(axis=1),1,atol=5e-16,rtol=0)
            np.testing.assert_allclose(p[:,1]+p[:,3],a,atol=3e-16,rtol=0)
            for low,high in ((0,2),(1,3)):
                old=q[:,high]/(q[:,low]+q[:,high]);new=p[:,high]/(p[:,low]+p[:,high]);max_cond=max(max_cond,float(np.max(abs(new-old))))
            base=h.lift_joint(q,m);state=ya+2*yb;rows=np.arange(len(q))
            joint=np.log(p[rows,state]/base[rows,state]).sum();max_gain=max(max_gain,abs(joint-(loss(m,ya)-loss(a,ya))))
        self.assertLess(max_gain,3e-12);self.assertLess(max_cond,4e-16)
        REPORT['four_state']=dict(rows=len(q),offsets=11,max_abs_B_conditional_difference=max_cond,max_abs_gain_identity_error=max_gain)

    def test_meter_B_cannot_move_an_A_path(self):
        rng=np.random.default_rng(520143);rows=[]
        for t in range(32):
            x=rng.integers(0,2,(48,3));m=rng.choice([.35,.6,.48],48)
            y=rng.integers(0,2,(48,2));y[:,0]=x[:,t//15%3]
            y[::5,0]=-1
            # Every meter B and its auxiliary conditional changes between the replicas.
            v=y.copy();v[:,1]=-1
            q1=rng.dirichlet([1,2,3,4],size=48);q2=rng.dirichlet([3,1,5,2],size=48)
            rows.append((q1,q2,m,x,y,v))
        paths=stages=diff_joint=0
        for mode in (v for v in h.MODES if v!='legacy'):
            for delay in (1,2):
                heads=[h.ATreeHead(3,mode,delay,5) for _ in range(2)]
                def release(i,terminal):
                    q1,q2,m,x,y,v=rows[i]
                    a,b=[a.release(i,yy,terminal=terminal) for a,yy in zip(heads,(y,v))]
                    self.assertEqual(a['served_scores']['a_loss'],b['served_scores']['a_loss'])
                    for name in ('progress','review'):
                        aa,bb=a[name],b[name]
                        self.assertEqual(aa is None,bb is None)
                        if aa:
                            for k in ('cumulative_gain','parent_loss','panels_used','cumulative_known_a'):self.assertEqual(aa[k],bb[k])
                for t,(q1,q2,m,x,y,v) in enumerate(rows):
                    if t>=delay:release(t-delay,False)
                    a,b=[a.issue(t,qq,x,m=m) for a,qq in zip(heads,(q1,q2))]
                    np.testing.assert_array_equal(a.a_probabilities,b.a_probabilities);self.assertEqual(a.tree,b.tree);self.assertEqual(a.shadow_tree,b.shadow_tree)
                    if a.shadow_tree:
                        stages+=1;np.testing.assert_array_equal(a.shadow_a_probabilities,b.shadow_a_probabilities)
                    if a.bank_weights is not None:np.testing.assert_array_equal(a.bank_weights,b.bank_weights)
                    diff_joint+=int(not np.array_equal(a.probabilities,b.probabilities))
                for t in range(len(rows)-delay,len(rows)):release(t,True)
                paths+=1
        self.assertGreater(stages,0);self.assertEqual(diff_joint,paths*len(rows))
        REPORT['b_invariance']=dict(paired_mode_clock_paths=paths,identical_original_direct_A_panels=paths*len(rows),
                                     genuinely_different_joint_panels=diff_joint,identical_shadow_A_panels=stages)

    def test_no_A_information_consumes_authority(self):
        q=np.full((48,4),.25);x=np.tile([[0],[1]],(24,1))
        warm=np.tile([[0,1],[1,0],[1,0],[0,1]],(12,1))
        target=np.column_stack((x[:,0],np.full(48,-1)));b_only=np.column_stack((np.full(48,-1),x[:,0]))
        for d in (1,2):
            a=h.ATreeHead(1,'a_support',d,4);l=h.ATreeHead(1,'legacy',d,4);ys=[];opening=None;ended=False;closed_probes=0
            for t in range(20):
                if t>=d:
                    i=t-d;ra=a.release(i,ys[i]);rl=l.release(i,ys[i])
                    if opening is not None and ra['progress'] and ra['progress']['origin']==opening:
                        self.assertEqual(ra['progress']['known_a_count'],0);self.assertEqual(ra['progress']['gain'],0.)
                    if ra['review'] and ra['review']['origin']==opening:
                        self.assertEqual((ra['review']['reason'],ra['review']['panels_used'],ra['review']['installed']),('horizon',4,False));ended=True
                p=a.issue(t,q,x);s=l.issue(t,q,x)
                if opening is None and p.nominee_tree and p.ranking['edit']=='split':opening=t
                ys.append(warm if t<4 else target if opening is None else b_only)
                if t>=4+d+3 and s.ranking:
                    self.assertEqual(s.ranking['eligible_legacy_splits'],0);closed_probes+=1
            for t in range(20-d,20):a.release(t,ys[t],terminal=True);l.release(t,ys[t],terminal=True)
            self.assertTrue(ended);self.assertGreater(closed_probes,0)
        REPORT['B_only_stages']=dict(clocks=[1,2],known_A=0,gain=0,expiry_used_panels=4)

    def test_bank_and_original_arrays(self):
        rng=np.random.default_rng(412300);n=29
        a=h.ATreeHead(2,'bank',2,4);history=[];scores=[];maxerr=0.
        for t in range(15):
            x=rng.integers(0,2,(n,2));q=rng.dirichlet([1,2,2,1],size=n);m=rng.uniform(.2,.8,n);y=rng.integers(0,2,(n,2));y[::3,0]=-1
            if t>=2:a.release(t-2,history[t-2])
            p=a.issue(t,q,x,m=m);ps=np.stack([h.predict_a(tr,m,x) for tr in a.bank_entries])
            scores.append(np.array([loss(z,y[:,0]) for z in ps]));history.append(y)
            if t>=4:
                hold=slice(max(0,t-5),t-1);lg=-np.stack(scores[hold]).sum(axis=0);lg[1:]-=np.log(len(lg)-1.)
                w=np.exp(lg-lg.max());w/=w.sum()
                np.testing.assert_allclose(w,p.bank_weights,rtol=0,atol=1e-14)
                maxerr=max(maxerr,float(np.max(abs(w@ps-p.a_probabilities))))
                np.testing.assert_allclose(p.probabilities,h.lift_joint(q,w@ps),atol=3e-15,rtol=0)
            self.assertFalse(p.a_probabilities.flags.writeable);q[:]=.25;x[:]=0;m[:]=.5
        for t in (13,14):a.release(t,history[t],terminal=True)
        self.assertLess(maxerr,2e-15)
        self.assertEqual(a.accounting()['bank_score_vector_bytes'],4*231*8)
        for mode in h.MODES:
            z=h.ATreeHead(0,mode,2,0,allowed_predicates=[]);q=np.empty((0,4));x=np.empty((0,0))
            z.issue(0,q,x);z.issue(1,q,x);z.release(0,np.empty((0,2)),terminal=True);z.release(1,np.empty((0,2)),terminal=True)
            self.assertEqual(z.accounting()['pending_payload_bytes'],0)
        REPORT['enumerated_bank']=dict(experts=231,standalone_issues=15,max_abs_A_error=maxerr);REPORT['zero_width_empty_modes']=len(h.MODES)


if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(AHeadTests))
    if not result.wasSuccessful():raise SystemExit(1)
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    (HERE/'native_verification.json').write_text(json.dumps(dict(status='PASS',engine_sha256=sha(HERE/'a_head.py'),test_sha256=sha(Path(__file__)),
        dependency_sha256=sha(Path(h.old.__file__)),checks=REPORT),indent=2)+'\n')
