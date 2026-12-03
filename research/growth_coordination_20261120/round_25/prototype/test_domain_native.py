"""Native boundary receipts on fixed unregistered feature/feedback streams."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import unittest

import numpy as np
import domain_head as h

HERE = Path(__file__).resolve().parent
RESULTS = {}


def cube(width):
    return np.asarray(list(itertools.product((0, 1), repeat=width)), dtype='u1')


def warm_open(domain, x, y, mode='direct', band=(), allowed=None):
    a = h.DomainHead(x.shape[1], mode, 1, 1, domain=domain, band_pairs=band, allowed_predicates=allowed)
    b = np.full(len(x), .5)
    a.issue(0, b, x)
    a.release(0, y)
    return a, a.issue(1, b, x)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Boundary(unittest.TestCase):
    def test_certified_support_ties_and_duplicate_partitions(self):
        # The first and third axes are copies. The final axis is independent.
        dom = np.asarray([(a,b,a,c) for a,b in ((0,0),(1,0),(1,1)) for c in (0,1)], dtype='u1')
        x = np.repeat(dom, 16, axis=0)
        y = np.tile([0,1], len(x)//2)
        head, p = warm_open(dom, x, y, 'immediate_pair')
        c = {r['features']:r for r in p.ranking['candidates']}
        self.assertEqual(p.state, ((0,1),(5,5,5,5)))
        self.assertEqual(c[0,1]['objective'], c[0,3]['objective'])
        self.assertEqual(c[0,1]['reachable_cells'], (0,2,3))
        self.assertEqual(c[0,1]['partition_id'], c[1,2]['partition_id'])
        self.assertEqual(c[0,2]['ineligible_reason'], 'reachable_arity')
        self.assertEqual(c[0,2]['reachable_leaves'], 2)
        self.assertEqual(p.ranking['eligible_candidates'], 5)
        self.assertEqual(p.ranking['eligible_distinct_partitions'], 3)
        self.assertEqual(p.ranking['comparison']['four_cell_state'][0], (0,3))
        self.assertEqual(head.accounting()['scored']['duplicate_eligible_raw_fits'], 2)
        for known, ok in ((7,False),(8,True)):
            x2 = np.repeat(np.array([[0,0],[1,0],[1,1]], dtype='u1'), [8,8,9], axis=0)
            y2 = np.concatenate([np.zeros(8),np.ones(8),np.zeros(known),np.full(9-known,-1)])
            h1, panel = warm_open(np.unique(x2, axis=0), x2, y2, 'immediate_pair')
            rec, = panel.ranking['candidates']
            self.assertEqual(rec['eligible'], ok)
            self.assertEqual(rec['cell_counts'], (8,0,8,known))
            if ok:
                self.assertEqual(rec['nonneutral_leaves'], 3)
                self.assertEqual(rec['state'][1], (0,5,10,0))
                self.assertEqual(rec['penalty'], 3 * 1.5**2 / 2)
                self.assertEqual(h1.accounting()['scored']['penalty_terms'], 3)
                self.assertEqual(h1.accounting()['scored']['scored_leaf_offset_options'], 33)
            for full in (None, cube(2)):
                _, p4 = warm_open(full, x2, y2, 'immediate_pair')
                self.assertFalse(p4.ranking['candidates'][0]['eligible'])
                self.assertEqual(p4.ranking['candidates'][0]['reachable_cells'], (0,1,2,3))
        no_band, bp = warm_open(cube(2), x2, y2, 'immediate_band', ((0,1),))
        self.assertEqual(bp.state[0], ())
        self.assertEqual(bp.ranking['candidates'][0]['ineligible_reason'], 'reachable_arity')
        self.assertEqual(no_band.accounting()['scored']['immediate_global_fallbacks'], 1)
        RESULTS['certified_fit'] = dict(three_and_four_cell_equal_loss=True, exact_preference='three cells then lex',
                                        duplicate_eligible_raw_fits=2, support_boundary=[7,8],
                                        zero_sentinel=5, nonneutral_reachable=3, penalized_leaves=3,
                                        four_cell_declared_but_unseen_rejected=True, band_four_cells_rejected=True)

    def test_full_vector_validation_is_atomic(self):
        # All binary pairs are physically possible. Only an even-parity triple is valid.
        domain = cube(3)
        domain = domain[domain.sum(axis=1)%2 == 0]
        a = h.DomainHead(3, 'direct', 1, 1, domain=domain, allowed_predicates=[0,1])
        source = domain.copy()
        frozen = h.DomainHead(3, 'direct', 1, 1, domain=source[::-1], allowed_predicates=[1,0])
        source[:] = 1
        self.assertEqual(a.domain_sha256, frozen.domain_sha256)
        self.assertEqual(a.catalog, frozen.catalog)
        self.assertRaises(ValueError, a.domain.setflags, write=True)
        for t in (0,1):
            if t:
                a.release(0, [0,1])
            before = a.accounting()
            with self.assertRaises(h.DomainContractError) as cm:
                a.issue(t, [.5,.5], [[0,0,0],[0,0,1]])
            rec = cm.exception.record
            self.assertEqual((rec['block_id'],rec['row_index'],rec['vector']), (t,1,(0,0,1)))
            after = a.accounting()
            self.assertEqual(after['domain_errors'], t+1)
            for key in ('warm','scored','state','pending_blocks','history_block_ids','diagnostic_work'):
                self.assertEqual(before[key], after[key])
            a.issue(t, [.5,.5], domain[:2])
        with self.assertRaises(ValueError):
            h.DomainHead(3,'direct',1,1,domain=np.vstack((domain,domain[0])))
        z=h.DomainHead(0,'direct',2,0,domain=np.zeros((1,0),int))
        z.issue(0, [], np.zeros((0,0),int))
        z.release(0, [], terminal=True)
        RESULTS['contract'] = dict(full_vector_parity_rejections=2, ignored_predicate_checked=True,
                                   first_warm_and_scored_rejected_atomically=True, zero_width=True)

    def test_original_all_four_numerical_differential(self):
        rng = np.random.default_rng(947290)
        X = np.repeat(cube(3), 9, axis=0)
        tape = []
        for t in range(18):
            b = rng.uniform(.12,.81,len(X))
            a = ((X[:,0]^X[:,1]) if t < 10 else X[:,2]).astype('i1')
            a[(np.arange(len(a))+t)%13==0] = -1
            q = rng.dirichlet([2,1,4,2],len(X))
            tape.append((b,np.column_stack((a,rng.integers(0,2,len(X)))),q))
        counts = dict(paths=0,issue_role_arrays=0,candidate_fields=0,settlements=0,original_counterfactuals=0)
        for d, mode in itertools.product((1,2),h.r24.MODES):
            o = h.r24.ResidualHead(3,mode,d,4)
            cert = h.DomainHead(3,mode,d,4,domain=cube(3)[::-1])
            for t,(b,y,q) in enumerate(tape):
                if t>=d:
                    i=t-d
                    self.assertEqual(o.release(i,tape[i][1]), cert.release(i,tape[i][1]))
                    counts['settlements']+=1
                audit=None
                if mode!='bank' and t>=4 and (t-4)%(3+d)==0:
                    before=o.accounting()
                    audit=h.audit_opening(o,cert)
                    self.assertEqual(before, o.accounting())
                    self.assertGreater(audit['work']['returned_metadata_bytes'],0)
                p,q2=o.issue(t,b,X,joint=q),cert.issue(t,b,X,joint=q)
                self.assertEqual((p.state,p.role_states,p.shadow_index),(q2.state,q2.role_states,q2.shadow_index))
                for k in p.role_states:
                    for old,new in ((p.role_a_probabilities[k],q2.role_a_probabilities[k]),
                                    (p.role_probabilities[k],q2.role_probabilities[k])):
                        self.assertEqual(old.tobytes(), new.tobytes())
                        counts['issue_role_arrays']+=1
                if p.ranking:
                    self.assertEqual(audit['ranking'],q2.ranking)
                    self.assertEqual(q2.ranking['comparison']['four_cell_state'],q2.ranking['challenger_state'])
                    counts['original_counterfactuals']+=1
                    for old,new in zip(p.ranking['candidates'],q2.ranking['candidates'],strict=True):
                        self.assertEqual(old,{k:new[k] for k in old})
                        counts['candidate_fields']+=len(old)
            for i in range(len(tape)-d,len(tape)):
                self.assertEqual(o.release(i,tape[i][1],terminal=True),cert.release(i,tape[i][1],terminal=True))
                counts['settlements']+=1
            counts['paths']+=1
        RESULTS['frozen_r24_all_four'] = counts

    def test_direct_nested_extension_and_terminal(self):
        # A strong single-threshold effect first admits a stump. Later the
        # middle/right bands differ and the extension must contain that stump.
        dom = np.array([[0,0,0],[0,0,1],[1,0,0],[1,0,1],[1,1,0],[1,1,1]],dtype='u1')
        x=np.repeat(dom,32,axis=0)
        b=np.full(len(x),.5)
        middle=(x[:,0]!=x[:,1]).astype('i1')
        summary={}
        for d in (1,2):
            for mode in ('direct','staged'):
                size=30
                head=h.DomainHead(3,mode,d,4,domain=dom)
                opening=[];closures=[];ys=[]
                for t in range(size):
                    if t>=d:
                        z=head.release(t-d,ys[t-d])
                        if z['review']:closures.append(z['review'])
                    target=middle if mode=='direct' or t>=11 else x[:,0]
                    ys.append(target.copy())
                    p=head.issue(t,b,x)
                    if p.ranking:opening.append(p.ranking)
                for i in range(size-d,size):
                    z=head.release(i,ys[i],terminal=True)
                    if z['review']:closures.append(z['review'])
                if mode=='direct':
                    first=opening[0];self.assertEqual(first['challenger_state'][0],(0,1))
                    self.assertEqual([first['role_states'][r][0] for r in ('S0','S1')],[(0,),(1,)])
                else:
                    self.assertEqual(closures[0]['post_state'][0],(0,))
                    extension=next(r for r in opening if r['incumbent_state'][0]==(0,) and r['candidates'])
                    self.assertTrue(all(0 in s['features'] for s in extension['candidates']))
                    self.assertTrue(any(z['post_state'][0]==(0,1) for z in closures))
                self.assertEqual(head.accounting()['pending_blocks'],[])
                self.assertTrue(all(not z['installed'] for z in closures if z['terminal']))
                summary[f'{mode}_d{d}']=dict(openings=len(opening),closures=len(closures),pair_ever_installed=any(
                    r['installed'] and len(r['post_state'][0])==2 for r in closures))
            for n,want in ((6,'censored'),(8,'T')):
                head=h.DomainHead(3,'direct',d,4,domain=dom)
                for t in range(n):
                    if t>=d:head.release(t-d,middle)
                    head.issue(t,b,x)
                tail=[head.release(i,middle,terminal=True) for i in range(n-d,n)]
                ev=next(z['review'] for z in tail if z['review'])
                self.assertEqual(ev['decision_role'],want)
                self.assertFalse(ev['installed'])
                self.assertIsNone(ev['effective_issue_id'])
        RESULTS['prospective_paths']=summary


if __name__=='__main__':
    res=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Boundary))
    if not res.wasSuccessful():
        raise SystemExit(1)
    out=dict(status='PASS',engine_sha256=sha(h.__file__),frozen_r24_sha256=sha(h.r24.__file__),
             native_test_sha256=sha(__file__),checks=RESULTS)
    (HERE/'native_verification.json').write_text(json.dumps(out,indent=2)+'\n')
