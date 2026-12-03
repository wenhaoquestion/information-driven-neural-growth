"""Independent saved-record verification; no learning or predictive evaluation."""
import os,sys
sys.dont_write_bytecode=True
for k in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import hashlib,json,pathlib
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1];STAGE=HERE.parent/'stage_a';RAW=STAGE/'raw'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
freeze=read(RAW/'freeze.json');checked=[]
for name,h in freeze['source_sha256'].items():assert sha(STAGE/'code'/name)==h;checked.append(name)
assert sha(ROOT/'code/adaptive.py')==freeze['prior_code_sha256']
assert sha(ROOT/'data/optdigits.tra')==freeze['train_sha256']
assert sha(ROOT/'data/split.json')==freeze['split_sha256']
assert sha(STAGE/'PROTOCOL.md')==freeze['protocol_sha256']
summary=read(RAW/'regression_summary.json');seen=[]
for row in summary:
    seed=row['seed'];stem=f'adaptive_full_{seed}';orig=read(RAW/(stem+'_original_regression.json'));cache=read(RAW/(stem+'_cached_regression.json'));prior=read(ROOT/'results/pilot'/(stem+'.json'))
    assert orig['cost']==prior['cost']
    with np.load(ROOT/'results/pilot'/(stem+'.npz')) as a,np.load(RAW/(stem+'_cached_final.npz')) as b:
        assert set(a.files)==set(b.files)
        for k in a.files:np.testing.assert_array_equal(a[k],b[k])
    with np.load(ROOT/'results/pilot'/(stem+'_checkpoints.npz')) as a,np.load(RAW/(stem+'_cached_checkpoints.npz')) as b:
        assert set(a.files)==set(b.files)
        for k in a.files:np.testing.assert_array_equal(a[k],b[k])
    for e0,e1,e2 in zip(prior['events'],orig['events'],cache['events'],strict=True):
        for k in ['action','selected_order','width_before','width_after','start_model_sha256','start_step','end_step']:assert e0[k]==e1[k]==e2[k]
        i=e0['selected_order'];assert e0['candidates'][i]['changed_ids']==e2['candidates'][i]['changed_ids'];assert e0['candidates'][i]['model_sha256']==e2['candidates'][i]['model_sha256']
    assert cache['cost']['total_work']==row['cached_common_work']
    assert orig['cost']['total_work']+row['original_common_correction']==row['original_common_work']
    seen.append(seed)
assert seen==freeze['seeds']
numerics={}
for name,count in [('endpoint_numerics',78),('predecision_numerics',72),('adversarial_numerics',6)]:
    rows=read(RAW/(name+'.json'));assert len(rows)==count
    for r in rows:
        assert r['selected_sets_equal'] and r['old_order']==r['returned_cached_order']
        assert r['max_per_example_error']<=r['diagnostic'].get('tolerance',1e-12)
        assert r['max_score_error']<=r['diagnostic'].get('tolerance',1e-12)
    numerics[name]=dict(count=count,max_per_example_error=max(r['max_per_example_error'] for r in rows),max_score_error=max(r['max_score_error'] for r in rows),fallback_count=sum(r['diagnostic']['path']!='cached' for r in rows))
timing={}
for name,count in [('controller_timing',18),('micro_timing',20)]:
    rows=read(RAW/(name+'.json'));assert len(rows)==2*count
    means={arm:float(np.mean([r['seconds'] for r in rows if r['arm']==arm])) for arm in ['original','cached']}
    medians={arm:float(np.median([r['seconds'] for r in rows if r['arm']==arm])) for arm in ['original','cached']}
    timing[name]=dict(pair_count=count,mean_seconds=means,median_seconds=medians,ratio_of_mean_seconds=means['cached']/means['original'])
res=dict(freeze_hashes_verified=checked,all_six_full_states_and_checkpoints_identical_to_archives=True,all_72_structural_decisions_agree=True,numerics=numerics,timing=timing,mean_original_common_work=float(np.mean([r['original_common_work'] for r in summary])),mean_cached_common_work=float(np.mean([r['cached_common_work'] for r in summary])))
res['total_work_reduction']=1-res['mean_cached_common_work']/res['mean_original_common_work']
(HERE/'stage_a_record_audit.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
