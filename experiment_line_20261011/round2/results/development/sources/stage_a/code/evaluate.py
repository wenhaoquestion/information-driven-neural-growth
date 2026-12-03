"""Stage A saved-state numerical audit and paired implementation regression."""
import os
for key in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ[key]='1'
import copy,hashlib,json,pathlib,time,resource,platform,traceback
import numpy as np
import adaptive_original as old
import cached_adaptive as cached
import cached_rank as cr
ROOT=pathlib.Path(__file__).resolve().parents[1]
PRIOR=ROOT.parents[1]
OUT=ROOT/'raw'
SEEDS=list(range(10112000,10112006))
CFG=dict(old.DEFAULT)
START=time.perf_counter()

def save(p,obj):p.write_text(json.dumps(obj,indent=2))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def data():
    raw=np.loadtxt(PRIOR/'data/optdigits.tra',delimiter=',')
    split=json.loads((PRIOR/'data/split.json').read_text())
    return [(raw[split[k],:64]/16,raw[split[k],64].astype(int)) for k in ['fit_ids','structure_ids','development_ids']]
def load_state(p):
    with np.load(p) as f:
        s={g:{k:f[f'{g}_{k}'].copy() for k in ['w','b','v','c']} for g in ['p','m','v','age']}
        for k in ['ids','born']:s[k]=f[k].copy()
        for k in ['next_id','step']:s[k]=int(f[k])
    return s
def save_state(p,s):
    arrays={f'{g}_{k}':v for g in ['p','m','v','age'] for k,v in s[g].items()}
    arrays.update({k:np.asarray(s[k]) for k in ['ids','born','next_id','step']})
    np.savez_compressed(p,**arrays)
def state_equal(s,t):
    return all(np.array_equal(s[g][k],t[g][k]) for g in ['p','m','v','age'] for k in s[g]) and all(np.array_equal(s[k],t[k]) for k in ['ids','born','next_id','step'])
def actions(r):
    return [(e['action'],e['selected_order'],e['width_after'],e['candidates'][e['selected_order']]['changed_ids'],e['start_model_sha256'],e['candidates'][e['selected_order']]['model_sha256']) for e in r['events']]

def compare_rank(name,s,x,y,event):
    lo=old.Ledger();lc=old.Ledger();diag=[]
    ranked_o,base_o=cr._LEGACY_RANK(s,x,y,event,CFG,lo)
    ranked_c,base_c=cr.rank_units_cached(s,x,y,event,CFG,lc,diag)
    h=np.tanh(x@s['p']['w']+s['p']['b']);z=h@s['p']['v']+s['p']['c']
    units=[]
    for _,j,_ in ranked_o:
        losses_o=old.losses(old.remove(s,[j]),x,y)
        losses_c=cr.stable_ce(z-h[:,j,None]*s['p']['v'][j,None,:],y)
        units.append({'index':j,'old_score':float((losses_o-base_o).mean()),
                      'raw_cached_score':float((losses_c-base_c).mean()),
                      'max_per_example_error':float(np.max(np.abs(losses_o-losses_c)))})
    tolerance=diag[0].get('tolerance',1e-12)
    max_error=max([u['max_per_example_error'] for u in units]+[float(np.max(np.abs(base_o-base_c)))])
    max_score=max([abs(u['old_score']-u['raw_cached_score']) for u in units]+[0.])
    ro=[r[1] for r in ranked_o];rc=[r[1] for r in ranked_c]
    counts=sorted(set(min(k,len(ro),old.width(s)-CFG['min_width']) for k in CFG['deletion'])-{0})
    selected_equal=all(ro[:k]==rc[:k] for k in counts)
    assert max_error<=tolerance,(name,max_error,tolerance)
    assert max_score<=tolerance,(name,max_score,tolerance)
    assert ro==rc and selected_equal,(name,ro,rc)
    # Independently verify the common old work formula against actual ledger.
    assert cr.old_common_work(s,len(y),len(ro))==lo.total+cr.old_extra_work(s,len(y),len(ro))
    return {'name':name,'event':event,'width':old.width(s),'units':units,
            'max_per_example_error':max_error,'max_score_error':max_score,
            'old_order':ro,'returned_cached_order':rc,'selected_sets_equal':selected_equal,
            'old_legacy_work':lo.total,'old_common_work':cr.old_common_work(s,len(y),len(ro)),
            'cached_common_work':lc.total,'diagnostic':diag[0]}

def endpoint_audits(fit):
    reports=[]
    for seed in SEEDS:
        stem=f'adaptive_full_{seed}';r=json.loads((PRIOR/'results/pilot'/(stem+'.json')).read_text())
        ids=list(range(CFG['initial_width']));born=[0]*len(ids)
        with np.load(PRIOR/'results/pilot'/(stem+'_checkpoints.npz')) as f:
            for event in range(13):
                if event:
                    e=r['events'][event-1];row=e['candidates'][e['selected_order']]
                    if row['kind']=='grow':
                        ids+=row['changed_ids'];born += [event]*len(row['changed_ids'])
                    elif row['kind']=='delete':
                        keep=[i for i,j in enumerate(ids) if j not in row['changed_ids']]
                        ids=[ids[i] for i in keep];born=[born[i] for i in keep]
                s=old.init(seed,len(ids));s['p']={k:f[f'e{5*event}_{k}'].copy() for k in ['w','b','v','c']}
                s['ids']=np.array(ids);s['born']=np.array(born)
                reports.append(compare_rank(f'archived_endpoint_{seed}_e{5*event}',s,*fit,event))
    save(OUT/'endpoint_numerics.json',reports)
    return reports

