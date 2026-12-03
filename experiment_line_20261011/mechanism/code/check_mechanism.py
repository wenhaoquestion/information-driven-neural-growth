"""Mechanism integrity checks, kept separate from scientific pilot outcomes."""
import copy
import json
from pathlib import Path
import numpy as np
import run_mechanism as mech
from run_mechanism import ref


def main():
    cfg=json.loads((mech.ROOT/'configs/smoke.json').read_text())
    seed=106119999  # Dedicated correctness seed, never a scientific replicate.
    task=cfg['task']; d=cfg['d']
    state=ref.new_state(seed,task,d,2,'global')
    x,y,_=ref.generate(seed,task,cfg)
    ref.fit(state,x[:256],y[:256],np.arange(256),400000,np.random.default_rng(1),cfg,'global')
    direction=np.random.default_rng(2).normal(size=d); direction/=np.linalg.norm(direction)
    grown=ref.grow(state,direction)
    np.testing.assert_array_equal(ref.predict(x[:257],state['p']),ref.predict(x[:257],grown['p']))
    for group in ('p','m','v','age'):
        for key in ('w','a'):
            np.testing.assert_array_equal(grown[group][key][..., :-1],state[group][key])
        np.testing.assert_array_equal(grown[group]['c'],state[group]['c'])
    assert grown['p']['a'][-1]==0
    for group in ('m','v','age'):
        assert np.count_nonzero(grown[group]['w'][:,-1])==0 and grown[group]['a'][-1]==0
    a,b=copy.deepcopy(grown),copy.deepcopy(grown)
    ac,counts=ref.fit(a,x[:1152],y[:1152],np.arange(1152),3199200,np.random.default_rng(10),cfg,'global')
    bc,countsb=mech.traced_fit(b,x[:1152],y[:1152],np.arange(1152),3199200,np.random.default_rng(10),cfg,'global')
    for group in ('p','m','v','age'):
        for key in a[group]:
            np.testing.assert_array_equal(a[group][key],b[group][key])
    np.testing.assert_array_equal(counts,countsb)
    for key in ac:
        if not key.endswith('seconds'):
            assert ac[key]==bc[key],key
    assert sum(bc['batch_sizes'])==bc['total_fit_visits']
    assert len(bc['batch_sizes'])==bc['steps']
    short=dict(cfg,arrivals=3)
    xx,yy=x[:3072].copy(),y[:3072].copy()
    allarms=[mech.train(seed,arm,3200000,short,xx,yy) for arm in mech.ARMS]
    assert mech.assert_pairing(allarms)==3
    # Future perturbation must not change event 0/1, including optimizer state.
    xx[2048:]*=100; yy[2048:]+=100
    perturbed=mech.train(seed,'H',3200000,short,xx,yy)
    baseline=next(t for t in allarms if t['arm']=='H')
    for ea,eb in zip(baseline['events'][:2],perturbed['events'][:2]):
        for key in ('after_parameters','after_optimizer','proposal','fit_pool_ids','retained_ids_after'):
            assert ea[key]==eb[key],key
    # Copied references are byte-for-byte identical to old evidence sources.
    project=mech.ROOT.parents[1]
    for local,old in [('frontier_reference.py','frontier.py'),('phase5_reference.py','phase5_reference.py')]:
        assert (mech.ROOT/'code'/local).read_bytes()==(project/'phase6/code'/old).read_bytes()
    result=dict(status='passed',checks=['function-preserving zero-output birth','old parameters and optimizer states retained',
           'new optimizer coordinates zero','instrumented fit bitwise matches exact copied Phase6 fit',
           'actual batch traces match at matched opportunity','D/L parameters and optimizer bitwise identical',
           'H/D declared costs equal','future-input perturbation leaves past events bitwise unchanged',
           'copied reference sources exact'],correctness_seed=seed)
    print(json.dumps(result,indent=2))


if __name__=='__main__': main()
