"""Prespecified non-test probability and physical-unit diagnostics of saved models."""
import os,sys
for k in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
sys.dont_write_bytecode=True
import argparse,copy,hashlib,json,math,pathlib,resource,time,traceback
import numpy as np
import kernel as a
ROOT=pathlib.Path(__file__).resolve().parents[1];EXP=ROOT.parents[1];PROJECT=EXP.parent
CONTROL=PROJECT/'research/continuous_20261012';RAW=ROOT/'raw';START=time.perf_counter()
SEEDS=list(range(20112200,20112208));RECOVERY_SEEDS=SEEDS[:2]

def guard():
    assert not (CONTROL/'STOP.json').exists(),'Human STOP override present'
    assert read(CONTROL/'CONTROL.json')['mode']=='active','Research is not active'
    assert time.perf_counter()-START<1800,'30-minute invocation limit'
    assert sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file())<1024**3,'1 GiB artifact limit'
def permitted(p):
    p=pathlib.Path(p);assert p.suffix!='.tes' and p.name!='test_metrics.json',p
    return p
def read(p):return json.loads(permitted(p).read_text())
def sha(p):return hashlib.sha256(permitted(p).read_bytes()).hexdigest()
def save(p,v):pathlib.Path(p).write_text(json.dumps(v,indent=2,allow_nan=False))
def state(path):
    with np.load(permitted(path)) as f:
        s={g:{k:f[f'{g}_{k}'].copy() for k in ['w','b','v','c']} for g in ['p','m','v','age']}
        for k in ['ids','born']:s[k]=f[k].copy()
        for k in ['next_id','step']:s[k]=int(f[k])
    return s
def save_state(path,s):
    out={f'{g}_{k}':v for g in ['p','m','v','age'] for k,v in s[g].items()}
    out.update({k:np.asarray(s[k]) for k in ['ids','born','next_id','step']})
    np.savez_compressed(path,**out)
def datasets():
    split=read(EXP/'round2/configs/pendigits_split.json');p=EXP/'round2/data_provenance/pendigits.tra'
    assert sha(p)==split['source_sha256'];raw=np.loadtxt(permitted(p),delimiter=',');x=raw[:,:-1]/100;y=raw[:,-1].astype(int)
    fit=np.array(split['parts'][0]);dev=np.array(split['parts'][2]);assert not set(fit)&set(dev)
    return (x[fit],y[fit]),(x[dev],y[dev])
def logits_work(s,n):
    d,h=s['p']['w'].shape;c=s['p']['c'].size
    return int(2*n*(d*h+h*c)+2*n*h+n*c)
def ce_work(s,n):return logits_work(s,n)+n*(4*s['p']['c'].size+3)
def logits(s,x):return np.tanh(x@s['p']['w']+s['p']['b'])@s['p']['v']+s['p']['c']
def ce_eval(s,x,y,ledger,key):
    z=logits(s,x);shift=z-z.max(1,keepdims=True);loss=np.log(np.exp(shift).sum(1))-shift[np.arange(len(y)),y]
    ledger.add(key,ce_work(s,len(y))+len(y)*s['p']['c'].size+len(y),len(y))
    return loss,{'ce':float(loss.mean()),'accuracy':float((z.argmax(1)==y).mean())}

def cohort():
    bypath={}
    for seed in SEEDS:
        for arm in ['screened','cached','grow_only']:
            p=EXP/f'round2/results/transfer_pilot/{arm}_{seed}_lr0.01.json'
            bypath[str(p)]={'seed':seed,'labels':[arm],'run':str(p),'model':str(p.with_suffix('.npz')),'dynamic':True}
    requests=read(EXP/'round3/results/pilot/freeze.json')['requests']
    for r in requests:
        if r['label'] not in ['scratch_screened','scratch_cached','scratch_grow_only','fixed16','grid_primary']:continue
        assert r['seed'] in SEEDS
        p=EXP/'round3/results/pilot'/(r['stem']+'.json')
        if str(p) in bypath:bypath[str(p)]['labels'].append(r['label'])
        else:bypath[str(p)]={'seed':r['seed'],'labels':[r['label']],'run':str(p),'model':str(p.with_suffix('.npz')),'dynamic':False}
    rows=[]
    for p,row in sorted(bypath.items()):
        r=read(p);row['stem']=pathlib.Path(p).stem;row['id']=('r2_' if row['dynamic'] else 'r3_')+row['stem']
        row['width']=r['width'];row['config']=r['config'];row['end_epoch']=60 if row['dynamic'] else r['end_epoch']
        row['terminal_lr']=r['lr'] if row['dynamic'] else r['epochs'][-1]['lr']
        row['run_sha256']=sha(p);row['model_sha256']=sha(row['model']);row['final_model_sha256']=r['final_model_sha256']
        rows.append(row)
    assert sum(len(r['labels']) for r in rows)==8*len(SEEDS)
    return rows

