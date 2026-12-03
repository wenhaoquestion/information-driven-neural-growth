"""Post-lock ablation/recovery diagnostics; never selects a trained model."""
import os
for key in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS']:os.environ[key]='1'
import json,time,pathlib,argparse
import numpy as np
import adaptive as a
from run_benchmark import data,load_state,ROOT,jsave,sha

def main(stage):
    folder=ROOT/'results'/stage;target=folder/'contributions.json'
    if target.exists():raise FileExistsError(target)
    lock=json.loads((folder/'evaluation_lock.json').read_text());train,gate,dev=data()
    raw=np.loadtxt(ROOT/'data/optdigits.tes',delimiter=',');xt=raw[:,:64]/16;yt=raw[:,64].astype(int)
    result={};start=time.perf_counter()
    for filename in lock['model_hashes']:
        if not any(filename.startswith(m+'_') for m in ['adaptive_full','adaptive_grow','fixed_final']):continue
        if filename.startswith('fixed_final_cost'):continue
        assert sha(folder/filename)==lock['model_hashes'][filename]
        s=load_state(folder/filename);stem=filename[:-4];r=json.loads((folder/(stem+'.json')).read_text());cfg=r['config'];seed=r['seed'];lr=r['lr']
        shared=[b for epoch in [60,61] for b in a.batches(seed,epoch,len(train[1]),cfg['batch'])]
        base=a.losses(s,xt,yt);cont=a.remove(s,[]);ledger=a.Ledger();a.train(cont,*train,shared,lr,cfg,ledger,'diagnostic_refit');refbase=a.losses(cont,xt,yt)
        rows=[]
        for index,unit in enumerate(s['ids']):
            t=a.remove(s,[index]);immediate=a.losses(t,xt,yt);a.train(t,*train,shared,lr,cfg,ledger,'diagnostic_refit');recovered=a.losses(t,xt,yt)
            rows.append({'unit_id':int(unit),'born_event':int(s['born'][index]),'immediate_test_ce_increase':float((immediate-base).mean()),
                         'refit_test_ce_increase_vs_refit_continuation':float((recovered-refbase).mean()),'refit_width':a.width(t)})
        result[stem]={'width':a.width(s),'baseline_test_ce':float(base.mean()),'continuation_test_ce':float(refbase.mean()),'units':rows,
                      'immediate_low_cost_count':sum(row['immediate_test_ce_increase']<=.002 for row in rows),
                      'refit_low_cost_count':sum(row['refit_test_ce_increase_vs_refit_continuation']<=.002 for row in rows),
                      'threshold':.002,'refit_epochs':2,'fit_only_diagnostic_training':ledger.record(),'minibatch_sha256':a.digest(np.concatenate(shared))}
        print(stem,'immediate',result[stem]['immediate_low_cost_count'],'after_refit',result[stem]['refit_low_cost_count'],flush=True)
    jsave(target,{'classification':'post-training evaluator diagnostic; individual deletions cannot be combined additively; no selection',
                  'seconds':time.perf_counter()-start,'runs':result})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--stage',default='pilot');args=p.parse_args();main(args.stage)
