"""Post-lock independent recomputation of frozen pilot metrics and primary contrast."""
import os,sys
sys.dont_write_bytecode=True
for k in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import hashlib,json,pathlib
import numpy as np
from scipy.stats import t
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parent;PILOT=ROOT/'results/transfer_pilot'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert (PILOT/'test_metrics.json').exists(),'Parent post-lock evaluator must complete before this audit.'
lock=read(PILOT/'evaluation_lock.json')
for category in ['runs','models']:
    for name,h in lock[category].items():assert sha(PILOT/name)==h
for name,h in lock['source_sha256'].items():assert sha(ROOT/name)==h
rows=read(PILOT/'test_metrics.json');assert len(rows)==len(lock['models'])==64
raw=np.loadtxt(ROOT/'data_provenance/pendigits.tes',delimiter=',');x=raw[:,:-1]/100;y=raw[:,-1].astype(int)
maxerr=0
for row in rows:
    with np.load(PILOT/(row['stem']+'.npz')) as f:
        z=np.tanh(x@f['p_w']+f['p_b'])@f['p_v']+f['p_c']
        shift=z-z.max(axis=1,keepdims=True);ce=float(np.mean(np.log(np.exp(shift).sum(axis=1))-shift[np.arange(len(y)),y]));acc=float(np.mean(z.argmax(axis=1)==y))
    maxerr=max(maxerr,abs(ce-row['test']['ce']));assert abs(ce-row['test']['ce'])<1e-12 and acc==row['test']['accuracy']
means={}
for arm in sorted({r['arm'] for r in rows}):
    part=[r for r in rows if r['arm']==arm];assert len(part)==8
    means[arm]={k:float(np.mean([r[k] for r in part])) for k in ['width','allocated_params','nonzero_params','work','structural_work','learner_seconds','dense_forward_proxy_per_row','inference_seconds_full_test']}
    means[arm].update(ce=float(np.mean([r['test']['ce'] for r in part])),accuracy=float(np.mean([r['test']['accuracy'] for r in part])))
seeds=sorted({r['seed'] for r in rows});diffs=[]
for seed in seeds:
    screen=next(r for r in rows if r['arm']=='screened' and r['seed']==seed);cached=next(r for r in rows if r['arm']=='cached' and r['seed']==seed)
    diffs.append(screen['test']['ce']-cached['test']['ce'])
diffs=np.array(diffs);mean=float(diffs.mean());half=float(t.ppf(.975,7)*diffs.std(ddof=1)/np.sqrt(8))
primary=dict(differences=diffs.tolist(),mean_ce_difference=mean,paired_t95=[mean-half,mean+half],quality_margin=.005,upper_below_margin=bool(mean+half<.005),structural_ratio_of_means=means['screened']['structural_work']/means['cached']['structural_work'],total_work_ratio_of_means=means['screened']['work']/means['cached']['work'],width_difference=means['screened']['width']-means['cached']['width'])
misses=[];shadow_count=0;excluded=0
for p in sorted((ROOT/'results/transfer_shadows').glob('screened_*.json')):
    r=read(p)
    for e in r['events']:
        scr=e['screen'];shadow_count+=1;excluded+=len(scr['excluded_beneficial_orders'])
        if scr['missed_full_winner']:
            winner=next(v for v in scr['shadow_all_final'] if v['order']==scr['shadow_full_winner_order']);chosen=next(v for v in scr['shadow_all_final'] if v['order']==e['selected_order'])
            misses.append(dict(seed=r['seed'],event=e['event'],epoch=e['epoch'],omitted_kind=winner['kind'],omitted_width=winner['width'],selected_kind=chosen['kind'],selected_width=chosen['width'],objective_regret=chosen['score']-winner['score'],ce_regret=chosen['ce']-winner['ce']))
# Reconstruct every rate and q selection using development summaries only.
tuning=[]
for name in ['transfer_development','transfer_development_extension']:tuning+=read(ROOT/'results'/name/'summary.json')
selected=read(ROOT/'configs/selected_transfer_rates.json')
for arm,record in selected.items():
    candidates=[]
    for lr in [.001,.003,.01,.03]:
        subset=[r['ce'] for r in tuning if r['arm']==arm and r['lr']==lr];assert len(subset)==2;candidates.append((float(np.mean(subset)),lr))
    assert min(candidates)==(record['mean_development_ce'],record['lr'])
dev=read(ROOT/'results/development/summary.json');base=[r for r in dev if r['arm']=='cached'];acceptable=[]
for q in [1,2]:
    part=[r for r in dev if r['arm']==f'q{q}'];diff=float(np.mean([r['ce'] for r in part])-np.mean([r['ce'] for r in base]));ratio=float(np.mean([r['structural_work'] for r in part])/np.mean([r['structural_work'] for r in base]))
    if diff<=.005 and ratio<=.85:acceptable.append(q)
assert min(acceptable)==read(ROOT/'configs/selected_screen.json')['q']==1
result=dict(checked_locked_models=64,max_recomputed_ce_error=maxerr,test_rows=len(y),means=means,primary=primary,shadow_decisions=shadow_count,excluded_beneficial_candidates=excluded,full_winner_misses=misses,all_rate_and_q_choices_independently_reconstructed=True,scope='Post-lock verification of already evaluated models; not new experimental replicates or tuning.')
(HERE/'final_evaluation_audit.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