def adversarial():
    rng=np.random.default_rng(4321);x=rng.normal(size=(31,6));y=rng.integers(0,4,31)
    report=[]
    for name in ['random','identical_units','near_tied_units','zero_outgoing','large_logits','cancellation']:
        s=old.init(771,8,d=6,c=4)
        if name in ['identical_units','near_tied_units']:
            s['p']['w'][:,1]=s['p']['w'][:,0];s['p']['b'][1]=s['p']['b'][0];s['p']['v'][1]=s['p']['v'][0]
            if name=='near_tied_units':s['p']['v'][1,0]+=1e-13
        if name=='zero_outgoing':s['p']['v'][:2]=0
        if name=='large_logits':s['p']['v']*=1e4;s['p']['c']+=np.array([1e5,-1e5,1e4,-1e4])
        if name=='cancellation':
            s['p']['w'][:,1]=s['p']['w'][:,0];s['p']['v'][0]=[1e12,-1e12,1e12,-1e12];s['p']['v'][1]=-s['p']['v'][0]
        save_state(OUT/(f'adversarial_{name}.npz'),s)
        report.append(compare_rank(name,s,x,y,3))
    np.savez_compressed(OUT/'adversarial_data.npz',x=x,y=y)
    # Meaningful state-slicing check: nonzero distinct moments and ages.
    s=old.init(8,8,d=6,c=4)
    for g in ['m','v','age']:
        for k in s[g]:s[g][k][...] = np.arange(s[g][k].size).reshape(s[g][k].shape)+1
    s['ids']=np.arange(30,38);s['born']=np.arange(8)
    t=old.remove(s,[1,3,6]);keep=np.array([0,2,4,5,7])
    for g in ['p','m','v','age']:
        assert np.array_equal(t[g]['w'],s[g]['w'][:,keep])
        assert np.array_equal(t[g]['b'],s[g]['b'][keep])
        assert np.array_equal(t[g]['v'],s[g]['v'][keep,:])
        assert np.array_equal(t[g]['c'],s[g]['c'])
        assert not any(np.shares_memory(t[g][k],s[g][k]) for k in t[g])
    assert np.array_equal(t['ids'],s['ids'][keep]) and np.array_equal(t['born'],s['born'][keep])
    original_logits,h,_=old.forward(s,x);deleted_logits=old.forward(t,x)[0]
    error=float(np.max(np.abs(deleted_logits-(original_logits-h[:,[1,3,6]]@s['p']['v'][[1,3,6]]))))
    assert error<1e-12
    save(OUT/'adversarial_numerics.json',report)
    save(OUT/'slicing_check.json',{'all_parameter_optimizer_age_slices_exact':True,'no_array_aliases':True,'logit_error':error,'allocated_before':old.params(s),'allocated_after':old.params(t)})
    return report

def regressions(fit,gate,dev):
    reports=[];pre=[];all_diag=[];last_state=None
    for seed in SEEDS:
        stem=f'adaptive_full_{seed}';saved=load_state(PRIOR/'results/pilot'/(stem+'.npz'))
        archived=json.loads((PRIOR/'results/pilot'/(stem+'.json')).read_text())
        capture=[]
        def capture_rank(s,x,y,event,cfg,ledger):
            capture.append((event,copy.deepcopy(s)))
            return cr._LEGACY_RANK(s,x,y,event,cfg,ledger)
        old.rank_units=capture_rank
        original,s_o,cp_o=old.run(seed,'adaptive_full',.003,*fit,*gate,CFG)
        old.rank_units=cr._LEGACY_RANK
        assert state_equal(s_o,saved) and actions(original)==actions(archived)
        assert original['cost']==archived['cost']
        save(OUT/(stem+'_original_regression.json'),original)
        original_common_correction=0
        for event,s in capture:
            path=OUT/f'predecision_{seed}_event{event}.npz';save_state(path,s)
            pre.append(compare_rank(path.stem,s,*fit,event))
            original_common_correction+=cr.old_extra_work(s,len(fit[1]),len(np.flatnonzero(event-s['born']>=CFG['probation'])))
            last_state=s
        diag=[]
        cached.rank_units=lambda s,x,y,event,cfg,ledger:cr.rank_units_cached(s,x,y,event,cfg,ledger,diag)
        new,s_c,cp_c=cached.run(seed,'adaptive_full',.003,*fit,*gate,CFG)
        assert state_equal(s_o,s_c) and actions(original)==actions(new)
        assert all(np.array_equal(cp_o[k],cp_c[k]) for k in cp_o)
        save(OUT/(stem+'_cached_regression.json'),new);save_state(OUT/(stem+'_cached_final.npz'),s_c)
        np.savez_compressed(OUT/(stem+'_cached_checkpoints.npz'),**cp_c)
        all_diag.append({'seed':seed,'events':diag})
        reports.append({'seed':seed,'archived_final_full_state_equal':True,'old_cached_full_state_equal':True,
                        'every_checkpoint_equal':True,'all_structural_decisions_equal':True,
                        'final_model_sha256':old.model_digest(s_c),'width':old.width(s_c),
                        'development':old.metrics(s_c,*dev),'original_legacy_work':original['cost']['total_work'],
                        'original_common_correction':original_common_correction,
                        'original_common_work':original['cost']['total_work']+original_common_correction,
                        'cached_common_work':new['cost']['total_work'],
                        'original_legacy_ablation':original['cost']['work']['ablation'],
                        'cached_common_ablation':new['cost']['work']['ablation'],
                        'fallbacks':sum(d['path']!='cached' for d in diag)})
        print('regression',seed,'all states exact','width',old.width(s_c),flush=True)
    cached.rank_units=cr.rank_units_cached
    save(OUT/'predecision_numerics.json',pre);save(OUT/'regression_summary.json',reports);save(OUT/'cached_diagnostics.json',all_diag)
    return reports,pre,last_state

