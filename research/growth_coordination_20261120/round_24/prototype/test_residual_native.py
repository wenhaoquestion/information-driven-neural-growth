"""Boundary, causality, exhaustive-fit and original-forecast checks on unregistered tapes."""
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import unittest

import numpy as np
import residual_head as h

HERE=Path(__file__).resolve().parent
REPORT={}


def counts_y(counts):
    return np.concatenate([(np.arange(64)<n).astype(np.int8) for n in counts])


def oracle(st,b,x):
    fs,ks=st
    k=np.full(len(b),ks[0],int) if not fs else np.asarray(ks)[sum(x[:,j].astype(int)*(2**(len(fs)-i-1)) for i,j in enumerate(fs))]
    ans=np.empty(len(b))
    for i,(v,o) in enumerate(zip(b,k)):
        if o==5:ans[i]=v
        else:
            odds=v*math.exp(h.OFFSETS[o]);ans[i]=max(np.nextafter(0.,1.),min(np.nextafter(1.,0.),odds/((1-v)+odds)))
    return ans


def direct_fit(fs,history):
    x=np.concatenate([t[1] for t in history]);b=np.concatenate([t[0] for t in history]);y=np.concatenate([t[2] for t in history])
    eligible=y>=0;x,b,y=x[eligible],b[eligible],y[eligible]
    keys=list(product((0,1),repeat=len(fs)));counts=[];states=[];loss=[]
    for combo in keys:
        mask=np.ones(len(y),bool)
        for j,bit in zip(fs,combo):mask&=x[:,j]==bit
        counts.append(int(mask.sum()));vals=[]
        for k,d in enumerate(h.OFFSETS):
            p=oracle(((),(k,)),b[mask],x[mask]);ll=-np.where(y[mask]==1,np.log(p),np.log1p(-p))
            vals.append((math.fsum(ll)+d*d/2,abs(d),d,k,ll))
        _,_,_,k,ll=min(vals,key=lambda v:v[:4]);states.append(k);loss.extend(ll)
    penalty=math.fsum(h.OFFSETS[k]**2/2 for k in states)
    return (fs,tuple(states)),counts,math.fsum(loss),penalty


