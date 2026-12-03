"""Read-only reconstruction of saved diagnostic evidence; no updates or test data."""
import os
for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'
import csv
import hashlib
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
R4 = HERE.parent
PROJECT = R4.parents[1]
OUT = R4 / 'results/duplication'
assert json.loads((PROJECT/'research/continuous_20261012/CONTROL.json').read_text())['mode'] == 'active'
assert not (PROJECT/'research/continuous_20261012/STOP.json').exists()
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
s = json.loads((OUT/'summary.json').read_text())
assert sha(R4/'DUPLICATION_PROTOCOL.md') == s['protocol_sha256']
assert sha(R4/'code/duplicate_control_diagnostic.py') == s['script_sha256']
for p,h in s['inputs_sha256'].items():
    assert sha(PROJECT/p) == h, p
for p,h in s['reference_source_sha256'].items():
    assert sha(R4.parent/'round3/reference'/p) == h, p
rows = list(csv.DictReader((OUT/'trajectories.csv').open()))
assert len(rows) == s['rows'] == 1008
for r in rows:
    for k in r:
        if k not in ('case','task','arm'):
            r[k] = float(r[k])

def close(a,b,tol=2e-12):
    assert abs(a-b) <= tol, (a,b,abs(a-b))

def forward(p,x,y):
    z = np.tanh(x@p['w']+p['b'])@p['v']+p['c']
    z0 = z-z.max(axis=1,keepdims=True)
    return z, np.log(np.exp(z0).sum(axis=1))-z0[np.arange(len(y)),y]

