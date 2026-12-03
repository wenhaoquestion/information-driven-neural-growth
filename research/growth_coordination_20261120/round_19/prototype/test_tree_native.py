"""Native contractual boundaries and explicit four-state arithmetic, separate from the trajectory oracle."""
import hashlib
import json
from pathlib import Path
import unittest

import numpy as np
from tree_head import JointTreeHead, MODES, OFFSETS, ZERO, predict

HERE=Path(__file__).resolve().parent
REPORT={}


class Native(unittest.TestCase):
    def test_false_true_orientation_and_joint_gains(self):
        rng=np.random.default_rng(701999)
        q=rng.dirichlet([.8,1.3,2.1,.6],size=160)
        x=rng.integers(0,2,(len(q),3));y=rng.integers(0,2,(len(q),2))
        tree=(1,1,(0,3),(1,0,(0,10),(0,0)))
        k=np.where(x[:,1],np.where(x[:,0],0,10),3)
        logit=np.log(q[:,1]/q[:,2]);s=1/(1+np.exp(-(logit+np.asarray(OFFSETS)[k])))
        p=predict(tree,q,x);np.testing.assert_array_equal(q[:,[0,3]],p[:,[0,3]])
        np.testing.assert_allclose(p[:,1],s*(q[:,1]+q[:,2]),rtol=1e-13,atol=2e-16)
        np.testing.assert_array_equal(predict(ZERO,q,x),q)
        state=y[:,0]+2*y[:,1];rows=np.arange(len(q));d=(state==1)|(state==2)
        gj=np.log(p[rows,state]/q[rows,state]).sum()
        gc=np.log(p[rows[d],state[d]]/(p[d,1]+p[d,2])).sum()-np.log(q[rows[d],state[d]]/(q[d,1]+q[d,2])).sum()
        self.assertLess(abs(gj-gc),5e-13)
        with self.assertRaises(ValueError):p[0,1]=0.
        REPORT['direct_joint']=dict(rows=len(q),discordant=int(d.sum()),joint_gain=float(gj),conditional_gain=float(gc))

    def test_support_aliases_and_chronology(self):
        q=np.tile([.3,.2,.2,.3],(8,1));x=np.array([[0,0],[0,0],[1,1],[1,1],[1,0],[0,1],[1,0],[0,1]],bool)
        y=np.array([[1,0],[1,0],[0,1],[0,1],[1,1],[0,0],[1,1],[0,0]])
        counts={}
        for mode,scoreparts in [('conditional',1),('marginal',2)]:
            h=JointTreeHead(2,mode,2,2)
            out=h.issue(0,q,x);h.issue(1,q,x)
            with self.assertRaises(ValueError):h.issue(2,q,x)
            with self.assertRaises(ValueError):h.release(0,np.ones((3,2)))
            h.release(0,y);v=h.issue(2,q,x);e=v.ranking
            self.assertEqual(h.commission_receipt['arrived_warm_block_ids'],[0]);self.assertEqual(h.commission_receipt['pending_warm_block_ids'],[1])
            self.assertEqual((e['candidate_count'],e['eligible_splits'],e['distinct_partitions'],e['distinct_score_partitions']),(253,2,1,scoreparts))
            self.assertEqual((v.shadow_index,v.review_origin,v.tree),(1,2,ZERO));self.assertEqual(v.parent_tree,ZERO)
            h.release(1,np.full_like(y,-1));later=h.issue(3,q,x)
            h.release(2,y,terminal=True);h.release(3,y,terminal=True)
            with self.assertRaises(ValueError):h.issue(4,q,x)
            w=h.accounting();self.assertEqual(w['pending_blocks'],[]);self.assertTrue(w['terminal'])
            self.assertEqual(len(w['history_block_ids']),4);self.assertEqual(w['scored']['used_shadow_panels']+w['scored']['discarded_shadow_panels'],2)
            self.assertFalse(out.probabilities.flags.writeable);self.assertFalse(later.probabilities.flags.writeable)
            counts[mode]=[e['candidate_count'],e['distinct_partitions'],e['distinct_score_partitions']]
        REPORT['eligible_score_partitions']=counts

    def test_bank_expansion_and_empty_panel(self):
        q=np.array([[.15,.25,.35,.25],[.2,.45,.05,.3],[.1,.32,.4,.18],[.14,.25,.28,.33],[.2,.2,.2,.4]])
        features=np.array([[1,1],[1,0],[0,1],[1,0],[0,0]],bool)
        labels=np.array([[1,0],[0,1],[0,0],[1,1],[np.nan,0]])
        h=JointTreeHead(2,'bank',1,4);losses=[];mx=0.
        for i in range(10):
            qi=q if i!=4 else q[:0];xi=features if i!=4 else features[:0]
            if i:
                yo=labels if i-1!=4 else labels[:0];h.release(i-1,yo)
                n=len(yo);valid=(yo[:,0]!=yo[:,1])&np.isfinite(yo).all(axis=1)
                cells=np.stack([predict(tr,q[:n],features[:n]) for tr in h.bank_entries])
                s=cells[:,:,1]/(cells[:,:,1]+cells[:,:,2]);losses.append(-np.log(np.where(yo[None,:,0]==1,s,1.-s)[:,valid]).sum(axis=1))
            panel=h.issue(i,qi,xi)
            if i>=4:
                lg=-sum(losses[-4:]);lg[1:]-=np.log(len(lg)-1);ww=np.exp(lg-lg.max());ww/=ww.sum()
                np.testing.assert_allclose(panel.bank_weights,ww,atol=1e-15,rtol=3e-14)
                pp=np.einsum('a,anh->nh',ww,np.stack([predict(tr,qi,xi) for tr in h.bank_entries]));mx=max(mx,float(abs(pp-panel.probabilities).max(initial=0)))
        h.release(9,labels,terminal=True);self.assertLess(mx,1e-14)
        w=h.accounting();self.assertEqual((w['bank_entries'],w['bank_raw_stump_options'],w['bank_stump_duplicates']),(231,242,11))
        self.assertEqual(w['bank_score_vector_bytes'],4*231*8)
        for mode in MODES:
            h=JointTreeHead(0,mode,2,0,allowed_predicates=[])
            for t in range(2):
                panel=h.issue(t,np.empty((0,4)),np.empty((0,0)))
                self.assertEqual(panel.probabilities.shape,(0,4))
            for t in range(2):h.release(t,np.empty((0,2)),terminal=True)
            self.assertFalse(h.accounting()['pending_blocks'])
        REPORT['dense_bank']=dict(unique_stumps=231,raw=242,duplicates=11,history_bytes=w['bank_score_vector_bytes'],max_abs_p_error=mx)
        REPORT['empty_width_zero']=len(MODES)


if __name__=='__main__':
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Native))
    if not tests.wasSuccessful():raise SystemExit(1)
    sha=lambda p:hashlib.sha256((HERE/p).read_bytes()).hexdigest()
    receipt=dict(status='PASS',engine_sha256=sha('tree_head.py'),test_sha256=sha('test_tree_native.py'),checks=REPORT)
    (HERE/'native_verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
