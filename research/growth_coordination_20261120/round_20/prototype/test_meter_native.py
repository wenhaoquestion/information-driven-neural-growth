"""Check the sparse meter likelihood, exact inherited behavior and resource boundaries."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import unittest

import numpy as np
import meter_head as m

HERE=Path(__file__).resolve().parent
REPORT={}


def enumeration(p,y):
    states=np.array([[0,0],[1,0],[0,1],[1,1]])
    valid=(y>=0)&np.isfinite(y)
    ok=((~valid[:,None,:])|(y[:,None,:]==states[None,:,:])).all(axis=2)
    return float(-np.log((p*ok).sum(axis=1))[valid.any(axis=1)].sum())


def stream():
    rng=np.random.default_rng(771261);rows=[]
    for t in range(30):
        n=42; x=rng.integers(0,2,(n,3));norm=rng.uniform(.4,1.,(n,4));q=norm/norm.sum(axis=1)[:,None]
        y=rng.integers(0,2,(n,2))
        if t>=7:
            y[:30,0]=x[:30,1] if t<22 else x[:30,2]
            y[:30,1]=1-y[:30,0]
        rows.append((q,x,y))
    return rows


def play(h,rows,delay):
    panels=[];released=[]
    for t,(q,x,y) in enumerate(rows):
        if t>=delay:released.append(h.release(t-delay,rows[t-delay][2]))
        panels.append(h.issue(t,q,x))
    for t in range(len(rows)-delay,len(rows)):released.append(h.release(t,rows[t][2],terminal=True))
    return panels,released


class Native(unittest.TestCase):
    def test_complete_native_identity(self):
        rows=stream();models=windows=events=0
        for d in (1,2):
            trees={}
            for name,mode in m.NATIVE.items():
                native=m.MeterTreeHead(3,name,d,6);p,r=play(native,rows,d)
                if mode not in trees:
                    original=m.old.JointTreeHead(3,mode,d,6)
                    trees[mode]=play(original,rows,d)
                op,orr=trees[mode]
                for a,b,rr,ss in zip(p,op,r,orr,strict=True):
                    np.testing.assert_array_equal(a.probabilities,b.probabilities);self.assertEqual(a.tree,b.tree);self.assertEqual(a.nominee_tree,b.nominee_tree)
                    if a.bank_weights is not None:np.testing.assert_array_equal(a.bank_weights,b.bank_weights)
                    if a.ranking:
                        windows+=1
                        for key in ('candidate_count','winner_tree','winner_loss','incumbent_loss','parent_tree','parent_history_loss','strict','distinct_partitions'):
                            self.assertEqual(a.ranking[key],b.ranking[key])
                    for topic in ['progress','review','split_service']:
                        if topic=='split_service':
                            for lft,rgt in zip(rr[topic],ss[topic],strict=True):
                                for k,v in rgt.items():self.assertEqual(lft[k],v)
                        elif rr[topic] is not None:
                            for k,v in ss[topic].items():self.assertEqual(rr[topic][k],v)
                            events+=1
                        else:self.assertEqual(ss[topic],None)
                self.assertEqual(native.accounting()['pending_blocks'],[])
                models+=1
        REPORT['exact_complete']=dict(mode_clock_paths=models,rankings_bit_identical=windows,original_stage_or_review_dicts_matching=events)

    def test_every_observed_projection_and_bank(self):
        data=stream()[:12];masked=[];n=42
        # Include all bit/absence patterns, including no meters and true zeros.
        for t,(q,x,y) in enumerate(data):
            bits=y.astype(float);bits[np.arange(n)%4==1,1]=np.nan;bits[np.arange(n)%4==2,0]=-1;bits[np.arange(n)%4==3]=-1
            masked.append((q,x,bits))
        for name in ('bank_cc','bank_oo'):
            h=m.MeterTreeHead(3,name,2,3);panels,receipts=play(h,masked,2);catalog=h.bank_entries;prior=np.r_[.5,np.full(len(catalog)-1,.5/(len(catalog)-1))]
            scores=[];err=0.
            for t,((q,x,y),panel,release) in enumerate(zip(masked,panels,receipts,strict=True)):
                canonical=np.ascontiguousarray(np.where(np.isnan(y),-1,y),dtype=np.int8)
                self.assertEqual(hashlib.sha256(canonical).hexdigest(),release['feedback_sha256'])
                self.assertAlmostEqual(release['served_scores']['observed_loss'],enumeration(panel.probabilities,y),places=12)
                if t>=3:
                    stop=t-2+1;begin=max(0,stop-4);lg=np.log(prior)-np.stack(scores[begin:stop]).sum(axis=0);w=np.exp(lg-lg.max());w/=w.sum()
                    err=max(err,float(abs(w-panel.bank_weights).max()));np.testing.assert_allclose(w,panel.bank_weights,atol=3e-14,rtol=0)
                    dense=np.einsum('a,anh->nh',w,np.stack([m.predict(tr,q,x) for tr in catalog]))
                    np.testing.assert_allclose(dense,panel.probabilities,rtol=0,atol=3e-14)
                valid=np.isin(y,[0.,1.]).all(axis=1)
                scores.append(np.array([enumeration(p,y) if name=='bank_oo' else enumeration(p[valid],y[valid]) for p in (m.predict(tr,q,x) for tr in catalog)]))
            w=h.accounting();parts=Counter(w['warm'])+Counter(w['scored']);single=sum(rr['north_only_count']+rr['south_only_count'] for rr in receipts)
            self.assertEqual(parts['bank_dense_single_expert_rows'],single*len(catalog)*(name=='bank_oo'))
            self.assertEqual(parts['observed_bank_single_marginalizations'],single*11*(name=='bank_oo'))
            self.assertEqual(w['bank_score_vector_bytes'],4*len(catalog)*8)
            REPORT[name]=dict(full_stump_functions=len(catalog),single_rows=single,max_abs_original_posterior_error=err,
                              measured_zero_cells=parts['reading_zero_cells'],actual_single_grid_cells=parts['observed_bank_single_marginalizations'])

    def test_singletons_cannot_supply_child_support(self):
        q=np.tile([.15,.35,.35,.15],(20,1));x=np.repeat([0,1],10)[:,None]
        y=np.r_[np.tile([[1,0]],(10,1)),np.tile([[-1,1]],(10,1))]
        comp={};hist={}
        for mode in ['cc','co','oc','oo','immediate_oo']:
            h=m.MeterTreeHead(1,mode,1,2)
            for t in range(7):
                if t:h.release(t-1,y)
                p=h.issue(t,q,x)
                if t==2:
                    r=p.ranking
                    self.assertEqual(r['eligible_splits'],0);self.assertEqual(r['ineligible_split_candidates'],121)
                    self.assertEqual(r['score_rows'],20+20*int(mode in ('oc','oo','immediate_oo')));hist[mode]=r['score_rows']
                    self.assertEqual(r['south_only_rows'],20)
            h.release(6,y,terminal=True);comp[mode]=h.commission_receipt['root_tree']
        self.assertEqual(len(set(comp.values())),1)
        REPORT['support']=dict(blocked_candidates=121,root_tree=comp['oo'],rank_scoring_rows=hist)

    def test_empty_invalid_and_immutable_issue(self):
        y=np.empty((0,2));q=np.empty((0,4));x=np.empty((0,0))
        for name in m.MODES:
            h=m.MeterTreeHead(0,name,2,0,allowed_predicates=[])
            p=h.issue(0,q,x);h.issue(1,q,x)
            with self.assertRaises(ValueError):h.issue(2,q,x)
            with self.assertRaises(ValueError):h.release(0,np.array([[0.,0.]]))
            h.release(0,y,terminal=True);h.release(1,y,terminal=True)
            self.assertFalse(p.probabilities.flags.writeable);self.assertEqual(h.accounting()['pending_payload_bytes'],0)
        REPORT['empty_dimension_clock_paths']=len(m.MODES)


if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Native))
    if not result.wasSuccessful():raise SystemExit(1)
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    (HERE/'native_verification.json').write_text(json.dumps(dict(status='PASS',engine_sha256=sha(HERE/'meter_head.py'),native_test_sha256=sha(Path(__file__)),
        inherited_source_sha256=sha(Path(m.old.__file__)),checks=REPORT),indent=2)+'\n')
