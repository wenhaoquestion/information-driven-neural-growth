"""Read-only reconstruction from saved states; no optimizer/imported learner calls."""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
import csv, hashlib, json, time
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
R4=ROOT/'theory_line_20261011/round4'
OUT=R4/'results/block_orientation'
CONTROL=ROOT/'research/continuous_20261012'
assert json.loads((CONTROL/'CONTROL.json').read_text())['mode']=='active'
assert not (CONTROL/'STOP.json').exists()
START=time.perf_counter()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
summary=json.loads((OUT/'summary.json').read_text())
rows=list(csv.DictReader((OUT/'rows.csv').open()))
pairs=list(csv.DictReader((OUT/'pairs.csv').open()))
assert summary['script_sha256']==sha(R4/'code/block_orientation_diagnostic.py')=='65936941d596f98ac764e869009268e1bac553681893769eac8a57df75997511'
assert summary['protocol_sha256']==sha(R4/'BLOCK_ORIENTATION_PROTOCOL.md')=='e07ffc093fa29773a9a17f34190dc49539312b9f8400136d290a28d29db05636'
for rel,digest in summary['inputs_sha256'].items():
    assert 'sat.' not in rel and 'test' not in rel and '.tst' not in rel
    assert sha(ROOT/rel)==digest,rel
for rel,digest in summary['reference_source_sha256'].items():
    assert sha(R4.parent/'round3/reference'/rel)==digest
for rel,digest in summary['npz_sha256'].items():assert sha(OUT/rel)==digest
assert sha(R4/'code/duplicate_control_diagnostic.py')==summary['helper_sha256']
assert sha(R4/'results/duplication/summary.json')==summary['input_manifest_sha256']
maxima=defaultdict(float)
checks=Counter()
def close(name,x,y,tol=1e-9):
    err=float(np.max(np.abs(np.asarray(x)-np.asarray(y))))
    assert np.isfinite(err) and err<=tol,(name,err)
    maxima[name]=max(maxima[name],err);checks[name]+=1
    return err
def exact(name,x,y):
    assert np.array_equal(x,y),name
    checks[name]+=1
def old(x,key,h):return x[:,:h] if key=='w' else x[:h] if key in ('b','v') else x
def inc(g,h):return np.concatenate((g['w'][:,h:],g['b'][None,h:]),axis=0)
def state(z,prefix):return {g:{k:z[f'{prefix}_{g}_{k}'] for k in ('w','b','v','c')} for g in ('p','m','v','age')}
def predict(s,x,y):
    p=s['p'];hidden=np.tanh(x@p['w']+p['b']);logit=hidden@p['v']+p['c']
    shift=logit-logit.max(1,keepdims=True);exp=np.exp(shift);prob=exp/exp.sum(1,keepdims=True)
    loss=np.log(exp.sum(1))-shift[np.arange(len(y)),y]
    return logit,hidden,prob,loss
def derivative(s,x,y):
    _,h,prob,_=predict(s,x,y);prob[np.arange(len(y)),y]-=1;prob/=len(y)
    dh=(prob@s['p']['v'].T)*(1-h*h)
    return {'w':x.T@dh,'b':dh.sum(0),'v':h.T@prob,'c':prob.sum(0)}
def pref(x):return 'hadamard' if x<0 else 'source' if x>0 else 'tie'
def fwork(d,h,n):return 2*n*h*(d+10)+n*(5*h+50)
def pnum(d,h):return h*(d+11)+10
def size(d,h):return 32*pnum(d,h)+16*h
major=Counter();record_map={};datasets={};case_records=[]
datafiles={'optical':'experiment_line_20261011/data/optdigits.tra','pendigits':'experiment_line_20261011/round2/data_provenance/pendigits.tra'}
seeds={'optical':20111000,'pendigits':20112200}
for task,path in datafiles.items():
    split=json.loads((ROOT/f'experiment_line_20261011/round2/configs/{task}_split.json').read_text())
    raw=np.loadtxt(ROOT/path,delimiter=',')
    datasets[task]=(raw[:,:-1]/split['scale'],raw[:,-1].astype(int),split)

