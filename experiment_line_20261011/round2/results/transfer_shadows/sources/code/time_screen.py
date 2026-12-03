"""Alternating implementation timing on existing development seeds; no new evidence."""
import os
for key in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS']:os.environ[key]='1'
import argparse,json,pathlib,time
import numpy as np
from run_study import ROOT,get_data
import controller as a

def main():
    out=ROOT/'results/screen_timing'
    out.mkdir(exist_ok=False);fit,gate,dev=get_data('optical');q=json.loads((ROOT/'configs/selected_screen.json').read_text())['q']
    rows=[];start=time.perf_counter()
    freeze={'seeds':[20111000,20111001],'repeats':3,'q':q,'lr':.003,'classification':'implementation timing repetition, not new scientific seeds','order':'alternate cached-screened and screened-cached by seed/repeat'}
    (out/'freeze.json').write_text(json.dumps(freeze,indent=2))
    for seed in freeze['seeds']:
        expected={r['arm']:r['model_sha256'] for r in json.loads((ROOT/'results/development/summary.json').read_text()) if r['seed']==seed}
        for rep in range(3):
            order=['cached','screened'] if (seed+rep)%2==0 else ['screened','cached']
            for arm in order:
                cfg={'rank_mode':'cached','screen_keep':q if arm=='screened' else 0,'shadows':False,'deadline_seconds':120}
                r,s,cp=a.run(seed,'adaptive_full',.003,*fit,*gate,cfg)
                assert r['final_model_sha256']==expected[f'q{q}' if arm=='screened' else 'cached']
                rows.append({'seed':seed,'repeat':rep,'arm':arm,'order':order,'seconds':r['learner_seconds'],'work':r['cost']['total_work'],'model_sha256':r['final_model_sha256']})
    (out/'timings.json').write_text(json.dumps(rows,indent=2));means={arm:float(np.mean([r['seconds'] for r in rows if r['arm']==arm])) for arm in ['cached','screened']}
    (out/'summary.json').write_text(json.dumps({'classification':freeze['classification'],'pairs':6,'mean_seconds':means,'time_reduction_fraction':1-means['screened']/means['cached'],'whole_seconds':time.perf_counter()-start},indent=2))
    print(json.dumps(means,indent=2))
if __name__=='__main__':main()
