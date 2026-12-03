"""Deterministic clone/equality, no-change, terminal and literal hybrid checks."""
import hashlib
import json
import math
from pathlib import Path
import struct
import unittest

import numpy as np
import switch_head as switched

HERE=Path(__file__).resolve().parent
REPORT={}


def technical(delay,counts=(38,46),size=18):
    tape=[]
    for t in range(size):
        x=np.repeat([0,1],64).reshape(-1,1)
        q=np.tile([.19,.12,.38,.31],(128,1));m=np.full(128,.5)
        l,r=(33,60) if t<delay else counts if t<6 else (18,63) if t<11 else (55,20)
        y=np.zeros((128,2),dtype=np.int8);y[:,1]=-1;y[:l,0]=y[64:64+r,0]=1
        if t>7:
            y[t%5::9,0]=-1
            m=.5+.01*np.sin(np.arange(128)+t)
            sl=slice(None,111+t%10)
            q,x,y,m=(a[sl].copy() for a in (q,x,y,m))
        tape.append(switched.Block(q,x,y,m))
    return tape


def audit(tape):
    def assess(t,p):
        b=tape[t];i=np.arange(len(b.features))
        mask=(i+3*t)%5==0
        target=((7*i+t)%13 < (3+5*b.features[:,0])) if b.features.shape[1] else i%2
        prob=p.a_probabilities
        positive=math.fsum(-np.log(prob[mask&(target==1)]))
        negative=math.fsum(-np.log1p(-prob[mask&(target==0)]))
        return dict(loss=positive+negative,positive=positive,negative=negative,count=mask.sum())
    return assess


def independent_hash(t,p):
    raw=b'forecast\0'+int(t).to_bytes(4,'little',signed=True)
    return hashlib.sha256(raw+p.probabilities.astype('<f8').tobytes()+p.a_probabilities.astype('<f8').tobytes()).hexdigest()