expected={(t,e,k,o,c,r) for t in datasets for e in (1,8) for k in (4,8) for o in ('source','hadamard') for c in (5.,.02) for r in ('small','inherited')}
got={(r['task'],int(r['event']),int(r['k']),r['orientation'],float(r['clip']),r['eta_name']) for r in rows}
assert len(rows)==len(got)==64 and got==expected
seen_sources=set()
for case in summary['cases']:
    assert case['status']=='completed' and case['records']==8
    name=case['case'];task=case['task'];e=case['event'];k=case['k'];h=case['source_width']
    with np.load(OUT/(name+'.npz')) as ar:z={n:ar[n] for n in ar.files}
    original=state(z,'original');d=original['p']['w'].shape[0]
    x,y,split=datasets[task]
    ti=list(datafiles).index(task)
    expected_local=np.random.default_rng(np.random.SeedSequence([20261012,ti,e,101])).choice(len(split['parts'][0]),256,replace=False)
    exact('fit_indices',z['fit_local_indices'],expected_local)
    exact('source_fit_rows',z['fit_source_rows'],np.asarray(split['parts'][0])[expected_local])
    exact('source_structure_rows',z['structure_source_rows'],np.asarray(split['parts'][1])[:512])
    xb,yb=x[z['fit_source_rows']],y[z['fit_source_rows']]
    xg,yg=x[z['structure_source_rows']],y[z['structure_source_rows']]
    with np.load(R4.parent/f'round3/results/replayed_states/{task}_{seeds[task]}_event{e}.npz') as source:
        for group in ('p','m','v','age'):
            for key in ('w','b','v','c'):exact('original_state',original[group][key],source[f'candidate0_{group}_{key}'])
        for key in ('ids','born','step','next_id'):exact('original_metadata',z['original_'+key],source['candidate0_'+key])
    lf,_,pr,bf=predict(original,xb,yb);lg,_,_,bg=predict(original,xg,yg)
    close('saved_original_fit_logits',lf,z['original_fit_logits'])
    close('saved_original_structure_logits',lg,z['original_structure_logits'])
    close('saved_before_fit_losses',bf,z['before_fit_losses'])
    close('saved_before_structure_losses',bg,z['before_structure_losses'])
    pr[np.arange(len(yb)),yb]-=1;pr/=len(yb)
    M=np.column_stack((xb,np.ones(len(yb)))).T@pr
    close('M_augmented',M,z['M_augmented'])
    go=derivative(original,xb,yb)
    for key in go:close('original_gradient',go[key],z['original_gradient_'+key])
    scale=float(np.clip(np.linalg.norm(original['p']['v'],axis=1).mean(),.05,2.))
    close('proposal_scale',scale,case['proposal']['scale'])
    close('proposal_singular_values',np.linalg.svd(M[:-1].T,compute_uv=False),case['proposal']['singular_values'])
    Q=z['Q'];H=np.ones((1,1))
    while len(H)<k:H=np.block([[H,H],[H,-H]])
    close('fixed_hadamard',Q,H/np.sqrt(k));close('Q_orthogonality',Q.T@Q,np.eye(k))
    close('outgoing_rotation',z['hadamard_outgoing'],Q.T@z['source_outgoing'])
    O=z['source_outgoing'];Oq=z['hadamard_outgoing']
    close('projector',O.T@O/scale**2,Oq.T@Oq/scale**2)
    prepared={}
    for ori in ('source','hadamard'):
        born=state(z,ori+'_before');g={a:z[ori+'_gradient_'+a] for a in ('w','b','v','c')}
        recon=derivative(born,xb,yb)
        for key in g:
            close('saved_full_gradient',g[key],recon[key])
            close('old_raw_gradient',old(g[key],key,h),go[key])
        for group in ('p','m','v','age'):
            for key in ('w','b','v','c'):
                exact('grow_retains_old_state',old(born[group][key],key,h),original[group][key])
            for key in ('w','b','v'):
                tail=born[group][key][:,h:] if key=='w' else born[group][key][h:]
                if group=='p' and key=='v':close('grow_outgoing',tail,z[ori+'_outgoing'])
                else:exact('fresh_new_state',tail,np.zeros_like(tail))
        close('initial_fit_logits',predict(born,xb,yb)[0],lf)
        close('initial_structure_logits',predict(born,xg,yg)[0],lg)
        close('outgoing_gram',z[ori+'_outgoing']@z[ori+'_outgoing'].T,scale**2*np.eye(k))
        G=inc(g,h);close('incoming_G',G,z[ori+'_G']);close('incoming_gradient_formula',G,M@z[ori+'_outgoing'].T)
        close('new_outgoing_gradient',g['v'][h:],0)
        norm=float(np.sqrt(sum(np.sum(a*a) for a in g.values())))
        prepared[ori]=(born,g,G,norm)
    close('G_rotation',prepared['hadamard'][2],prepared['source'][2]@Q)
    close('gradient_norm_pair',prepared['source'][3],prepared['hadamard'][3])
    if (task,e) not in seen_sources:
        seen_sources.add((task,e))
        major['forward']+=fwork(d,h,256)+fwork(d,h,512)
        major['gradient']+=3*fwork(d,h,256)+4*256
        major['loss']+=fwork(d,h,256)+fwork(d,h,512)+768*43
        major['matrix_product']+=2*(d+1)*256*10
    major['production_proposal']+=fwork(d,h,256)+2*256*d*10+1000*d+40*k*k
    major['proposal_supplement']+=256+d*10+3*h*10+2*h+k*10+8
    major['gradient']+=2*(3*fwork(d,h+k,256)+4*256)
    major['forward']+=2*(fwork(d,h+k,256)+fwork(d,h+k,512))
    major['loss']+=8*(fwork(d,h+k,256)+fwork(d,h+k,512)+768*43)
    major['state_copy']+=size(d,h)+9*size(d,h+k)
    major['adam']+=8*30*pnum(d,h+k)
    major['external_norm']+=2*(3*pnum(d,h+k)+4)
    major['matrix_product']+=6*k*k*10+4*100*k+2*k**3+4*(d+1)*10*k+2*(d+1)*k*k
    case_rows=[r for r in rows if r['case']==name]
    for row in case_rows:
        ori=row['orientation'];rid=row['record_id'];eta=float(row['eta']);clip=float(row['clip'])
        born,g,G,norm=prepared[ori];after=state(z,row['after_state_ref'])
        alpha=min(1.,clip/max(norm,1e-300));psi=G/(abs(G)+1e-8/alpha);F=float(np.sum(G*psi))
        close('reported_norm',norm,float(row['raw_gradient_norm']));close('reported_alpha',alpha,float(row['clip_multiplier']))
        assert (row['clipped']=='True')==(alpha<1)
        close('reported_F',F,float(row['F_epsilon']));close('saved_psi',psi,z[rid+'_psi']);close('saved_F_entries',G*psi,z[rid+'_F_entries'])
        delta={key:after['p'][key]-born['p'][key] for key in g}
        close('finite_epsilon_update',inc(delta,h)/eta,-psi)
        close('saved_new_delta',inc(delta,h)/eta,z[rid+'_new_delta_over_eta'])
        close('new_moment',inc(after['m'],h),.1*alpha*G)
        close('new_second_moment',inc(after['v'],h),.001*(alpha*G)**2)
        exact('new_incoming_age',inc(after['age'],h),np.ones_like(G,dtype=np.int64))
        close('outgoing_update',delta['v'][h:],0);close('outgoing_moment',after['m']['v'][h:],0);close('outgoing_second_moment',after['v']['v'][h:],0)
        exact('new_outgoing_age',after['age']['v'][h:],np.ones_like(after['age']['v'][h:]))
        for key in g:exact('all_ages_increment',after['age'][key],born['age'][key]+1)
        close('global_step_increment',z[row['after_state_ref']+'_step'],z[row['before_state_ref']+'_step']+1)
        full=sum(float(np.sum(g[key]*delta[key])) for key in g)/eta
        olds=sum(float(np.sum(old(g[key],key,h)*old(delta[key],key,h))) for key in g)/eta
        close('reported_full_slope',full,float(row['full_first_order_slope']));close('reported_old_slope',olds,float(row['old_first_order_slope']))
        close('slope_decomposition',full+F,olds)
        fitloss=predict(after,xb,yb)[3];gateloss=predict(after,xg,yg)[3]
        close('actual_fit_losses',fitloss,z[rid+'_fit_losses']);close('actual_structure_losses',gateloss,z[rid+'_structure_losses'])
        fit_delta=float(fitloss.mean()-bf.mean());gate_delta=float(gateloss.mean()-bg.mean())
        close('reported_fit_change',fit_delta,float(row['fit_ce_change']));close('reported_structure_change',gate_delta,float(row['structure_ce_change']))
        close('reported_observed_slope',fit_delta/eta,float(row['observed_fit_slope']))
        record_map[name,rid]={'row':row,'after':after,'z':z,'h':h,'F':F,'full':full,'old':olds,'fit':fit_delta,'structure':gate_delta,'alpha':alpha}
    case_records.append({'case':name,'source_width':h,'k':k,'singular_values':case['proposal']['singular_values'],'scale':scale})

