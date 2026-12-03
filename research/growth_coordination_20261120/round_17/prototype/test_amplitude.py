"""Independent boundary check of sequential fitted and coarse confirmation, using original panel odds."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import unittest

import numpy as np

import amplitude_fixture as f

HERE=Path(__file__).resolve().parent
RESULT={}


def near(x,y,tol=4e-10):
    np.testing.assert_allclose(x,y,rtol=0,atol=tol)


def state(i,b,s):
    if s is None:assert i is None and b is None
    else:assert i==s[0],(i,s);near(b,s[1],2e-12)


def native_path(mode,d,rows):
    from amplitude_head import AmplitudeHead
    kw=dict(allowed_pairs=f.PAIRS,allowed_triples=f.TRIS)
    if mode.startswith('named'):kw['named_residual']=f.TRIS[0]
    h=AmplitudeHead(4,mode,d,f.W,**kw);o=f.Oracle(mode);stories=[]
    # Compare to original R16 coarse behavior on an identical complete sequence.
    prior=None
    if mode=='coarse_h1':
        from generator_head import GeneratorHead
        prior=GeneratorHead(4,'flat',d,f.W,allowed_pairs=f.PAIRS,allowed_triples=f.TRIS)
    for op,t,tail in f.schedule(len(rows),d):
        q,z,y=rows[t]
        if op=='issue':
            qq,zz=q.copy(),z.copy();v=o.issue(t,q,z);p=h.issue(t,qq,zz)
            assert p.block_id==t and p.anchor_id==o.aid
            if mode=='bank' and t>=f.W:
                assert p.incumbent_id is None and p.incumbent_coef is None
                near(p.bank_weights,v['bank'],1e-12)
            else:
                state(p.incumbent_id,p.incumbent_coef,v['S'])
                assert p.bank_weights is None
            state(p.nominee_id,p.nominee_coef,v['opened']);state(p.shadow_id,p.shadow_coef,v['T'])
            assert p.review_origin==v['origin'] and p.shadow_index==v['k']
            assert p.pending_review_block==(o.pending['origin'] if o.pending else None)
            assert not p.probabilities.flags.writeable
            near(p.probabilities,v['p'],8e-13)
            if v['shadow'] is None:assert p.shadow_probabilities is None
            else:near(p.shadow_probabilities,v['shadow'],8e-13);assert not p.shadow_probabilities.flags.writeable
            rank=o.scans[-1] if o.scans and o.scans[-1]['t']==t else None
            assert (rank is None)==(p.ranking is None)
            if rank:
                rr=p.ranking;assert rr['strict']==rank['strict']
                state(rr['winner_id'],rr['winner_coef'],rank['T'])
                near(rr['winner_loss'],rank['best']);near(rr['incumbent_loss'],rank['loss'])
            if prior:
                pp=prior.issue(t,q,z);near(pp.probabilities,p.probabilities,2e-14)
                if pp.nominee_id is None:assert p.nominee_id is None
                else:
                    i=pp.nominee_id;old=prior.entries[i]
                    state(p.nominee_id,p.nominee_coef,(f.PHYS.index(old[:-1]),old[-1]) if i else f.ZERO)
            stories.append((p,p.probabilities.copy(),None if p.shadow_probabilities is None else p.shadow_probabilities.copy()))
            qq[:]=.999;zz[:]=-1
        else:
            if prior:prior.release(t,y,terminal=tail)
            stage,event=o.release(t,y,tail);receipt=h.release(t,y,terminal=tail)
            r,e=receipt['progress'],receipt['review']
            assert (stage is None)==(r is None) and (event is None)==(e is None)
            if r:
                assert (r['block_id'],r['origin'],r['shadow_index'],r['used'],r['discarded'])==(t,stage['origin'],stage['k'],stage['used'],stage['discarded'])
                for k,n in (('incumbent_loss','ls'),('challenger_loss','lt'),('gain','g'),('cumulative_gain','cg'),('panels_used','panels'),('cumulative_valid','valid')):
                    if stage['used']:near(r[k],stage[n])
                    else:assert r[k] is None
            if e:
                for k,n in (('origin','origin'),('block_id','t'),('panels_used','used'),('reason','reason'),('qualified','qualified'),
                            ('installed','installed'),('effective_issue_id','effective'),('terminal','terminal'),('cumulative_valid','cumulative_valid')):
                    assert e[k]==event[n],(k,e[k],event[n])
                assert e['shadow_issues']==len(event['shadow_issues'])
                assert list(e['discarded_issue_ids'])==event['discarded']
                near(e['cumulative_gain'],event['final_gain'])
                state(e['incumbent_id'],e['incumbent_coef'],event['S']);state(e['nominee_id'],e['nominee_coef'],event['T'])
    for p,prob,sh in stories:
        assert np.array_equal(p.probabilities,prob)
        if sh is not None:assert np.array_equal(p.shadow_probabilities,sh)
    return o


class Check(unittest.TestCase):
    def test_all_modes(self):
        doc=json.loads((HERE/'amplitude_fixture.json').read_text())
        assert doc==json.loads(json.dumps(f.expected()))
        for name in ('mixed','missing'):
            rr=f.data(name)
            for d in (1,2):
                for m in f.MODES:
                    o=native_path(m,d,rr)
                    if m=='fitted_h8':
                        count=Counter(e['reason'] for e in o.events)
                        count['discarded']=sum(s['discarded'] for s in o.steps)
                        if name=='mixed':
                            assert count['upper'] and count['lower']
                            assert any(e['installed'] and e['S'][0]==e['T'][0] for e in o.events)
                            assert any(abs(e['T'][1])==1 for e in o.events)
                            assert count['terminal_censored']
                            if d==2:assert count['discarded']
                        if name=='missing':assert any(e['reason']=='horizon' and e['cumulative_valid']==0 for e in o.events)
                        RESULT[name+str(d)]=count
    def test_terminal_positive(self):
        for d in (1,2):
            rows=f.data()
            h,_=f.run('fitted_h8',d,rows)
            decisive=next(e['t'] for e in h.events if e['qualified'])
            o=native_path('fitted_h8',d,rows[:decisive+1])
            e=o.events[-1];assert e['terminal'] and e['qualified'] and not e['installed'] and e['effective'] is None
        RESULT['terminal_upper_both_clocks']=True


if __name__=='__main__':
    prior=HERE.parents[1]/'round_16/prototype'
    if not (HERE/'generator_head.py').exists():sys.path.append(str(prior))
    run=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Check))
    if not run.wasSuccessful():raise SystemExit(1)
    import generator_head
    files=(HERE/'amplitude_fixture.py',HERE/'amplitude_fixture.json',Path(__file__),HERE/'amplitude_head.py',Path(generator_head.__file__))
    (HERE/'verification.json').write_text(json.dumps(dict(status='PASS',details=RESULT,
        sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2)+'\n')