def independent_search(t,p):
    raw=b'search\0'+struct.pack('<i',t)
    value=json.dumps(p.ranking,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    return hashlib.sha256(raw+value).hexdigest()


def literal(tape,delay,warm,k,prefix,continuation,assess):
    width=tape[0].features.shape[1];head=switched.fixed.GateHead(width,prefix,delay,warm)
    hashes=[];search=[];costs={};terminal=[]
    for t,b in enumerate(tape):
        rule=prefix if t<warm+k else continuation
        # The original engine reads its policy inside the settlement routine.
        # Everything else, including all outstanding panels, stays on this head.
        head.mode=rule;head._engine.policy=rule
        if t>=delay:head.release(t-delay,tape[t-delay].labels)
        p=head.issue(t,b.q,b.features,m=b.m)
        if t>=warm:
            hashes.append(independent_hash(t,p));search.append(independent_search(t,p))
            for n,v in assess(t,p).items():costs.setdefault(n,[]).append(float(v))
    for i in range(max(0,len(tape)-delay),len(tape)):
        r=head.release(i,tape[i].labels,terminal=True);terminal.append(r['review'])
    return hashes,search,costs,terminal


class SwitchTests(unittest.TestCase):
    def test_literal_all_switches(self):
        trajectories=comparisons=changes=0;maxerr=0.;rejected=fallback=0;later_changed=0
        for delay in (1,2):
            for counts in ((38,46),(37,45)):
                tape=technical(delay,counts);assess=audit(tape)
                full=switched.decompose(tape,0,delay,assess=assess)
                for key,pref,cont in [('G_prefix','guarded','unguarded'),('U_prefix','unguarded','guarded')]:
                    order=full['orders'][key]
                    previous=None
                    for k in range(len(tape)+1):
                        hashes,search,values,_=literal(tape,delay,0,k,pref,cont,assess)
                        H=lambda v:hashlib.sha256(b''.join(bytes.fromhex(d) for d in v)).hexdigest()
                        if k==0:
                            self.assertEqual(H(hashes),order['baseline_sha256']);self.assertEqual(H(search),order['baseline_search_sha256'])
                        else:
                            row=order['switches'][k-1]
                            self.assertEqual((H(hashes),H(search)),(row['hybrid_sha256'],row['hybrid_search_sha256']))
                            self.assertEqual(hashes[:k-1],previous[0][:k-1]);self.assertEqual(search[:k-1],previous[1][:k-1])
                            comparisons+=len(hashes)
                            if row['changed']:
                                changes+=1;rejected+=int(row['g_role']=='I');fallback+=int(row['g_role']=='P')
                                self.assertNotEqual(row['g_state_sha256'],row['u_state_sha256'])
                                self.assertEqual(row['suffix_issue_hashes'],hashes[k-1:]);self.assertEqual(row['suffix_search_hashes'],search[k-1:])
                                self.assertIsNone(row['suffix_releases'][0]);self.assertFalse(row['suffix_release_work'][0])
                                self.assertEqual(len(row['terminal_releases']),delay)
                                later_changed+=sum(a!=b for a,b in zip(search[k:],previous[1][k:]))
                            else:
                                self.assertEqual(row['g_state_sha256'],row['u_state_sha256'])
                                self.assertEqual(hashes,previous[0]);self.assertEqual(search,previous[1]);self.assertFalse(row['suffix_issue_hashes'])
                            for n,price in values.items():
                                d=(np.array(previous[2][n])-price)*(1 if pref=='guarded' else -1)
                                np.testing.assert_array_equal(d[:k-1],0.)
                                actual=row['metric_delta'].get(n,np.zeros(len(tape)-k+1))
                                np.testing.assert_array_equal(actual,d[k-1:])
                        previous=(hashes,search,values);trajectories+=1
                    endpoint=full['native'][pref]
                    self.assertEqual(endpoint['issue_hashes'],hashes);self.assertEqual(endpoint['search_hashes'],search)
                    for n,v in order['metric_sum'].items():
                        u,g=full['native']['unguarded']['metrics'][n],full['native']['guarded']['metrics'][n]
                        maxerr=max(maxerr,abs(v-math.fsum(a-b for a,b in zip(u,g))))
                    self.assertTrue(all(not r['review'] or not r['review']['installed'] for r in endpoint['terminal_releases']))
                w=full['work'];self.assertEqual(w['possible_suffix_issues'],len(tape)*(len(tape)+1))
                self.assertEqual(w['suffix_issues']+w['skipped_suffix_issues'],w['possible_suffix_issues'])
                self.assertEqual(w['alternative_ordinary_releases'],2*(len(tape)-delay))
        self.assertGreater(later_changed,0);self.assertGreater(rejected,0);self.assertGreater(fallback,0);self.assertLess(maxerr,2e-13)
        REPORT['literal_paths']=dict(two_clock_tapes=4,full_literal_hybrid_paths=trajectories,scored_issue_comparisons=comparisons,
                operationally_changed_switches=changes,guard_keeps_incumbent=rejected,guard_uses_fallback=fallback,
                later_changed_search_issues=later_changed,max_telescoping_abs_error=maxerr)

    def test_learning_projection_and_copy(self):
        tape=technical(2);head=switched.SwitchHead(1,'guarded',2,0)
        for t in range(4):
            if t>=2:head.release(t-2,tape[t-2].labels)
            b=tape[t];head.issue(t,b.q,b.features,m=b.m)
        e=head._engine;self.assertIsNotNone(e._review)
        token=head.learning_digest();alt=head.clone();alt.set_rule('unguarded')
        self.assertEqual(token,alt.learning_digest())
        alt._scored['original_a_score_rows']+=900;alt._next_matched.append(('only-audit',));alt.commission_receipt['test']='metadata'
        self.assertEqual(token,alt.learning_digest())
        for field in ('a','sa','pa','q','x'):
            c=head.clone();before=c._pending[2][field];v=before.copy()
            if v.dtype==bool:v.flat[0]=not v.flat[0]
            else:v.flat[0]=np.nextafter(v.flat[0],1.)
            c._pending[2][field]=v
            self.assertNotEqual(token,c.learning_digest(),field);self.assertEqual(token,head.learning_digest())
        for key in ('issued','cumulative_gain','panels_used','origin'):
            c=head.clone()
            if key=='issued':c._review[key]=c._review[key][:-1]
            else:c._review[key]+=1
            self.assertNotEqual(token,c.learning_digest(),key)
        c=head.clone();c._history[0][-1][0,0]=1-c._history[0][-1][0,0]
        self.assertNotEqual(token,c.learning_digest());self.assertEqual(token,head.learning_digest())
        g=head.release(2,tape[2].labels)
        alt=head.clone();alt.set_rule('unguarded')
        self.assertEqual(alt.learning_digest(),head.learning_digest());self.assertEqual(g['review']['decision_role'],'P')
        REPORT['state_projection']=dict(outstanding_review=True,altered_pending_arrays=5,altered_open_review_fields=4,
             changed_history_detected=True,rule_and_assessor_metadata_excluded=True)

    def test_warm_empty_and_terminal(self):
        for d in (1,2):
            tape=[]
            for n in (2,0,4,5,0,8,2):
                tape.append(switched.Block(np.full((n,4),.25),np.empty((n,0),int),np.full((n,2),-1,dtype=np.int8)))
            for warm in (0,3,len(tape)):
                report=switched.decompose(tape,warm,d,allowed_predicates=[],assess=audit(tape))
                for mode,other in [('guarded','unguarded'),('unguarded','guarded')]:
                    x=report['native'][mode];a,b,loss,_=literal(tape,d,warm,len(tape)-warm,mode,other,audit(tape))
                    self.assertEqual(x['issue_hashes'],a);self.assertEqual(x['search_hashes'],b);self.assertEqual(x['metrics'],loss)
                    self.assertEqual(len(x['terminal_releases']),d);self.assertEqual(x['accounting']['pending_payload_bytes'],0)
                self.assertEqual(report['work']['changed_switches'],0);self.assertEqual(report['work']['suffix_issues'],0)
                for o in report['orders'].values():self.assertTrue(all(v==0 for v in o['metric_sum'].values()))
            short=technical(d,size=2*d)
            zz=switched.decompose(short,0,d)
            for name,role in [('guarded','P'),('unguarded','T')]:
                audits=zz['native'][name]['terminal_reviews']
                self.assertTrue(any(r['decision_role']==role and not r['installed'] for r in audits))
            self.assertEqual(zz['work']['changed_switches'],0)
        REPORT['empty_and_terminal']=dict(all_missing_warm_cuts=[0,3,7],delays=[1,2],empty_panels=True,
                                          terminal_disagreements_without_exposure=2)


if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(SwitchTests))
    if not result.wasSuccessful():raise SystemExit(1)
    sha=lambda x:hashlib.sha256(Path(x).read_bytes()).hexdigest()
    payload=dict(status='PASS',switch_head_sha256=sha(switched.__file__),test_sha256=sha(__file__),
                 dependency_sha256={Path(p).name:sha(p) for p in (switched.fixed.__file__,switched.fixed.previous.__file__,switched.fixed.old.__file__)},
                 checks=REPORT)
    (HERE/'native_verification.json').write_text(json.dumps(payload,indent=2)+'\n')