pair_output=[]
for p in pairs:
    sr=record_map[p['case'],p['source_record']];hr=record_map[p['case'],p['hadamard_record']];h=sr['h'];z=sr['z']
    close('paired_clip',sr['alpha'],hr['alpha'])
    for group in ('p','m','v','age'):
        for key in ('w','b','v','c'):close('paired_old_'+group,old(sr['after'][group][key],key,h),old(hr['after'][group][key],key,h))
    for key in ('ids','born','step','next_id'):
        exact('paired_metadata',z[sr['row']['after_state_ref']+'_'+key],z[hr['row']['after_state_ref']+'_'+key])
    full=hr['full']-sr['full'];pred=sr['F']-hr['F'];fd=hr['fit']-sr['fit'];gd=hr['structure']-sr['structure'];eta=float(p['eta'])
    close('old_slope_cancellation',sr['old'],hr['old']);close('full_slope_cancellation',full,pred)
    for field,value in [('full_first_order_slope_difference',full),('predicted_newborn_slope_difference',pred),('fit_ce_difference',fd),('structure_ce_difference',gd),('observed_fit_slope_difference',fd/eta),('observed_minus_predicted_slope_difference',fd/eta-pred)]:
        close('reported_pair_'+field,value,float(p[field]))
    for field,value in [('first_order_preference',pred),('fit_preference',fd),('structure_preference',gd)]:assert p[field]==pref(value)
    assert (p['fit_reversal']=='True')==(pred*fd<0)
    assert (p['structure_reversal']=='True')==(pred*gd<0)
    pair_output.append({key:p[key] for key in ('case','clip','eta_name','eta','first_order_preference','fit_preference','structure_preference','fit_reversal','structure_reversal')}|{'predicted_slope_difference':pred,'observed_slope_difference':fd/eta,'small_slope_discrepancy':fd/eta-pred,'fit_ce_difference':fd,'structure_ce_difference':gd})