cost = dict(updates=0,custom_optimizer_extra=0,diagnostic_forwards=0,state_copies=0)
checks = []
global_symmetry = 0.
global_collapse = 0.
omitted_initial_base_copy_proxy = 0
omitted_saved_array_elements = 0
for case in s['cases']:
    name=case['case']; rr=[r for r in rows if r['case']==name]
    assert len(rr)==126
    task=rr[0]['task']; event=int(rr[0]['event']); seed=20111000 if task=='optical' else 20112200
    split=json.loads((PROJECT/f'experiment_line_20261011/round2/configs/{task}_split.json').read_text())
    pth='experiment_line_20261011/data/optdigits.tra' if task=='optical' else 'experiment_line_20261011/round2/data_provenance/pendigits.tra'
    data=np.loadtxt(PROJECT/pth,delimiter=',')
    gate=np.array(split['parts'][1][:512]); x=data[gate,:-1]/split['scale']; y=data[gate,-1].astype(int)
    initial=np.load(R4.parent/f'round3/results/replayed_states/{task}_{seed}_event{event}.npz')
    with np.load(OUT/f'{name}.npz') as z:
        reps=z['reps']; indices=np.repeat(np.arange(len(reps)),reps); scale=reps[indices]
        assert np.array_equal(reps,1+np.arange(len(reps))%3)
        base={k:z[f'original_p_{k}'] for k in ('w','b','v','c')}
        logit,loss=forward(base,x,y)
        expected={}
        for group in ('p','m','v','age'):
            expected[group]={k:z[f'original_{group}_{k}'].copy() for k in base}
            expected[group]['w']=expected[group]['w'][:,indices]
            expected[group]['b']=expected[group]['b'][indices]
            expected[group]['v']=expected[group]['v'][indices,:]
        expected['p']['v']/=scale[:,None]
        for key in ('w','b'):
            factor=scale[None,:] if key=='w' else scale
            expected['m'][key]/=factor; expected['v'][key]/=factor**2
        for k in base:
            assert np.array_equal(z[f'original_age_{k}'],initial[f'candidate0_age_{k}']+20)
        for arm, agg in case['arms'].items():
            ar=[r for r in rr if r['arm']==arm]
            assert sorted(r['step'] for r in ar)==list(range(21))
            final=next(r for r in ar if r['step']==20)
            close(max(r['max_logit_error'] for r in ar),agg['max_logit_error'],0)
            close(max(r[f'max_{g}_error'] for r in ar for g in ('p','m','v')),agg['max_state_error'],0)
            close(final['ce_difference'],agg['final_ce_difference'],0)
            assert sum(r['arm_clip_multiplier']<1 for r in ar)==agg['clipped_updates']
            for r in ar:
                close(r['arm_clip_multiplier'],min(1.,r['clip']/max(r['arm_gradient_norm'],1e-300)),0)
                close(r['base_clip_multiplier'],min(1.,r['clip']/max(r['base_gradient_norm'],1e-300)),0)
                if arm=='conjugate':
                    assert r['max_logit_error']<=1e-9
                    assert max(r[f'max_{g}_error'] for g in ('p','m','v','age'))<=1e-9
                    close(r['arm_gradient_norm'],r['base_gradient_norm'],2e-13)
            for group in expected:
                err=max(float(np.max(np.abs(z[f'{arm}_{group}_{k}']-expected[group][k]))) for k in base)
                close(err,final[f'max_{group}_error'],0)
                for k in base:
                    age=z[f'{arm}_age_{k}']
                    assert np.array_equal(age,np.full_like(age,20) if arm=='reset_ages' else expected['age'][k])
                start=0
                for count in reps:
                    for k in ('w','b','v'):
                        a=z[f'{arm}_{group}_{k}']
                        q=a[:,start:start+count] if k=='w' else a[start:start+count]
                        first=q[:,[0]] if k=='w' else q[[0]]
                        global_symmetry=max(global_symmetry,float(np.max(abs(q-first))))
                    start+=count
            p={k:z[f'{arm}_p_{k}'] for k in base}; az,al=forward(p,x,y)
            close(float(np.max(abs(az-logit))),final['max_logit_error'])
            close(float(np.max(abs(al-loss))),final['max_loss_error'])
            close(float(np.mean(al-loss)),final['ce_difference'])
            close(float(loss.mean()),final['base_ce'])
            starts=np.r_[0,np.cumsum(reps)[:-1]]
            collapsed=dict(w=p['w'][:,starts],b=p['b'][starts],
                           v=np.array([p['v'][j:j+r].sum(0) for j,r in zip(starts,reps)]),c=p['c'])
            cz,_=forward(collapsed,x,y)
            global_collapse=max(global_collapse,float(np.max(abs(az-cz))))
        d,h=base['w'].shape; c=len(base['c']); hd=len(indices); n=len(y)
        P=lambda h:(d+c+1)*h+c
        B=lambda h:32*P(h)+16*h
        F=lambda h,n:2*n*(d*h+h*c)+n*(5*h+5*c)
        T=lambda h:3*F(h,128)+30*P(h)+4*128
        cp=4*(B(h)+B(hd))//8
        cost['updates']+=20*(T(h)+6*T(hd))
        cost['custom_optimizer_extra']+=20*5*8*P(hd)
        cost['diagnostic_forwards']+=21*(2*F(h,n)+n*(4*c+3)+6*(2*F(hd,n)+n*(4*c+3)))
        cost['state_copies']+=(6+21)*cp
        omitted_initial_base_copy_proxy+=4*(B(h)+B(h))//8
        omitted_saved_array_elements+=sum(z[k].size for k in z.files)
        checks.append(dict(case=name,final_shape=(d,h,c),replica_symmetry_checked=True,final_forward_recomputed=True))
assert cost==s['work'],(cost,s['work'])
assert sum(cost.values())==s['total_declared_work']==4636580400
result=dict(status='passed',script_sha256=sha(__file__),source_script_sha256=s['script_sha256'],
            summary_sha256=sha(OUT/'summary.json'),trajectory_sha256=sha(OUT/'trajectories.csv'),
            rows_checked=len(rows),cases=checks,all_recorded_hashes_checked=True,
            max_final_within_replica_state_discrepancy=global_symmetry,
            max_final_collapse_logit_discrepancy=global_collapse,
            reconstructed_declared_work=cost,total_declared_work=sum(cost.values()),
            initial_base_deepcopy_proxy_not_in_production_ledger=omitted_initial_base_copy_proxy,
            saved_array_elements_no_separate_serialization_work_proxy=omitted_saved_array_elements,
            total_result_artifact_bytes=sum(p.stat().st_size for p in OUT.iterdir() if p.is_file()),
            limitations='No optimizer update rerun. All-step CSV consistency and final NPZ/forward evidence checked independently. No claim of outward-rounded bounds or complete hardware-cost accounting.')
(HERE/'r04_duplication_checks.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