def timing(fit,gate,micro_state):
    records=[];micro=[]
    # Warm both, then retain every alternating repetition.
    old.rank_units=cr._LEGACY_RANK;cached.rank_units=cr.rank_units_cached
    for module in [old,cached]:module.run(SEEDS[0],'adaptive_full',.003,*fit,*gate,CFG)
    for repeat in range(3):
        for j,seed in enumerate(SEEDS):
            assert time.perf_counter()-START<180,'between-run guard'
            order=['original','cached'] if (repeat+j)%2==0 else ['cached','original']
            for arm in order:
                module=old if arm=='original' else cached
                tic=time.perf_counter();r,s,_=module.run(seed,'adaptive_full',.003,*fit,*gate,CFG);elapsed=time.perf_counter()-tic
                records.append({'repeat':repeat,'seed':seed,'arm':arm,'order_in_pair':order.index(arm),
                                'seconds':elapsed,'learner_seconds':r['learner_seconds'],
                                'model_sha256':old.model_digest(s)})
            save(OUT/'controller_timing.json',records)
    for fn in [cr._LEGACY_RANK,cr.rank_units_cached]:
        for _ in range(2):fn(micro_state,*fit,12,CFG,old.Ledger())
    for repeat in range(20):
        order=['original','cached'] if repeat%2==0 else ['cached','original']
        for arm in order:
            fn=cr._LEGACY_RANK if arm=='original' else cr.rank_units_cached
            ledger=old.Ledger();tic=time.perf_counter();fn(micro_state,*fit,12,CFG,ledger);elapsed=time.perf_counter()-tic
            micro.append({'repeat':repeat,'arm':arm,'order_in_pair':order.index(arm),'seconds':elapsed,'work':ledger.total,'width':old.width(micro_state)})
    save(OUT/'micro_timing.json',micro)
    return records,micro

def main():
    assert not (OUT/'freeze.json').exists(),'output exists: preserve prior invocation'
    freeze={'seeds':SEEDS,'config':CFG,'lr':.003,'source_sha256':{p.name:sha(p) for p in (ROOT/'code').glob('*.py')},
            'prior_code_sha256':sha(PRIOR/'code/adaptive.py'),'train_sha256':sha(PRIOR/'data/optdigits.tra'),
            'split_sha256':sha(PRIOR/'data/split.json'),'protocol_sha256':sha(ROOT/'PROTOCOL.md'),
            'stage':'implementation regression; no new test evaluation','clock_start':time.time()}
    save(OUT/'freeze.json',freeze)
    fit,gate,dev=data();endpoints=endpoint_audits(fit);edges=adversarial()
    print('pre-learning endpoint and edge checks passed',len(endpoints),len(edges),flush=True)
    reg,pre,micro_state=regressions(fit,gate,dev)
    wall,micro=timing(fit,gate,micro_state)
    save(OUT/'completion.json',{'completed':True,'saved_endpoint_checks':len(endpoints),'adversarial_checks':len(edges),
        'predecision_checks':len(pre),'locked_seed_regressions':len(reg),'paired_controller_repetitions':18,
        'paired_micro_repetitions':20,'seconds':time.perf_counter()-START,
        'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'python':platform.python_version(),
        'numpy':np.__version__,'cpu_count':os.cpu_count(),'blas_threads':1,'failures':[]})
    print('completed',time.perf_counter()-START,flush=True)

if __name__=='__main__':
    try:main()
    except Exception as e:
        save(OUT/'failure.json',{'exception':repr(e),'traceback':traceback.format_exc(),'seconds':time.perf_counter()-START})
        raise