def freeze():
    guard();assert not (RAW/'freeze.json').exists(),'Preserve existing freeze'
    rows=cohort();recovery=[r for r in rows if r['seed'] in RECOVERY_SEEDS and any(l in r['labels'] for l in ['screened','scratch_screened'])]
    assert len(recovery)==4 and sum(r['width'] for r in recovery)==64
    sources={str(p):sha(p) for p in sorted((ROOT/'code').glob('*.py'))}
    files=[ROOT/'PROTOCOL.md',EXP/'round2/data_provenance/pendigits.tra',EXP/'round2/configs/pendigits_split.json',EXP/'round3/results/pilot/freeze.json']
    save(RAW/'freeze.json',{'cohort':rows,'recovery_model_ids':[r['id'] for r in recovery],'seeds':SEEDS,
        'recovery_seeds':RECOVERY_SEEDS,'ece_edges':np.linspace(0,1,11).tolist(),'sources':sources,
        'input_hashes':{str(p):sha(p) for p in files},'purpose':'historical training/development diagnostics only',
        'budget_seconds':1800,'artifact_limit_bytes':1024**3,'recovery_expected_seconds':30,
        'recovery_expected_branches':68,'recovery_terminal_rates':{r['id']:r['terminal_lr'] for r in recovery}})
    print('frozen',len(rows),'unique models;64 labelled records;68 recovery branches',flush=True)
def verified_freeze():
    f=read(RAW/'freeze.json')
    for p,h in f['sources'].items():assert sha(p)==h,('source changed',p)
    for p,h in f['input_hashes'].items():assert sha(p)==h,('input changed',p)
    return f

def quality(s,x,y,ledger,key):
    n=len(y);c=s['p']['c'].size;z=logits(s,x);shift=z-z.max(1,keepdims=True)
    exp=np.exp(shift);den=exp.sum(1,keepdims=True);p=exp/den;loss=np.log(den[:,0])-shift[np.arange(n),y]
    prediction=z.argmax(1);correct=prediction==y;confidence=p.max(1)
    brier=np.sum((p-np.eye(c)[y])**2,axis=1);ordered=np.sort(z,axis=1);pred_margin=ordered[:,-1]-ordered[:,-2]
    other=z.copy();other[np.arange(n),y]=-np.inf;true_margin=z[np.arange(n),y]-other.max(1)
    bins=np.minimum((confidence*10).astype(int),9);reliability=[]
    for i in range(10):
        mask=bins==i;cnt=int(mask.sum())
        reliability.append({'bin':i,'lower':i/10,'upper':(i+1)/10,'count':cnt,
            'accuracy':float(correct[mask].mean()) if cnt else None,'confidence':float(confidence[mask].mean()) if cnt else None,
            'ce':float(loss[mask].mean()) if cnt else None})
    out={'n':n,'ce':float(loss.mean()),'accuracy':float(correct.mean()),'brier':float(brier.mean()),
        'confidence':float(confidence.mean()),'predicted_logit_margin':float(pred_margin.mean()),'true_logit_margin':float(true_margin.mean()),
        'ece_10':sum(b['count']/n*abs(b['accuracy']-b['confidence']) for b in reliability if b['count']),
        'reliability':reliability}
    for name,mask in [('correct',correct),('error',~correct)]:
        out[name]={'count':int(mask.sum()),'ce':float(loss[mask].mean()) if mask.any() else None,
                   'confidence':float(confidence[mask].mean()) if mask.any() else None,
                   'mean_true_logit_margin':float(true_margin[mask].mean()) if mask.any() else None}
    ledger.add(key+'_forward_probability',logits_work(s,n)+5*n*c+3*n,n)
    ledger.add(key+'_statistics',12*n*c+4*n*c*math.ceil(math.log2(c))+50*n)
    arrays={'logits':z,'probabilities':p,'ce':loss,'correct':correct,'confidence':confidence,'brier':brier,
            'predicted_logit_margin':pred_margin,'true_logit_margin':true_margin,'labels':y}
    return out,arrays

