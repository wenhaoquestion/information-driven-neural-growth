"""Independent reconstruction of saved Stage B decisions, states, locks and costs."""
import os,sys
sys.dont_write_bytecode=True
for k in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import collections,hashlib,json,pathlib
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parent

def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def winner(rows,cfg):
    base=np.asarray(rows[0]['losses']);out=[]
    for row in rows:
        gain=base-np.asarray(row['losses']);m=float(gain.mean());se=float(gain.std(ddof=1)/np.sqrt(len(gain)))
        ok=row['kind']=='continue' or (row['kind']=='grow' and m>cfg['growth_margin']+cfg['se_multiplier']*se) or (row['kind']=='delete' and -m<=cfg['deletion_tolerance'])
        score=float(np.asarray(row['losses']).mean())+cfg['width_penalty']*row['width']
        assert row['eligible']==ok and abs(row['score']-score)<1e-12
        if ok:out.append((score,row['width'],row['order']))
    return min(out)[2]

stages=sys.argv[1:] or [p.name for p in sorted((ROOT/'results').iterdir()) if p.is_dir() and (p/'completion.json').exists()]
report=[];allrows={}
for stage in stages:
    folder=ROOT/'results'/stage;freeze=read(folder/'freeze.json');summary=read(folder/'summary.json');completion=read(folder/'completion.json')
    for name,h in freeze['source_sha256'].items():assert sha(folder/'sources'/name)==h
    assert sha(ROOT/'configs'/f"{freeze['task']}_split.json")==freeze['split_sha256']
    expected={(seed,arm,rate) for seed in freeze['seeds'] for arm in freeze['arms'] for rate in freeze['rates']}
    found=set();fixed_cost_seeds=set();n_events=0;n_screened=0;n_missed=0;n_beneficial=0;n_dropped=0;n_shadow=0
    for rr in summary:
        r=read(folder/(rr['stem']+'.json'));seed=r['seed'];arm=r['arm'];rate=r['lr'];key=(seed,arm,None if freeze['rates']==[None] else rate)
        if arm!='fixed32_cost':assert key in expected and key not in found;found.add(key)
        else:
            assert freeze['stage']=='transfer_pilot' and r['cost']['total_work']<=r['work_cap']
            assert seed not in fixed_cost_seeds;fixed_cost_seeds.add(seed)
        assert r['cost']['total_work']==sum(r['cost']['work'].values())==rr['work']
        assert r['structural_work']==sum(v for k,v in r['cost']['work'].items() if k not in ['fit','initialization','monitor'])
        with np.load(folder/(rr['stem']+'.npz')) as f:
            h=f['p_b'].size;d=f['p_w'].shape[0];c=f['p_c'].size
            assert h==r['width'] and f['p_w'].shape==(d,h) and f['p_v'].shape==(h,c)
            assert sum(f['p_'+k].size for k in ['w','b','v','c'])==r['params']
            assert sum(np.count_nonzero(f['p_'+k]) for k in ['w','b','v','c'])==r['nonzero_params']
            for g in ['p','m','v','age']:
                for k in ['w','b','v','c']:assert f[g+'_'+k].shape==f['p_'+k].shape and np.isfinite(f[g+'_'+k]).all()
            actual=hashlib.sha256(b''.join(np.ascontiguousarray(f['p_'+k]).tobytes() for k in sorted(['w','b','v','c']))).hexdigest();assert actual==r['final_model_sha256']
        branch=collections.Counter();shadowbranch=collections.Counter()
        with np.load(folder/(rr['stem']+'_checkpoints.npz')) as cps:
            for event in r['events']:
                if 'selected_order' not in event:continue
                n_events+=1;assert winner(event['candidates'],r['config'])==event['selected_order']
                chosen=[x for x in event['candidates'] if x['order']==event['selected_order']][0]
                cp_hash=hashlib.sha256(b''.join(np.ascontiguousarray(cps[f"e{event['epoch']}_{k}"]).tobytes() for k in sorted(['w','b','v','c']))).hexdigest();assert cp_hash==chosen['model_sha256']
                scr=event['screen']
                if scr:
                    n_screened+=1;n_dropped+=len(scr['screened_out_orders'])
                    rank=sorted(scr['midpoint'][1:],key=lambda x:(np.mean(x['losses'])+r['config']['width_penalty']*x['width'],x['width'],x['order']))
                    assert [0]+[x['order'] for x in rank[:scr['keep']]]==scr['survivor_orders']
                    mid={x['order']:x for x in scr['midpoint']}
                    for row in mid.values():branch['branch_'+row['kind']]+=row['fit_work']
                    for row in event['candidates']:branch['branch_'+row['kind']]+=row['fit_work']-mid[row['order']]['fit_work']
                    if 'shadow_all_final' in scr:
                        n_shadow+=1
                        w=winner(scr['shadow_all_final'],r['config']);assert w==scr['shadow_full_winner_order']
                        missed=w not in scr['survivor_orders'];assert missed==scr['missed_full_winner'];n_missed+=missed
                        cs=scr['shadow_all_final'][0]['score'];benefit=[]
                        for row in scr['shadow_all_final']:
                            if row['order'] not in scr['survivor_orders']:
                                shadowbranch['branch_'+row['kind']]+=row['fit_work']-mid[row['order']]['fit_work']
                                if row['eligible'] and row['score']<cs:benefit.append(row['order'])
                        assert benefit==scr['excluded_beneficial_orders'];n_beneficial+=len(benefit)
                else:
                    for row in event['candidates']:branch['branch_'+row['kind']]+=row['fit_work']
        for k,v in branch.items():assert r['cost']['work'][k]==v
        for k,v in shadowbranch.items():assert r['shadow_cost']['work'][k]==v
        allrows[(stage,seed,arm,rate)]=r
    assert expected==found and completion['completed']==len(summary) and completion['failures']==[]
    if freeze['stage']=='transfer_pilot':
        assert fixed_cost_seeds==set(freeze['seeds'])
        for seed in fixed_cost_seeds:
            screen=next(v for (ss,sd,arm,rate),v in allrows.items() if ss==stage and sd==seed and arm=='screened')
            fixed=next(v for (ss,sd,arm,rate),v in allrows.items() if ss==stage and sd==seed and arm=='fixed32_cost')
            assert fixed['work_cap']==screen['cost']['total_work']
    locks=0
    if (folder/'evaluation_lock.json').exists():
        lock=read(folder/'evaluation_lock.json')
        for category in ['runs','models']:
            for name,h in lock[category].items():assert sha(folder/name)==h;locks+=1
    report.append(dict(stage=stage,runs=len(summary),adaptive_decisions=n_events,screened_decisions=n_screened,dropped_candidates=n_dropped,shadow_decisions=n_shadow,missed_shadow_winners=n_missed,excluded_beneficial_candidates=n_beneficial,frozen_snapshot_hashes_verified=True,evaluation_lock_files_verified=locks))
# Paired Optical shadow diagnostic retains selected trajectory and exact ledger.
paired=0
for (stage,seed,arm,lr),shadow in allrows.items():
    if stage in ['shadows','transfer_shadows']:
        prod=allrows.get(('development' if stage=='shadows' else 'transfer_pilot',seed,arm,lr))
        if prod:
            assert prod['final_model_sha256']==shadow['final_model_sha256'] and prod['cost']==shadow['cost'];paired+=1
original_cached_pairs=0
for (stage,seed,arm,lr),orig in allrows.items():
    if arm=='original':
        cached=allrows.get((stage,seed,'cached',lr))
        if cached:
            assert orig['final_model_sha256']==cached['final_model_sha256']
            assert [(e['action'],e.get('selected_order'),e['width_after']) for e in orig['events']]==[(e['action'],e.get('selected_order'),e['width_after']) for e in cached['events']]
            original_cached_pairs+=1
res=dict(stages=report,paired_shadow_production_matches=paired,paired_original_cached_matches=original_cached_pairs,total_saved_runs=sum(x['runs'] for x in report))
(HERE/'saved_stage_b_audit.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