class NativeResidualTests(unittest.TestCase):
    def test_four_stage_nested_vetoes_and_fallback(self):
        x=np.repeat(np.array([(0,0),(0,1),(1,0),(1,1)]),64,axis=0)
        b=np.full(256,.5);joint=np.tile((.2,.3,.3,.2),(256,1));paths=stages=waits=0
        cases=[((2,22,37,62),(10,10,54,54),'I',('ts0',)),((2,37,22,62),(10,54,10,54),'I',('ts1',)),
               ((16,28,55,60),(46,46,46,46),'R',('ti','tr','ts0','ts1')),((0,64,64,0),(0,64,64,0),'T',())]
        for delay in (1,2):
            for training,validation,chosen,veto in cases:
                gate=h.ResidualHead(2,'direct',delay,4);panels=[];ys=[];closed=None
                for t in range(4+3+delay+1):
                    if t>=delay:
                        i=t-delay;rr=gate.release(i,ys[i]);s=rr['progress']
                        if s:
                            stages+=1;self.assertEqual(s['shadow_index'],i-3)
                            for name,a in panels[i].role_a_probabilities.items():
                                pred=oracle(panels[i].role_states[name],b,x);np.testing.assert_allclose(a,pred,rtol=0,atol=2e-16)
                                direct=-np.where(ys[i]==1,np.log(a),np.log1p(-a)).sum()
                                self.assertAlmostEqual(s['role_losses'][name],direct,places=11)
                        if rr['review']:closed=rr['review']
                    p=gate.issue(t,b,x,joint=joint);panels.append(p);ys.append(counts_y(training if t<4 else validation))
                    if 4<=t<=7:self.assertEqual(set(p.role_states),{'I','T','R','S0','S1'})
                    if t==8 and delay==2:
                        self.assertEqual(set(p.role_states),{'I'});self.assertIsNone(p.shadow_index);self.assertEqual(p.pending_review_block,4);waits+=1
                self.assertIsNotNone(closed);self.assertEqual(closed['issued_issue_ids'],[4,5,6,7])
                self.assertEqual((closed['decision_role'],closed['vetoes'],closed['reason']),(chosen,veto,'four_releases'))
                self.assertEqual(closed['effective_issue_id'],7+delay if chosen!='I' else None)
                self.assertEqual(panels[-1].state,closed['role_states'][chosen]);self.assertIsNotNone(panels[-1].ranking)
                self.assertEqual(closed['cumulative_known_a'],1024);paths+=1
        REPORT['forward_reviews']=dict(original_paths=paths,original_shadow_stages=stages,delay_two_wait_panels=waits,
                                       dispositions=['T','R','I'],isolated_nested_vetoes=['ts0','ts1'])

    def test_lagged_history_cadence_and_all_modes(self):
        rng=np.random.default_rng(381254);n=48;W=5;tape=[]
        for t in range(19):
            b=rng.uniform(.08,.9,n);x=rng.integers(0,2,(n,3))
            y=x[:,0]^x[:,1] if t<9 else x[:,2]
            y=y.astype(np.int8);y[t%6::9]=-1
            q=rng.dirichlet([2,4,1,1],n);tape.append((b,x,y,q))
        openings=forecasts=checked=0;maxerr=0.
        for d in (1,2):
            for mode in h.MODES:
                r=h.ResidualHead(3,mode,d,W,allowed_predicates=[2,1,0]);pending={}
                for t,(bb,xx,y,q) in enumerate(tape):
                    if t>=d:
                        i=t-d;z=r.release(i,tape[i][2].copy());orig=pending[i][0]
                        val=-sum(np.log(orig[tape[i][2]==1]))-sum(np.log1p(-orig[tape[i][2]==0]))
                        self.assertAlmostEqual(z['served_scores']['a_loss'],val,places=11)
                    b=bb.copy();x=xx.copy();source=q.copy();p=r.issue(t,b,x,joint=source)
                    prediction=oracle(p.state,b,x);np.testing.assert_allclose(p.a_probabilities,prediction,atol=3e-16,rtol=2e-15)
                    for role,vec in p.role_a_probabilities.items():
                        joint=p.role_probabilities[role];np.testing.assert_allclose(joint[:,1]+joint[:,3],vec,atol=2.2e-16,rtol=1e-15)
                        for j,k in ((0,2),(1,3)):
                            np.testing.assert_allclose(joint[:,j]*q[:,k],joint[:,k]*q[:,j],atol=4e-17,rtol=2e-15)
                        self.assertFalse(vec.flags.writeable);self.assertFalse(joint.flags.writeable)
                    pending[t]=(p.a_probabilities.copy(),p.state);b[:]=.5;x[:]=0;source[:]=.25
                    if t<W or mode=='bank':
                        np.testing.assert_array_equal(p.a_probabilities,bb);self.assertIsNone(p.ranking)
                    opens=t>=W and (t-W)%(3+d)==0 and mode!='bank'
                    self.assertEqual(opens,p.ranking is not None)
                    if opens:
                        info=p.ranking;ids=list(range(max(0,t-d-3),t-d+1))
                        self.assertEqual(info['history_block_ids'],ids);history=[tape[i][:3] for i in ids]
                        self.assertEqual(info['known_a_count'],sum((yy>=0).sum() for _,_,yy in history))
                        for trial in [*info['candidates'],*([info['refit']] if info['refit'] else [])]:
                            fs=trial['features'];want,sizes,loss,pen=direct_fit(fs,history);self.assertEqual(list(trial['cell_counts']),sizes)
                            if trial in info['candidates']:self.assertEqual(trial['eligible'],min(sizes)>=8)
                            if trial['eligible']:
                                self.assertEqual(trial['state'],want)
                                maxerr=max(maxerr,abs(trial['data_loss']-loss),abs(trial['objective']-loss-pen))
                            else:self.assertIsNone(trial['objective'])
                            checked+=1
                        if mode.startswith('immediate'):
                            good=[v for v in info['candidates'] if v['eligible']]
                            expected=min(good,key=lambda v:(v['objective'],len(v['features']),v['features'])) if good else info['refit']
                            self.assertEqual(p.state,expected['state']);self.assertEqual(set(p.role_states),{'I'})
                        openings+=1
                    forecasts+=1
                for t in range(len(tape)-d,len(tape)):
                    r.release(t,tape[t][2],terminal=True)
                w=r.accounting();self.assertEqual(w['pending_payload_bytes'],0)
                self.assertEqual(w['scored']['review_stage_issues'],w['scored']['used_review_blocks'])
                self.assertEqual(w['peak_returned_forecast_array_bytes']>0,True)
        self.assertLess(maxerr,2e-12)
        REPORT['historical_ranking']=dict(mode_clock_paths=12,panel_forecasts=forecasts,opening_ledgers=openings,
                candidate_and_refit_checks=checked,max_abs_historical_objective_discrepancy=maxerr)

    def test_support_ties_and_zero_copy(self):
        for counts in ((7,8,8,9),(8,8,8,8)):
            x=np.repeat(np.array([[0,0],[0,1],[1,0],[1,1]]),counts,axis=0);b=np.full(len(x),.5)
            a=h.ResidualHead(2,'immediate_pair',1,1)
            a.issue(0,b,x);a.release(0,np.arange(len(x))%2);p=a.issue(1,b,x)
            e,=p.ranking['candidates'];self.assertEqual(e['eligible'],min(counts)>=8)
            self.assertEqual(len(p.state[0]),2 if min(counts)>=8 else 0)
        x=np.repeat(np.array(list(product((0,1),repeat=3))),16,axis=0);b=np.full(len(x),.5)
        a=h.ResidualHead(3,'direct',1,1);a.issue(0,b,x);a.release(0,np.arange(len(x))%2);p=a.issue(1,b,x)
        self.assertEqual(p.ranking['challenger_state'],((0,),(5,5)));self.assertEqual(len(set(v['objective'] for v in p.ranking['candidates'])),1)
        self.assertIs(p.role_a_probabilities['R'],p.a_probabilities);self.assertIs(p.role_a_probabilities['T'],p.a_probabilities)
        limit=float.fromhex('0x1.de174a0ed1c9cp-1');p0=-np.log(limit);p1=-np.log(h.predict_a(((),(6,)),[limit],np.empty((1,0)))[0])+.125**2/2
        self.assertEqual(p0,p1)
        a=h.ResidualHead(0,'global',1,1);a.issue(0,[limit],np.empty((1,0)));a.release(0,[1]);p=a.issue(1,[limit],np.empty((1,0)))
        self.assertEqual(p.ranking['refit_state'],h.ZERO)
        b=np.array([np.nextafter(0.,1.),np.nextafter(1.,0.),.125,.875])
        np.testing.assert_array_equal(h.predict_a(h.ZERO,b,np.empty((4,0))),b)
        for k in range(11):self.assertTrue(((0<h.predict_a(((),(k,)),b,np.empty((4,0))))&(h.predict_a(((),(k,)),b,np.empty((4,0)))<1)).all())
        RE=h.INCREMENT;wh=h.WHOLE;g={'ti':wh,'tr':RE,'ts0':RE,'ts1':RE,'ri':wh}
        self.assertEqual(h.disposition(g),('T',()))
        for key in ('ti','tr','ts0','ts1'):
            f=dict(g);f[key]=np.nextafter(g[key],0.)
            self.assertEqual(h.disposition(f),('R',(key,)))
        REPORT['thresholds']=dict(support_boundary=[7,8],exact_offset_tie_zero_vs_one_eighth=True,exact_topology_tie='stump 0',
                                  inclusive_gate_thresholds=['ti','tr','ts0','ts1','ri'],original_endpoints_interior=True)

    def test_terminal_missing_and_isolation(self):
        x=np.repeat(np.array([(0,0),(0,1),(1,0),(1,1)]),64,axis=0);b=np.full(256,.5);train=counts_y((0,64,64,0))
        for d,completed in product((1,2),(False,True)):
            head=h.ResidualHead(2,'direct',d,4);tape=[]
            end=8 if completed else 6
            for t in range(end):
                if t>=d:head.release(t-d,tape[t-d])
                head.issue(t,b,x);tape.append(np.column_stack((train,np.ones(256,int))))
            tail=[head.release(t,tape[t],terminal=True) for t in range(end-d,end)]
            ev=[v['review'] for v in tail if v['review']][0]
            self.assertEqual(ev['decision_role'],'T' if completed else 'censored')
            self.assertFalse(ev['installed']);self.assertIsNone(ev['effective_issue_id']);self.assertEqual(head.state,h.ZERO)
        for m in h.MODES:
            a=h.ResidualHead(0,m,2,0,allowed_predicates=[])
            for i in range(7):
                if i>=2:a.release(i-2,np.empty((0,2)))
                p=a.issue(i,np.empty(0),np.empty((0,0)));self.assertIsNone(p.probabilities)
            for i in (5,6):a.release(i,np.empty((0,2)),terminal=True)
            self.assertEqual(a.accounting()['pending_payload_bytes'],0)
        # A genuinely observed B alone changes neither training nor review A prices.
        twins=[h.ResidualHead(2,'direct',2,4) for _ in range(2)]
        for t in range(12):
            if t>=2:
                i=t-2;y=train if i<4 else np.full(len(b),-1)
                rs=[v.release(i,np.column_stack((y,np.full(len(b),bit)))) for v,bit in zip(twins,(0,1))]
                self.assertEqual(rs[0]['review'],rs[1]['review']);self.assertEqual(rs[0]['progress'],rs[1]['progress'])
                if rs[0]['review']:
                    self.assertEqual(rs[0]['review']['cumulative_known_a'],0);self.assertEqual(rs[0]['review']['decision_role'],'I')
            ps=[z.issue(t,b,x) for z in twins];np.testing.assert_array_equal(ps[0].a_probabilities,ps[1].a_probabilities)
        REPORT['terminal']=dict(two_clocks=True,complete_terminal_qualification_with_no_service=True,
                                 partial_terminal_censor=True,empty_input_modes=6,zero_evidence_from_B_only=True)


if __name__=='__main__':
    suite=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(NativeResidualTests))
    if not suite.wasSuccessful():raise SystemExit(1)
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    (HERE/'native_verification.json').write_text(json.dumps(dict(status='PASS',engine_sha256=sha(h.__file__),
          native_test_sha256=sha(__file__),checks=REPORT),indent=2)+'\n')