pairkeys={(p['case'],p['clip'],p['eta_name']) for p in pairs}
assert len(pairkeys)==len(pairs)==32
charges=Counter();calls=Counter();visits=Counter();journal_records=[];journal_pairs=[]
for line in (OUT/'journal.jsonl').read_text().splitlines():
    item=json.loads(line)
    if item['event']=='charge':
        charges[item['category']]+=item['units'];calls[item['category']]+=1;visits[item['category']]+=item['example_visits']
    elif item['event']=='record':journal_records.append(item['row'])
    elif item['event']=='pair':journal_pairs.append(item['pair'])
assert dict(charges)==summary['work'] and dict(calls)==summary['calls'] and dict(visits)==summary['example_visits']
assert sum(charges.values())==summary['total_declared_work']==191281304
for key,value in major.items():assert summary['work'][key]==value,(key,value,summary['work'][key])
assert len(journal_records)==64 and len(journal_pairs)==32
for source,table in [(journal_records,rows),(journal_pairs,pairs)]:
    for a,b in zip(source,table):assert {k:str(v) for k,v in a.items()}==b
actual=[p for p in pair_output if p['eta_name']=='inherited']
small=[p for p in pair_output if p['eta_name']=='small']
def aggregate(ps):
    return {'pairs':len(ps),'first_order_preferences':dict(Counter(p['first_order_preference'] for p in ps)),
            'fit_preferences':dict(Counter(p['fit_preference'] for p in ps)),
            'structure_preferences':dict(Counter(p['structure_preference'] for p in ps)),
            'fit_reversals':sum(p['fit_reversal']=='True' for p in ps),'structure_reversals':sum(p['structure_reversal']=='True' for p in ps),
            'max_abs_slope_discrepancy':max(abs(p['small_slope_discrepancy']) for p in ps)}
result={'status':'passed','audit_script_sha256':sha(__file__),'code_sha256':summary['script_sha256'],'protocol_sha256':summary['protocol_sha256'],
        'raw_sha256':{p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file()},'rows':64,'pairs':32,'cases':8,'source_states':4,
        'checks':dict(checks),'max_errors':dict(maxima),'independent_major_costs':dict(major),'journal_work':dict(charges),'total_declared_work':sum(charges.values()),
        'actual_rate':aggregate(actual),'small_eta':aggregate(small),'actual_rate_pairs':actual,'all_pair_results':pair_output,
        'actual_clipped_rows':{c:sum(r['clipped']=='True' for r in rows if r['clip']==c) for c in ('5.0','0.02')},
        'actual_rate_rows':[{key:r[key] for key in ('case','orientation','clip','eta','fit_ce_change','structure_ce_change')} for r in rows if r['eta_name']=='inherited'],
        'cases_metadata':case_records,'artifacts_bytes_final':sum(p.stat().st_size for p in OUT.iterdir() if p.is_file()),
        'audit_elapsed_seconds':time.perf_counter()-START,'audit_scope':'Forward and derivative reconstruction from saved states and the already exposed training-source fit/structure rows; no optimizer invocation, no training loop, no pilot outcomes, no test data. Diagnostic operation subtotal excludes this independent audit.'}
(R4/'review/BLOCK_ORIENTATION_RESULTS_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('status','rows','pairs','actual_rate','small_eta','total_declared_work','artifacts_bytes_final')},indent=2))
