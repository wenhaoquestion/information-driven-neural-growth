"""Portable all-switch trajectories. Expectations come from the independently fitted R22 row oracle."""
from collections import Counter
import argparse
import hashlib
import json
import unittest
import numpy as np
import literal_replay as v
HERE=v.HERE;CHECKS=Counter();PROFILES=('change','equal','terminal')
def fixtures():
    return {profile:{str(d):{o:v.compact(v.tape(profile,d),d,o,independent=True) for o in v.ORDERS} for d in (2,1)} for profile in PROFILES}
def eq(x,y):assert x==y,(x,y)
def near(x,y,tol=2e-10):np.testing.assert_allclose(x,y,atol=tol,rtol=0)
def compare_summary(a,b):
    for k in ('scores_at_k0','scores_at_kT'):near(a[k],b[k])
    for got,ref in zip(a['switches'],b['switches'],strict=True):
        for k in got:
            if k in ('first_three','later'):near(got[k],ref[k])
            else:eq(got[k],ref[k])

class Tests(unittest.TestCase):
    def test_complete_warm_start_paths(self):
        expected=json.loads((HERE/'switch_fixture.json').read_text())
        for pr in PROFILES:
            for d in (2,1):
                t=v.tape(pr,d);T=len(t)-t.warm
                for o in v.ORDERS:
                    ref=expected[pr][str(d)][o];obs=v.compact(t,d,o);compare_summary(obs,ref)
                    g=np.sum([np.asarray(x['first_three'])+x['later'] for x in obs['switches']],axis=0)
                    s=1 if o=='G_prefix' else -1
                    near(g,s*(np.asarray(obs['scores_at_k0'])-obs['scores_at_kT']))
                    if pr=='change':assert any(x['later'][2] for x in obs['switches'])
                    else:near(g,0.)
                    for k in range(T+1):
                        numeric=v.replay(t,d,o,k);direct=v.replay(t,d,o,k,independent=True)
                        eq(numeric.reviews,direct.reviews);eq(numeric.scan,direct.scan);eq(numeric.search,direct.search)
                        for p,q in zip(numeric.a,direct.a):near(p,q,3e-15)
                        for p,q in zip(numeric.q,direct.q):near(p,q,3e-15)
                        CHECKS['fresh_native_and_independent_trajectories']+=1
                    if pr=='terminal':
                        tail=[z for z in numeric.reviews if z[0] is None and z[-1] and z[-1][0]!=z[-1][1]]
                        assert tail and all(not z[5] for z in tail)
                        CHECKS['terminal_disagreements_without_service']+=len(tail)
    def test_optimized_all_switch(self):
        import switch_head as sh
        for profile in PROFILES:
            for d in (1,2):
                t=v.tape(profile,d);T=len(t)-t.warm
                blocks=[sh.Block(t.q[j],t.x[j],t.feedback[j],m=t.m[j]) for j in range(len(t))]
                def assess(j,panel):return dict(zip(v.METRICS,v.evaluate(panel.a_probabilities,t,j)))
                out=sh.decompose(blocks,t.warm,d,assess=assess)
                for order in v.ORDERS:
                    previous=v.replay(t,d,order,0)
                    for k,entry in enumerate(out['orders'][order]['switches'],1):
                        current=v.replay(t,d,order,k);delta=v.compare(previous,current,order,k);off=k-1
                        eq(entry['issue_id'],t.warm+off);eq(entry['hybrid_sha256'],v.path_hash(current.digests))
                        eq(entry['hybrid_search_sha256'],v.path_hash(current.search_digests))
                        if entry['changed']:
                            eq(entry['suffix_issue_hashes'],current.digests[off:]);eq(entry['suffix_search_hashes'],current.search_digests[off:])
                        else:eq(previous.digests,current.digests)
                        for j,name in enumerate(v.METRICS):
                            arr=np.asarray(entry['metric_delta'][name]) if entry['changed'] else np.zeros(T-off)
                            near(arr,delta[off:,j])
                        previous=current;CHECKS['optimized_switches_compared']+=1
                        CHECKS['changed_transitions']+=int(entry['changed'])
                    eq(k,T)
if __name__=='__main__':
    pa=argparse.ArgumentParser();pa.add_argument('--generate',action='store_true');arg=pa.parse_args()
    if arg.generate:
        (HERE/'switch_fixture.json').write_text(json.dumps(fixtures(),separators=(',',':'),allow_nan=False)+'\n')
    else:
        ok=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful()
        if ok:
            paths=[HERE/k for k in ('test_switch.py','literal_replay.py','switch_fixture.json','switch_head.py')]
            paths+=[v.OLD/'gate_head.py',v.OLD/'gate_fixture.py']
            root=HERE.parents[1];paths+=[root/p for p in ('round_21/prototype/a_head.py','round_21/prototype/a_fixture.py','round_19/prototype/tree_head.py','round_19/prototype/tree_fixture.py')]
            (HERE/'verification.json').write_text(json.dumps(dict(status='PASS',checks=CHECKS,sha256={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
        raise SystemExit(not ok)