def life_history(row,r,s):
    initial=8 if row['dynamic'] else a.width(s)
    units={i:{'id':i,'born_event':0,'born_selected_epoch':0,'death_event':None,'death_selected_epoch':None} for i in range(initial)}
    active=set(units);events=[]
    for e in r.get('events',[]):
        selected=next(v for v in e['candidates'] if v['order']==e['selected_order']);changed=selected['changed_ids'];kind=selected['kind']
        if kind=='grow':
            for j in changed:
                assert j not in units;units[j]={'id':j,'born_event':e['event'],'born_selected_epoch':e['epoch'],'death_event':None,'death_selected_epoch':None};active.add(j)
        elif kind=='delete':
            for j in changed:assert j in active;units[j]['death_event']=e['event'];units[j]['death_selected_epoch']=e['epoch'];active.remove(j)
        assert len(active)==e['width_after']
        events.append({'event':e['event'],'selected_epoch':e['epoch'],'action':kind,'changed_ids':changed,'width_after':e['width_after']})
    assert active==set(map(int,s['ids']))
    final_event=len(r.get('events',[]))
    for j,u in units.items():
        u['survives']=j in active;u['lifetime_events']=(final_event if u['death_event'] is None else u['death_event'])-u['born_event']
    for j,b in zip(s['ids'],s['born']):assert units[int(j)]['born_event']==int(b)
    return {'units':list(units.values()),'events':events,'accepted_new_units':len(units)-initial,
            'deleted_units':len(units)-len(active),'final_units':len(active),'initial_units':initial}

def forward_diagnostics():
    guard();f=verified_freeze();fit,dev=datasets();rows=[];total=a.Ledger();start=time.perf_counter()
    assert not (RAW/'forward_completion.json').exists(),'Preserve forward results'
    for row in f['cohort']:
        guard();tic=time.perf_counter();assert sha(row['run'])==row['run_sha256'] and sha(row['model'])==row['model_sha256']
        s=state(row['model']);r=read(row['run']);assert a.model_digest(s)==row['final_model_sha256'];ledger=a.Ledger()
        fm,_=quality(s,*fit,ledger,'fit');dm,arrays=quality(s,*dev,ledger,'development')
        reference=r['development']['ce'] if row['dynamic'] else r['history'][-1]['ce']
        assert abs(dm['ce']-reference)<1e-12,(row['id'],dm['ce'],reference)
        life=life_history(row,r,s);ablation=[]
        for j in range(a.width(s)):
            t=a.remove(s,[j]);assert a.params(s)-a.params(t)==s['p']['w'].shape[0]+s['p']['c'].size+1
            ledger.add('removal_copy',a.copy_work(s,t));loss,met=ce_eval(t,*dev,ledger,'unit_deletion_evaluation')
            delta=loss-arrays['ce'];ledger.add('unit_difference_reduction',2*len(delta)+1)
            ablation.append({'index':j,'unit_id':int(s['ids'][j]),'born_event':int(s['born'][j]),
                'final_age_events':len(r.get('events',[]))-int(s['born'][j]),'delta_ce':float(delta.mean()),
                'deleted_ce':met['ce'],'deleted_accuracy':met['accuracy'],'delta_accuracy':met['accuracy']-dm['accuracy'],
                'allocated_after':a.params(t),'deleted_model_sha256':a.model_digest(t)})
        out={'id':row['id'],'seed':row['seed'],'labels':row['labels'],'width':a.width(s),'allocated_params':a.params(s),
             'nonzero_params':sum(int(np.count_nonzero(v)) for v in s['p'].values()),'fit':fm,'development':dm,
             'development_minus_fit':{k:dm[k]-fm[k] for k in ['ce','accuracy','brier','confidence','ece_10']},
             'unit_ablations':ablation,'life_history':life,'cost':ledger.record(),'seconds':time.perf_counter()-tic,
             'model_array_sha256':row['model_sha256'],'model_parameter_sha256':a.model_digest(s),'historical_training_work':r['cost']['total_work']}
        save(RAW/(row['id']+'_forward.json'),out);np.savez_compressed(RAW/(row['id']+'_development_arrays.npz'),**arrays)
        rows.append(out);save(RAW/'forward_records.json',rows)
        for k,v in ledger.work.items():total.add(k,v,ledger.calls.get(k,0))
    save(RAW/'forward_completion.json',{'models':len(rows),'labelled_seed_records':sum(len(r['labels']) for r in rows),
         'physical_unit_deletions':sum(len(r['unit_ablations']) for r in rows),'cost':total.record(),
         'seconds':time.perf_counter()-start,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'failures':[]})
    print('forward diagnostics complete',len(rows),'models',flush=True)

