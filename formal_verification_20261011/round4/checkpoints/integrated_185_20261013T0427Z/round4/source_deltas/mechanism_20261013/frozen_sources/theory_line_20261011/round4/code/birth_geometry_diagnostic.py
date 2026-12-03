#!/usr/bin/env python3
"""Prespecified newborn Adam geometry checks, using only exposed fit/structure data."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
import sys
sys.dont_write_bytecode=True
import copy,csv,hashlib,json,time,resource
from pathlib import Path
import numpy as np
from duplicate_control_diagnostic import ROOT,PROJECT,REFERENCE,KEYS,a,load_state,sha,check_control
OUT=ROOT/'results/birth_geometry'

def restore_old(t,s):
    h=a.width(s)
    for group in ('p','m','v','age'):
        t[group]['w'][:,:h]=s[group]['w']
        t[group]['b'][:h]=s[group]['b']
        t[group]['v'][:h,:]=s[group]['v']
        t[group]['c'][:]=s[group]['c']

def main():
    check_control();start=time.perf_counter();OUT.mkdir(parents=True,exist_ok=True)
    assert not (OUT/'summary.json').exists(),'Preserve previous execution'
    inputs={};rows=[];details=[];work={'proposal':0,'gradients_updates':0,'loss_evaluations':0,'state_copy':0,'score_arithmetic':0}
    refhash=json.loads((REFERENCE/'SHA256.json').read_text())
    assert all(sha(REFERENCE/p)==h for p,h in refhash.items())
    for ti,(task,seed,lr,trainpath) in enumerate([
        ('optical',20111000,.003,'experiment_line_20261011/data/optdigits.tra'),
        ('pendigits',20112200,.01,'experiment_line_20261011/round2/data_provenance/pendigits.tra')]):
        sp=PROJECT/f'experiment_line_20261011/round2/configs/{task}_split.json'
        split=json.loads(sp.read_text());tp=PROJECT/trainpath
        assert sha(tp)==split['source_sha256']
        for p in (tp,sp):inputs[str(p.relative_to(PROJECT))]=sha(p)
        data=np.loadtxt(tp,delimiter=',');x,y=data[:,:-1]/split['scale'],data[:,-1].astype(int)
        fit,gate=split['parts'][:2];xf,yf=x[fit],y[fit];xg,yg=x[gate][:512],y[gate][:512]
        for event in (1,8):
            check_control();assert time.perf_counter()-start<120
            p=ROOT.parent/f'round3/results/replayed_states/{task}_{seed}_event{event}.npz'
            inputs[str(p.relative_to(PROJECT))]=sha(p);s=load_state(p);h=a.width(s)
            ids=np.random.default_rng(np.random.SeedSequence([20261012,ti,event,101])).choice(len(yf),256,replace=False)
            xb,yb=xf[ids],yf[ids];n,d=xb.shape;c=len(s['p']['c'])
            _,_,res=a.forward(s,xb);res[np.arange(n),yb]-=1;res/=n
            aug=np.column_stack([xb,np.ones(n)]);matrix=aug.T@res
            u,_,_=np.linalg.svd(res.T@xb,full_matrices=False)
            _,_,vt=np.linalg.svd(matrix,full_matrices=False)
            dirs={'svd_no_bias':u[:,0],'svd_with_bias':vt[0]}
            direction=vt[0].copy();history=[float(np.abs(matrix@direction).sum())]
            for iteration in range(8):
                proposal=matrix.T@np.sign(matrix@direction);norm=float(np.linalg.norm(proposal))
                if norm>0:direction=proposal/norm
                history.append(float(np.abs(matrix@direction).sum()))
            dirs['l1_eight_steps']=direction
            assert np.all(np.diff(history)>=-1e-12),history
            scale=float(np.clip(np.linalg.norm(s['p']['v'],axis=1).mean(),.05,2.))
            old_grad=a.gradients(s,xb,yb);before_fit=float(a.losses(s,xb,yb).mean());before_gate=float(a.losses(s,xg,yg).mean())
            work['proposal']+=a.forward_work(s,n)+2*n*(d+1)*c+20*c*c*(d+1)+16*(d+1)*c*8
            work['gradients_updates']+=3*a.forward_work(s,n)
            work['loss_evaluations']+=a.loss_work(s,n)+a.loss_work(s,len(yg))
            details.append({'task':task,'event':event,'scale':scale,'l1_history':history,'direction_scores':{name:{'l1':float(abs(matrix@dr).sum()),'squared_l2':float(np.linalg.norm(matrix@dr)**2)} for name,dr in dirs.items()}})
            for name,dr in dirs.items():
                born=a.grow(s,(scale*dr)[None,:],event);g=a.gradients(born,xb,yb)
                raw_new=np.r_[g['w'][:,-1],g['b'][-1]];expected=scale*matrix@dr
                assert np.max(abs(raw_new-expected))<=1e-10
                assert np.max(abs(g['v'][-1]))==0
                old_error=max(float(np.max(abs(g['w'][:,:h]-old_grad['w']))),float(np.max(abs(g['b'][:h]-old_grad['b']))),float(np.max(abs(g['v'][:h]-old_grad['v']))),float(np.max(abs(g['c']-old_grad['c']))))
                assert old_error<=1e-10
                work['state_copy']+=a.copy_work(s,born);work['gradients_updates']+=3*a.forward_work(born,n)
                norm=float(np.sqrt(sum(np.sum(v*v) for v in g.values())))
                for clip in (5.,.02):
                    mult=min(1.,clip/max(norm,1e-300))
                    birth_slope=-float(np.sum(raw_new**2/(abs(raw_new)+1e-8/mult)))
                    for eta in (1e-6,lr):
                        for mode in ('birth_only','full_adam'):
                            t=copy.deepcopy(born);a.adam(t,g,eta,clip)
                            if mode=='birth_only':restore_old(t,s)
                            delta={k:t['p'][k]-born['p'][k] for k in KEYS}
                            full_slope=sum(float(np.sum(g[k]*delta[k])) for k in KEYS)/eta
                            new_delta=np.r_[delta['w'][:,-1],delta['b'][-1]]
                            formula_error=float(np.max(abs(new_delta/eta+mult*raw_new/(abs(mult*raw_new)+1e-8))))
                            assert formula_error<=1e-10
                            if mode=='birth_only':assert abs(full_slope-birth_slope)<=1e-10
                            fit_loss=float(a.losses(t,xb,yb).mean());gate_loss=float(a.losses(t,xg,yg).mean())
                            rows.append({'task':task,'event':event,'direction':name,'clip':clip,'eta':eta,'mode':mode,
                                         'scale':scale,'raw_gradient_norm':norm,'clip_multiplier':mult,
                                         'birth_first_order_slope':birth_slope,'full_first_order_slope':full_slope,
                                         'observed_fit_slope':(fit_loss-before_fit)/eta,
                                         'fit_taylor_residual':fit_loss-before_fit-eta*full_slope,
                                         'fit_ce_change':fit_loss-before_fit,'structure_ce_change':gate_loss-before_gate,
                                         'new_gradient_formula_error':float(np.max(abs(raw_new-expected))),
                                         'old_gradient_error':old_error,'adam_update_formula_error':formula_error})
                            work['state_copy']+=a.copy_work(born,t)
                            work['gradients_updates']+=30*a.params(t)
                            work['loss_evaluations']+=a.loss_work(t,n)+a.loss_work(t,len(yg))
                            work['score_arithmetic']+=12*a.params(t)
    with (OUT/'rows.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    result={'status':'passed','protocol_sha256':sha(ROOT/'BIRTH_GEOMETRY_PROTOCOL.md'),'script_sha256':sha(__file__),
            'helper_sha256':sha(ROOT/'code/duplicate_control_diagnostic.py'),'reference_source_sha256':refhash,
            'inputs_sha256':inputs,'rows':len(rows),'details':details,'work':work,'total_declared_work':sum(work.values()),
            'elapsed_seconds':time.perf_counter()-start,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'artifact_bytes_before_summary':sum(p.stat().st_size for p in OUT.iterdir() if p.is_file()),
            'max_gradient_formula_error':max(r['new_gradient_formula_error'] for r in rows),
            'max_adam_update_formula_error':max(r['adam_update_formula_error'] for r in rows),
            'small_eta_max_abs_fit_slope_error':max(abs(r['observed_fit_slope']-r['full_first_order_slope']) for r in rows if r['eta']==1e-6),
            'scope':'Four exposed training checkpoints; k1 interventions; no future-refit or held-out guarantee; L1 iteration is heuristic, not a maximization certificate.'}
    (OUT/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','rows','elapsed_seconds','total_declared_work','max_gradient_formula_error','max_adam_update_formula_error','small_eta_max_abs_fit_slope_error')},indent=2))

if __name__=='__main__':main()
