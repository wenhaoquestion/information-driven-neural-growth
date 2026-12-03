"""Compare masked scores, original schedules, paired intervals and mechanism-sensitive bounds."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
import hashlib
import json
import math
import numpy as np
import check_ledgers as c
from check_ledgers import OUT,HERE,MODES,LAWS,SCENARIOS,CLOCKS,SEEDS,N,W,B,eq,near,r,f,digest
WINDOWS=r.WINDOWS;SCHED=('exclusive','base_hours','busy')
def compare(row,expected,err):
    for k,v in expected.items():
        delta=abs(float(row[k])-v);assert delta<1.5e-9,(k,delta,v,row[k]);err[k]=max(err[k],delta)

def scoped(name,l,sc):
    path=OUT/(name+'.csv')
    handle=path.open() if path.exists() else gzip.open(str(path)+'.gz','rt')
    with handle:
        for row in csv.DictReader(handle):
            if row['law']==l and row['scenario']==sc:yield row

def compatible(y):return ((y[...,None,:]<0)|(y[...,None,:]==f.STATES)).all(axis=-1)

def full_bounds(p,theta,state,y,mask,ids,latent,seed,scenario):
    support=compatible(y);eligible=support.copy()
    if scenario=='hidden_south':
        # Apply the deterministic release rule separately to each possible latent state.
        for k,ss in enumerate(f.STATES):
            pretend=np.broadcast_to(ss,latent.shape)
            visible=c.mask(seed,scenario,pretend)[W:]
            eligible[...,k]&=(mask==visible).all(axis=-1)
    lo_ids,hi_ids=MODES.index('cc'),MODES.index('oo')
    for ci,d in enumerate(CLOCKS):
        a=p[ci,hi_ids];b=p[ci,lo_ids];delta={}
        delta['joint']=np.log(b)-np.log(a);cond_a=a[...,1:3]/a[...,1:3].sum(axis=-1,keepdims=True);cond_b=b[...,1:3]/b[...,1:3].sum(axis=-1,keepdims=True)
        delta['conditional']=np.zeros_like(a);delta['conditional'][...,1:3]=np.log(cond_b)-np.log(cond_a)
        am=a[...,1:3]+a[...,3,None];bm=b[...,1:3]+b[...,3,None]
        delta['marginal']=np.stack([(np.log(np.where(ss,bm,1-bm))-np.log(np.where(ss,am,1-am))).mean(axis=-1) for ss in f.STATES],axis=-1)
        for j,policy in enumerate(SCHED):
            dd=np.zeros_like(a)
            for sign,mi in ((1,hi_ids),(-1,lo_ids)):
                choices=ids[ci,mi,j];h=choices//2;direction=choices%2
                for k,ss in enumerate(f.STATES):
                    probs=ss[direction] if j==2 else ss[direction]*(1-ss[1-direction])
                    dd[np.arange(len(h))[:,None],h,k]+=sign*probs
            delta[policy+'_hits']=dd
        for m,v in delta.items():
            act=np.take_along_axis(v,state[...,None],axis=-1)[...,0];risk=(v*theta).sum(axis=-1)
            for prov,sup in (('released_bits',support),('known_mask_rule',eligible)):
                low=np.where(sup,v,np.inf).min(axis=-1);high=np.where(sup,v,-np.inf).max(axis=-1)
                for w,(a,b) in WINDOWS.items():
                    sl=slice(a-W,b-W)
                    yield (seed,d,w,m,prov),dict(low=low[sl].sum(),high=high[sl].sum(),latent=act[sl].sum(),expected=risk[sl].sum(),ambiguous_hours=(sup[sl].sum(axis=-1)>1).sum())

def export_case(job):
    law,scenario=job;stem=law+'_'+scenario;errors=Counter();scores={};counts=Counter()
    rr={(int(v['seed']),int(v['delay']),v['window'],v['policy']):v for v in scoped('seed_scores',law,scenario)}
    rd={(int(v['seed']),int(v['delay']),v['window'],v['policy'],v['schedule']):v for v in scoped('seed_decisions',law,scenario)}
    rb={(int(v['seed']),int(v['delay']),v['window'],v['metric'],v['support']):v for v in scoped('feedback_bounds',law,scenario)}
    rz={(int(v['seed']),int(v['delay']),v['window'],v['policy'],v['mask']):v for v in scoped('mask_strata',law,scenario)}
    with np.load(OUT/(stem+'.npz')) as pack,np.load(OUT/'issued_schedules.npz') as sch:
        for s in SEEDS:
            a={k:pack[f'seed_{s}_{k}'] for k in ('labels','label_states','probabilities','true_probabilities','visible_mask','released_labels')}
            out,details,ties,dir_ties=r.decisions(a['probabilities'],a['true_probabilities'],a['label_states']);ids=out['assignments'];keys=f'{stem}_{s}_'
            for k,v in out.items():
                real=sch[keys+k]
                if k in ('hits','assignments'):assert np.array_equal(real,v),(stem,s,k)
                else:near(real,v,'schedule_'+k,errors,3e-16)
            # Round 20 attribution is to cc. Resolve the same physical hour before asking which direction was selected.
            cc=MODES.index('cc');ref=ids[:,cc:cc+1];hh=(ids[...,None]//2)==(ref[...,None,:]//2)
            exact=(ids[...,None]==ref[...,None,:]).any(axis=-1);common=hh.any(axis=-1);rcommon=hh.any(axis=-2)
            details.update(common_hour=common,common_assignment=exact,flipped_direction=common&~exact,different_selected_hours=~common)
            for k,dvs in [('hits',out['hits'].astype(float)),('expected_hits',out['expected_hits'])]:
                rv=dvs[:,cc:cc+1];samepay=(hh*rv[...,None,:]).sum(axis=-1)
                details[k+'_shared_switch']=np.where(common,dvs-samepay,0.)
                details[k+'_added_hour']=np.where(common,0.,dvs);details[k+'_removed_hour']=np.where(rcommon,0.,rv)
            nums=r.score_dict(a);read=a['released_labels'][W:];prob=a['probabilities'][:,:,W:];theta=a['true_probabilities'][W:];state=a['label_states'][W:].astype(int)
            sup=compatible(read);mass=(prob*sup).sum(axis=-1);nums['coarsened']=np.where((read>=0).any(axis=-1),-np.log(mass),0.)
            for key,val in full_bounds(prob,theta,state,read,a['visible_mask'][W:],ids,a['labels'],s,scenario):
                compare(rb.pop(key),val,errors);counts['feedback_bounds']+=1
            for window,(lo,hi) in WINDOWS.items():
                sl=slice(lo-W,hi-W);N0=(hi-lo)*N;st=state[sl];disc=(st==1)|(st==2);ns=int(disc.sum());nd=theta[sl,:,1:3].sum()
                valid=(read[sl]>=0);both=valid.all(axis=2);ny=valid.any(axis=2).sum()
                su={k:v[:,:,sl].sum(axis=(-1,-2)) for k,v in nums.items()};ds={k:v[:,:,:,sl].sum(axis=(-1,-2)) for k,v in details.items()}
                mc=valid[...,0].astype(int)+2*valid[...,1];hh=ids[:,:,0,sl]//2
                selected_mask=np.take_along_axis(np.broadcast_to(mc,hh.shape[:-1]+(N,)),hh,axis=-1)
                for code,group in enumerate(('neither','north_only','south_only','both')):
                    keep=mc==code;sel=selected_mask==code;nyes=int(keep.sum());freq=np.bincount(st[keep],minlength=4)
                    nzero=int((read[sl][keep]==0).sum());non=int((read[sl][keep]==1).sum())
                    hid=int(((~valid[keep])*a['labels'][lo:hi][keep]).sum())
                    loss={k:(v[:,:,sl]*keep).sum(axis=(-1,-2)) for k,v in nums.items()}
                    stats=[sel.sum(axis=(-1,-2)),(out['hits'][:,:,0,sl]*sel).sum(axis=(-1,-2)),(out['expected_hits'][:,:,0,sl]*sel).sum(axis=(-1,-2))]
                    for ci,d in enumerate(CLOCKS):
                        for mi,m in enumerate(MODES):
                            expected=dict(hours=nyes,latent_quiet=freq[0],latent_north_only=freq[1],latent_south_only=freq[2],latent_both=freq[3],
                                released_zeros=nzero,released_ones=non,withheld_bits=2*nyes-nzero-non,latent_withheld_ones=hid,
                                selected=stats[0][ci,mi],exclusive_hits=stats[1][ci,mi],expected_exclusive_hits=stats[2][ci,mi],
                                **{k:v[ci,mi] for k,v in loss.items()})
                            compare(rz.pop((s,d,window,m,group)),expected,errors);counts['mask_strata']+=1
                for ci,d in enumerate(CLOCKS):
                    for mi,m in enumerate(MODES):
                        val={k:float(v[ci,mi]) for k,v in su.items()}
                        row=dict(hours=N0,assessment_complete=N0,feedback_complete=both.sum(),feedback_discordant=(both&disc).sum(),
                                 feedback_any=ny,quiet=(st==0).sum(),north_only=(st==1).sum(),south_only=(st==2).sum(),both=(st==3).sum(),
                                 discordant=ns,expected_discordant=nd,**val,**{k+'_per_hour':v/N0 for k,v in val.items()},
                                 conditional_per_discordant=val['conditional']/ns,expected_conditional_per_discordant=val['expected_conditional']/nd,
                                 coarsened_per_observed=val['coarsened']/ny)
                        index=(s,d,window,m);compare(rr.pop(index),row,errors);counts['seed_scores']+=1
                        for j,name in enumerate(SCHED):
                            hr=ids[ci,mi,j,sl]//2;mx=np.minimum(6,((st!=0) if j==2 else disc).sum(axis=-1)).sum() if j!=1 else np.take_along_axis(disc,hr,axis=-1).sum()
                            col={k:float(v[ci,mi,j]) for k,v in ds.items()}
                            compare(rd.pop((*index,name)),dict(slots=(hi-lo)*6,**col,hindsight_hits=mx,direction_ties=dir_ties[ci,mi,j,sl].sum(),cutoff_tied_panels=ties[ci,mi,j,sl].sum()),errors)
                            for kk in ('hits','expected_hits'):val[name+'_'+kk]=col[kk]
                            counts['seed_decisions']+=1
                        scores[law,scenario,*index]=val
    assert not (rr or rd or rb or rz)
    return scores,counts,errors

def summary(vals):
    a=np.array(vals);mu=a.mean();half=1.96*a.std(ddof=1)/math.sqrt(len(a))
    return dict(n=len(a),mean=mu,lo=mu-half,hi=mu+half,lower=(a< -1e-8).sum(),higher=(a>1e-8).sum(),tied=(abs(a)<=1e-8).sum())

def run(manifest,nworkers):
    scores={};counts=Counter();errors=Counter()
    with ProcessPoolExecutor(max_workers=nworkers) as pool:
        for ss,cc,ee in pool.map(export_case,[(l,s) for l in LAWS for s in SCENARIOS]):
            scores.update(ss);counts.update(cc)
            for k,v in ee.items():errors[k]=max(errors[k],v)
    def difference(rec,s):
        l,sc,w,m=rec['law'],rec['scenario'],rec['window'],rec['metric'];d=rec['delay'];a,b=rec['left'],rec['right']
        d1,d2=(2,1) if d=='2-minus-1' else (int(d),int(d))
        return scores[l,sc,s,d1,w,a][m]-scores[l,sc,s,d2,w,b][m]
    with gzip.open(OUT/'seed_contrasts.csv.gz','rt') as src:
        for row in csv.DictReader(src):
            dif=difference(row,int(row['seed']));vals=dict(difference=dif)
            if row['completion_low']!='':vals.update(completion_low=dif,completion_high=dif)
            compare(row,vals,errors);counts['seed_contrasts']+=1
    with (OUT/'paired_intervals.csv').open() as src:
        for row in csv.DictReader(src):
            compare(row,summary([difference(row,s) for s in SEEDS]),errors);counts['paired_intervals']+=1
    for row in csv.DictReader((OUT/'availability_comparisons.csv').open()):
        law,sc,d,w,m,k=row['law'],row['scenario'],int(row['delay']),row['window'],row['policy'],row['metric']
        vals=[scores[law,sc,s,d,w,m][k]-scores[law,'complete',s,d,w,m][k] for s in SEEDS]
        compare(row,summary(vals),errors);counts['availability_comparisons']+=1
    for row in csv.DictReader((OUT/'factorial_intervals.csv').open()):
        law,sc,d,w,k=row['law'],row['scenario'],int(row['delay']),row['window'],row['metric']
        cc,co,oc,oo=[np.array([scores[law,sc,s,d,w,m][k] for s in SEEDS]) for m in ['cc','co','oc','oo']]
        values=dict(observed_rank_complete_gate=oc-cc,observed_rank_observed_gate=oo-co,observed_gate_complete_rank=co-cc,observed_gate_observed_rank=oo-oc,
                    average_rank_effect=(oo+oc-co-cc)/2,average_gate_effect=(oo+co-oc-cc)/2,interaction=oo-oc-co+cc)
        compare(row,summary(values[row['contrast']]),errors);counts['factorial_intervals']+=1
    primary={l:{sc:{str(d):summary([scores[l,sc,s,d,'full','oo']['exclusive_hits']-scores[l,sc,s,d,'full','cc']['exclusive_hits'] for s in SEEDS])
                    for d in CLOCKS} for sc in SCENARIOS} for l in LAWS}
    import time
    # The original fit audit and the schedule/export audit can run concurrently.
    while not (HERE/'ledger_verification.json').exists():time.sleep(2)
    report=json.loads((HERE/'ledger_verification.json').read_text());eq(digest(OUT/'controlled.json'),report['controlled_sha256'])
    names=('issued_schedules.npz','seed_scores.csv','seed_decisions.csv','seed_contrasts.csv.gz','paired_intervals.csv','feedback_bounds.csv','factorial_intervals.csv','availability_comparisons.csv','mask_strata.csv.gz')
    report.update(export_auditor_sha256=digest(__import__('pathlib').Path(__file__)),verified_export_rows=counts,table_errors=dict(errors),primary=primary,
                  total_directed_assignments=576*13*3*(B-W)*6,export_files={k:digest(OUT/k) for k in names})
    (HERE/'ledger_table_verification.json').write_text(json.dumps(report,indent=2,allow_nan=False,default=lambda v:v.item())+'\n')
    print('Masked schedules and tables PASS',counts,flush=True)