def recover():
    guard();f=verified_freeze();fit,dev=datasets();records=[];allledger=a.Ledger();start=time.perf_counter()
    assert not (RAW/'recovery_completion.json').exists(),'Preserve recovery'
    for row in f['cohort']:
        if row['id'] not in f['recovery_model_ids']:continue
        guard();s=state(row['model']);assert sha(row['model'])==row['model_sha256'];ledger=a.Ledger();branchrows=[];lossarrays={}
        source_loss,source_metric=ce_eval(s,*dev,ledger,'source_evaluation');lossarrays['source']=source_loss
        bs=[a.batches(row['seed'],epoch,len(fit[1]),row['config']['batch']) for epoch in [row['end_epoch'],row['end_epoch']+1]]
        flat=[b for epoch in bs for b in epoch];stream_sha=a.digest(np.concatenate(flat))
        np.savez_compressed(RAW/(row['id']+'_recovery_stream.npz'),indices=np.concatenate(flat),offsets=np.cumsum([0]+[len(b) for b in flat]))
        continuation_loss=None
        for unit in [None]+list(range(a.width(s))):
            guard();tic=time.perf_counter();t=copy.deepcopy(s) if unit is None else a.remove(s,[unit]);before=a.model_digest(t);cost0=ledger.total
            ledger.add('continuation_copy' if unit is None else 'removal_copy',a.copy_work(s,t))
            if unit is not None:
                keep=np.arange(a.width(s))!=unit
                for g in ['p','m','v','age']:
                    assert np.array_equal(t[g]['w'],s[g]['w'][:,keep]);assert np.array_equal(t[g]['b'],s[g]['b'][keep]);assert np.array_equal(t[g]['v'],s[g]['v'][keep])
                    assert np.array_equal(t[g]['c'],s[g]['c'])
            initial_loss,initial_metric=ce_eval(t,*dev,ledger,'branch_before_evaluation');updates=clipped=0;initial_step=t['step']
            for epoch_bs in bs:
                guard();n,c=a.train(t,*fit,epoch_bs,row['terminal_lr'],row['config'],ledger,'continuation_refit' if unit is None else 'deletion_refit');updates+=n;clipped+=c
            assert updates==len(flat) and t['step']-initial_step==len(flat)
            post_loss,post=ce_eval(t,*dev,ledger,'branch_after_evaluation')
            name='continue' if unit is None else f'delete_{unit}'
            if unit is None:continuation_loss=post_loss
            assert continuation_loss is not None
            recovery_delta=post_loss-continuation_loss;ledger.add('recovery_difference_reduction',2*len(post_loss)+1)
            branchrows.append({'branch':name,'unit_index':unit,'unit_id':None if unit is None else int(s['ids'][unit]),
               'before':initial_metric,'after':post,'immediate_delta_ce':float((initial_loss-source_loss).mean()),
               'recovered_delta_ce':float(recovery_delta.mean()),'updates':updates,'clipped':clipped,
               'stream_sha256':stream_sha,'terminal_lr':row['terminal_lr'],'initial_model_sha256':before,
               'final_model_sha256':a.model_digest(t),'allocated_params':a.params(t),'initial_step':initial_step,'final_step':t['step'],
               'work':ledger.total-cost0,'seconds':time.perf_counter()-tic})
            lossarrays[name+'_before']=initial_loss;lossarrays[name+'_after']=post_loss
            save_state(RAW/(row['id']+'_'+name+'_recovered.npz'),t)
            save(RAW/(row['id']+'_recovery_partial.json'),branchrows)
        for k in ['proposal','shadow']:ledger.add(k,0)
        out={'id':row['id'],'seed':row['seed'],'labels':row['labels'],'source':source_metric,'width':a.width(s),
            'absolute_epoch_streams':[row['end_epoch'],row['end_epoch']+1],'terminal_lr':row['terminal_lr'],
            'stream_sha256':stream_sha,'branches':branchrows,'cost':ledger.record(),'continuation_charged_once':True}
        save(RAW/(row['id']+'_recovery.json'),out);np.savez_compressed(RAW/(row['id']+'_recovery_losses.npz'),**lossarrays)
        records.append(out);save(RAW/'recovery_records.json',records)
        for k,v in ledger.work.items():allledger.add(k,v,ledger.calls.get(k,0))
        print('recovered',row['id'],len(branchrows),'branches',flush=True)
    save(RAW/'recovery_completion.json',{'models':len(records),'branches':sum(len(r['branches']) for r in records),
        'cost':allledger.record(),'seconds':time.perf_counter()-start,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'failures':[]})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','forward','recovery']);args=p.parse_args()
    try:{'freeze':freeze,'forward':forward_diagnostics,'recovery':recover}[args.stage]()
    except Exception as e:
        save(RAW/(args.stage+'_failure.json'),{'error':repr(e),'traceback':traceback.format_exc(),'seconds':time.perf_counter()-START});raise
