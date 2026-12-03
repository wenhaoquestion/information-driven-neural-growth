"""Check the portable oracle against the wrapper and the warm-start structural proposal."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import unittest
import numpy as np
import budget_fixture as f

HERE = Path(__file__).resolve().parent
REPORT = {}
def near(a, b, tol=3e-12):
    np.testing.assert_allclose(a,b,atol=tol,rtol=0)

def state(i,c,s):
    if s is None:assert i is None and c is None
    else:assert i == s[0];near(c,s[1],1.8e-12)

class Tests(unittest.TestCase):
    def test_enumeration(self):
        from protection_head import WrapperHead
        doc = json.loads((HERE/'budget_fixture.json').read_text())
        assert doc == json.loads(json.dumps(f.fixture()))
        counts = Counter()
        for d in (2,1):
            for mode in f.WRAPPERS:
                oracle = f.Auditor(mode,d,f.M)
                native = WrapperHead(mode,d,f.WARM,f.M)
                for ev,(op,t,tail) in zip(doc['clocks'][str(d)][mode],f.old.schedule(len(f.PANELS),d),strict=True):
                    r,p,y = f.PANELS[t];before = oracle.cash;held = oracle.held()
                    if op == 'issue':
                        rr,pp = np.array(r), np.array(p)
                        x,m,row = oracle.issue(t,r,p)
                        panel = native.issue(t,rr,pp)
                        rr[:] = .567;pp[:] = .678
                        near(panel.probabilities,m);near(panel.exposure,x)
                        assert not panel.probabilities.flags.writeable
                        rec = panel.receipt
                        if mode in f.BUDGETS:
                            near(panel.row_reserves,row);near(rec['reservation'],row.sum())
                            near(rec['capacity'],(before-held)/2)
                            native_gain = np.column_stack((np.log1p((np.asarray(r)-panel.probabilities)/(1-np.asarray(r))),np.log1p((panel.probabilities-np.asarray(r))/r)))
                            adverse = -native_gain.min(axis=1)
                            assert np.all(adverse <= panel.row_reserves+2e-15)
                    else:
                        actual,missing,pess = oracle.release(t,y)
                        rec = native.release(t,y,terminal=tail)
                        assert rec['terminal'] == tail and rec['valid_count'] == sum(i is not None for i in y)
                        if mode in f.BUDGETS:
                            near(rec['realized_gain'],actual);near(rec['missing_charge'],missing);near(rec['pessimistic_gain'],pess)
                            near(rec['capital_delta'],min(0.,pess) if mode=='no_reinvest' else pess)
                    if mode in f.BUDGETS:
                        for k,v in dict(capital_before=before,capital_after=oracle.cash,outstanding_before=held,outstanding_after=oracle.held(),
                                        free_before=before-held,free_after=oracle.cash-oracle.held()).items():near(rec[k],v)
                        assert oracle.cash >= oracle.held()-1e-12
                    worst,n = oracle.enumerate_prefix();near(ev['worst_completion_gain'],worst)
                    counts['issue_release_prefixes'] += 1
                    counts['binary_completions_examined'] += n
                    if mode in f.BUDGETS:assert worst >= -oracle.B-1e-12
                assert not oracle.open
        REPORT['explicit_enumeration'] = dict(counts)
    def test_boundaries(self):
        from protection_head import WrapperHead
        values = {}
        r,p = np.array([.25]),np.array([.625])
        # d=1/2 exactly, W(1)=log(2), with an exact full-price endpoint.
        for key,budget in (('zero',0.),('tiny',2**-42),('full_equality',2*math.log(2)),('full',3.),('partial',.125)):
            h = WrapperHead('protected',1,0,1,budget=budget)
            panel = h.issue(0,r,p)
            x = panel.exposure
            if key=='zero':assert x==0
            elif key in ('full','full_equality'):assert x==1
            else:
                cap = budget/2
                # This exact dyadic example has no grouping error.
                price = lambda v:-math.log1p(-v/2)
                assert price(x)<=cap and price(np.nextafter(x,1.))>=cap,(x,cap)
                near(x,-2*math.expm1(-cap),max(1e-28,3*np.spacing(x)))
                if key=='tiny':assert 0<x<1e-10
            values[key]=x
            h.release(0,[None],terminal=True)
        h = WrapperHead('protected',1,0,1,budget=0.)
        s=h.issue(0,r,r);assert s.exposure==1 and not s.row_reserves.any()
        REPORT['boundary_exposures']=values
    def test_growth(self):
        from protection_head import GrowthPair
        rows=f.old.data()
        results={}
        for d in (2,1):
            native=GrowthPair(4,d,f.old.W,allowed_pairs=f.old.PAIRS,allowed_triples=f.old.TRIS)
            ref=f.old.Oracle('warm_fitted');candidate=f.WarmOracle('fitted_h8');n_diff=0;first=None
            for op,t,tail in f.old.schedule(len(rows),d):
                q,z,y=rows[t]
                if op=='issue':
                    qr,zz=q.copy(),z.copy();issued=native.issue(t,qr,zz)
                    for model,out in ((ref,issued.reference),(candidate,issued.proposal)):
                        expect=model.issue(t,q,z)
                        state(out.incumbent_id,out.incumbent_coef,expect['S']);state(out.nominee_id,out.nominee_coef,expect['opened'])
                        state(out.shadow_id,out.shadow_coef,expect['T']);assert out.anchor_id==model.aid
                        assert out.review_origin==expect['origin'] and out.shadow_index==expect['k']
                        near(out.probabilities,expect['p'],1e-12)
                        if expect['shadow'] is not None:near(out.shadow_probabilities,expect['shadow'],1e-12)
                        else:assert out.shadow_probabilities is None
                        rank=model.scans[-1] if model.scans and model.scans[-1]['t']==t else None
                        assert (out.ranking is None)==(rank is None)
                        if rank:
                            near(out.ranking['incumbent_loss'],rank['loss'],1e-9);near(out.ranking['winner_loss'],rank['best'],1e-9)
                            state(out.ranking['winner_id'],out.ranking['winner_coef'],rank['T'])
                    qr[:]=.654;zz[:]=-1
                    if t==f.old.W:assert ref.S==candidate.S and ref.S!=(0,0)
                    if ref.S!=candidate.S:
                        n_diff+=1
                        if first is None:first=t
                else:
                    ref.release(t,y,tail)
                    prog,event=candidate.release(t,y,tail)
                    rr=native.release(t,y,terminal=tail)['proposal']
                    assert (prog is None)==(rr['progress'] is None) and (event is None)==(rr['review'] is None)
                    if prog:
                        s=rr['progress'];assert (s['used'],s['discarded'],s['origin'])==(prog['used'],prog['discarded'],prog['origin'])
                        if prog['used']:
                            near(s['gain'],prog['g'],1e-8);near(s['cumulative_gain'],prog['cg'],1e-8)
                        else:assert s['gain'] is None
                    if event:
                        e=rr['review']
                        assert (e['reason'],e['qualified'],e['installed'],e['effective_issue_id'])==(event['reason'],event['qualified'],event['installed'],event['effective'])
                        assert e['issued_issue_ids']==event['shadow_issues'] and e['discarded_issue_ids']==event['discarded']
            reasons=Counter(e['reason'] for e in candidate.events)
            assert first and reasons['upper'] and reasons['lower']
            if d==2:assert any(z['discarded'] for z in candidate.steps)
            results[str(d)]=dict(fixed_state=ref.S,first_divergence=first,divergent_issues=n_diff,reviews=dict(reasons))
        REPORT['warm_start_h8']=results

if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
    ok=unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()
    if ok:
        sources=[HERE/name for name in ('protection_head.py','budget_fixture.py','budget_fixture.json','test_budget_head.py')]
        sources.extend((f.OLD,f.OLD.parent/'amplitude_head.py'))
        report=dict(passed=True,sha256={str(p.relative_to(HERE.parents[1])):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},checks=REPORT)
        (HERE/'verification.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    raise SystemExit(not ok)
