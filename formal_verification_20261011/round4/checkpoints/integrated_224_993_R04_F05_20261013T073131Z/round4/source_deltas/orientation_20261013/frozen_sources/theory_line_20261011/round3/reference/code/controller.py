"""Small dense neural structural-learning pilot. NumPy only; no test-data API."""
from __future__ import annotations
import copy, hashlib, time
from dataclasses import dataclass, field
import numpy as np
import pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'stage_a/code'))
from cached_rank import rank_units_cached, rank_units_original_common, ce_work


METHODS=['fixed8','fixed32','scheduled_random','scheduled_gradmax','adaptive_grow','adaptive_full','adaptive_random']
DEFAULT=dict(epochs=60,period=5,refit_epochs=2,batch=128,initial_width=8,max_width=48,min_width=4,
             growth=[4,8],deletion=[1,4],probation=2,growth_margin=.002,se_multiplier=.5,
             deletion_tolerance=.002,width_penalty=.001,clip=5.)

def digest(a): return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def model_digest(s): return hashlib.sha256(b''.join(np.ascontiguousarray(s['p'][k]).tobytes() for k in sorted(s['p']))).hexdigest()
def width(s): return s['p']['b'].size
def params(s): return sum(a.size for a in s['p'].values())
def state_bytes(s): return sum(a.nbytes for g in ['p','m','v','age'] for a in s[g].values())+s['ids'].nbytes+s['born'].nbytes

def init(seed,h,d=64,c=10):
    rng=np.random.default_rng(np.random.SeedSequence([seed,1,h]))
    p={'w':rng.normal(0,1/np.sqrt(d),(d,h)), 'b':np.zeros(h),
       'v':rng.normal(0,1/np.sqrt(h),(h,c)), 'c':np.zeros(c)}
    s={'p':p,'m':{},'v':{},'age':{},'ids':np.arange(h),'born':np.zeros(h,dtype=int),'next_id':h,'step':0}
    for g in ['m','v','age']:s[g]={k:np.zeros_like(a,dtype=np.int64 if g=='age' else float) for k,a in p.items()}
    return s

def forward(s,x):
    p=s['p']; z=x@p['w']+p['b']; h=np.tanh(z); logits=h@p['v']+p['c']
    shifted=logits-logits.max(axis=1,keepdims=True); e=np.exp(shifted); prob=e/e.sum(axis=1,keepdims=True)
    return logits,h,prob

def losses(s,x,y):
    logits,_,_=forward(s,x); z=logits-logits.max(axis=1,keepdims=True)
    return np.log(np.exp(z).sum(axis=1))-z[np.arange(len(y)),y]

def metrics(s,x,y):
    return {'ce':float(losses(s,x,y).mean()),'accuracy':float((forward(s,x)[0].argmax(1)==y).mean())}

def gradients(s,x,y):
    _,h,pr=forward(s,x); pr[np.arange(len(y)),y]-=1; pr/=len(y)
    dh=(pr@s['p']['v'].T)*(1-h*h)
    return {'w':x.T@dh,'b':dh.sum(0),'v':h.T@pr,'c':pr.sum(0)}

def adam(s,g,lr,clip):
    norm=np.sqrt(sum(np.sum(v*v) for v in g.values())); mult=min(1.,clip/max(float(norm),1e-300))
    for k in g:
        a=g[k]*mult;s['m'][k]*=.9;s['m'][k]+=.1*a;s['v'][k]*=.999;s['v'][k]+=.001*a*a;s['age'][k]+=1
        age=s['age'][k];s['p'][k]-=lr*(s['m'][k]/(1-.9**age))/(np.sqrt(s['v'][k]/(1-.999**age))+1e-8)
        if not np.isfinite(s['p'][k]).all():raise FloatingPointError(k)
    s['step']+=1
    return int(mult<1)

def grow(s,outgoing,event):
    t=copy.deepcopy(s);k=len(outgoing);d=s['p']['w'].shape[0]
    for group in ['p','m','v','age']:
        for key,shape,axis in [('w',(d,k),1),('b',(k,),0),('v',outgoing.shape,0)]:
            extra=outgoing if group=='p' and key=='v' else np.zeros(shape,dtype=t[group][key].dtype)
            t[group][key]=np.concatenate((t[group][key],extra),axis=axis)
    t['ids']=np.r_[s['ids'],np.arange(s['next_id'],s['next_id']+k)];t['born']=np.r_[s['born'],np.full(k,event)]
    t['next_id']+=k
    return t

def remove(s,indices):
    t=copy.deepcopy(s);keep=np.ones(width(s),bool);keep[indices]=False
    for group in ['p','m','v','age']:
        t[group]['w']=t[group]['w'][:,keep].copy();t[group]['b']=t[group]['b'][keep].copy();t[group]['v']=t[group]['v'][keep,:].copy()
    t['ids']=t['ids'][keep];t['born']=t['born'][keep]
    return t

def forward_work(s,n):
    d,h=s['p']['w'].shape;c=s['p']['c'].size
    return int(2*n*(d*h+h*c)+n*(5*h+5*c))
def copy_work(source,target):
    # Conservative declared copy/allocation proxy, including deepcopy then resize.
    return 4*(state_bytes(source)+state_bytes(target))//8

def train_work(s,n):
    return int(3*forward_work(s,n)+30*params(s)+4*n)

@dataclass
class Ledger:
    work:dict=field(default_factory=dict)
    calls:dict=field(default_factory=dict)
    def add(self,key,work,visits=0):
        self.work[key]=self.work.get(key,0)+int(work);self.calls[key]=self.calls.get(key,0)+int(visits)
    @property
    def total(self):return sum(self.work.values())
    def record(self):return {'work':dict(self.work),'example_visits':dict(self.calls),'total_work':self.total}

def train(s,x,y,batches,lr,cfg,ledger,key='fit',cap=None):
    n=0;clip=0
    for ids in batches:
        cost=train_work(s,len(ids))
        if cap is not None and ledger.total+cost>cap:break
        clip+=adam(s,gradients(s,x[ids],y[ids]),lr,cfg['clip']);ledger.add(key,cost,len(ids));n+=1
    return n,clip

def batches(seed,epoch,n,batch):
    ids=np.random.default_rng(np.random.SeedSequence([seed,2,epoch])).permutation(n)
    return [ids[i:i+batch] for i in range(0,n,batch)]

def proposal(s,x,y,k,event,seed,randomized,ledger):
    # GradMax paper/official implementation matrix excludes bias column.
    _,_,r=forward(s,x);r[np.arange(len(y)),y]-=1
    g=r.T@x/len(y);u,sv,_=np.linalg.svd(g,full_matrices=False)
    # Both arms calculate SVD. Random arm discards task-related outgoing directions.
    q,_=np.linalg.qr(np.random.default_rng(np.random.SeedSequence([seed,3,event])).normal(size=(r.shape[1],k)))
    d=x.shape[1];c=r.shape[1]
    ledger.add('proposal',forward_work(s,len(x))+2*len(x)*d*c+10*c*c*d+4*c*k*k,len(x))
    scale=float(np.clip(np.linalg.norm(s['p']['v'],axis=1).mean(),.05,2.))
    out=(q[:,:k] if randomized else u[:,:k]).T*scale
    return out,{'singular_values':sv.tolist(),'scale':scale,'matrix_sha256':digest(g),'randomized':randomized}

def rank_units(s,x,y,event,cfg,ledger):
    eligible=np.flatnonzero(event-s['born']>=cfg['probation']); base=losses(s,x,y)
    ledger.add('ablation',forward_work(s,len(x)),len(x));scores=[]
    for j in eligible:
        t=remove(s,[j]);loss=losses(t,x,y);ledger.add('ablation',forward_work(t,len(x))+copy_work(s,t),len(x))
        scores.append((float((loss-base).mean()),int(j),int(s['ids'][j])))
    return sorted(scores),base

def select_candidate(rows,cfg):
    base=rows[0]['losses'];out=[]
    for row in rows:
        gain=base-row['losses'];mean=float(gain.mean());se=float(gain.std(ddof=1)/np.sqrt(len(gain)))
        kind=row['kind'];ok=kind=='continue'
        if kind=='grow':ok=mean>cfg['growth_margin']+cfg['se_multiplier']*se
        if kind=='delete':ok=-mean<=cfg['deletion_tolerance']
        score=float(row['losses'].mean())+cfg['width_penalty']*row['width']
        row.update(mean_gain=mean,empirical_se=se,eligible=bool(ok),score=score)
        if ok:out.append(row)
    return min(out,key=lambda r:(r['score'],r['width'],r['order']))

def loss_work(s,n):
    # The inherited forward proxy includes probability computation; losses()
    # additionally recomputes stable CE. Apply this correction symmetrically.
    return forward_work(s,n)+ce_work(n,s['p']['c'].size)

def structural_work(ledger):
    return sum(v for k,v in ledger.work.items() if k not in ['fit','initialization','monitor'])

def run(seed,method,lr,x,y,xgate,ygate,cfg=None,initial_width=None,work_cap=None):
    cfg=DEFAULT|({} if cfg is None else cfg);start=time.perf_counter();ledger=Ledger()
    h=initial_width or (32 if method=='fixed32' else cfg['initial_width']);s=init(seed,h,d=x.shape[1]);ledger.add('initialization',8*params(s))
    history=[];events=[];snapshots={};maxbytes=state_bytes(s);evaluation_seconds=0.;shadow_seconds=0.;shadow_ledger=Ledger();rank_diagnostics=[]
    def checkpoint(epoch):
        nonlocal evaluation_seconds
        tic=time.perf_counter();m=metrics(s,xgate,ygate)
        ledger.add('monitor',forward_work(s,len(xgate))+loss_work(s,len(xgate)),2*len(xgate))
        history.append({'epoch':epoch,'width':width(s),'params':params(s),'nonzero_params':sum(int(np.count_nonzero(a)) for a in s['p'].values()),
                        'step':s['step'],'total_work':ledger.total,'elapsed_seconds':time.perf_counter()-start,**m})
        for key,a in s['p'].items():snapshots[f'e{epoch}_{key}']=a.copy()
        evaluation_seconds+=time.perf_counter()-tic
    checkpoint(0)
    is_adaptive=method.startswith('adaptive');is_schedule=method.startswith('scheduled')
    if work_cap is not None:
        # Same dense fixed model, spends all affordable work on fitting. No interim holdout monitoring.
        epoch=0
        final_monitor_work=forward_work(s,len(xgate))+loss_work(s,len(xgate))
        fit_cap=work_cap-final_monitor_work
        while True:
            if time.perf_counter()-start>cfg.get('deadline_seconds',120):raise TimeoutError('controller epoch deadline')
            bs=batches(seed,epoch,len(y),cfg['batch']);n,_=train(s,x,y,bs,lr,cfg,ledger,cap=fit_cap)
            if n<len(bs):break
            epoch+=1
        # Reserve and charge final gate monitoring inside the same total cap.
        tic=time.perf_counter();m=metrics(s,xgate,ygate);evaluation_seconds+=time.perf_counter()-tic
        ledger.add('monitor',final_monitor_work,2*len(xgate))
        history.append({'epoch':epoch+n/len(bs),'width':width(s),'params':params(s),'nonzero_params':sum(int(np.count_nonzero(a)) for a in s['p'].values()),
                        'step':s['step'],'total_work':ledger.total,'elapsed_seconds':time.perf_counter()-start,**m})
        for key,a in s['p'].items():snapshots[f'final_{key}']=a.copy()
    else:
        for block in range(cfg['epochs']//cfg['period']):
            if time.perf_counter()-start>cfg.get('deadline_seconds',120):raise TimeoutError('controller block deadline')
            event=block+1;begin=block*cfg['period'];mid=begin+cfg['period']-cfg['refit_epochs'];end=begin+cfg['period']
            for epoch in range(begin,mid):train(s,x,y,batches(seed,epoch,len(y),cfg['batch']),lr,cfg,ledger)
            shared=[b for epoch in range(mid,end) for b in batches(seed,epoch,len(y),cfg['batch'])]
            stream_hash=digest(np.concatenate(shared));before=model_digest(s);before_step=s['step']
            if is_schedule and width(s)<cfg['max_width']:
                k=min(4,cfg['max_width']-width(s));out,pm=proposal(s,x,y,k,event,seed,method.endswith('random'),ledger)
                old=width(s);s=grow(s,out,event);ledger.add('structure_copy',copy_work(s,s))
                train(s,x,y,shared,lr,cfg,ledger)
                events.append({'event':event,'epoch':end,'action':'grow','width_before':old,'width_after':width(s),'amount':k,'proposal':pm,
                               'minibatch_sha256':stream_hash,'start_model_sha256':before,'start_step':before_step,'end_step':s['step'],'cost_cumulative':ledger.record()})
            elif is_adaptive:
                alternatives=[('continue',copy.deepcopy(s),[])];ledger.add('structure_copy',copy_work(s,s));pm=None;ranked=[]
                amounts=sorted(set(min(k,cfg['max_width']-width(s)) for k in cfg['growth'])-{0})
                if amounts:
                    out,pm=proposal(s,x,y,max(amounts),event,seed,method=='adaptive_random',ledger)
                    for k in amounts:
                        t=grow(s,out[:k],event);alternatives.append(('grow',t,t['ids'][-k:].tolist()));ledger.add('structure_copy',copy_work(s,t))
                if method in ['adaptive_full','adaptive_random'] and width(s)>cfg['min_width']:
                    ranker=rank_units_cached if cfg.get('rank_mode','cached')=='cached' else rank_units_original_common
                    ranked,_=ranker(s,x,y,event,cfg,ledger,rank_diagnostics)
                    counts=sorted(set(min(k,len(ranked),width(s)-cfg['min_width']) for k in cfg['deletion'])-{0})
                    for k in counts:
                        idx=[r[1] for r in ranked[:k]];t=remove(s,idx);alternatives.append(('delete',t,s['ids'][idx].tolist()));ledger.add('structure_copy',copy_work(s,t))
                rows=[];maxbytes=max(maxbytes,sum(state_bytes(t) for _,t,_ in alternatives)+state_bytes(s))
                keep=int(cfg.get('screen_keep',0));shadows=bool(cfg.get('shadows',False));shadow_rows=[]
                split_at=len(shared)//cfg['refit_epochs']
                first=shared[:split_at];second=shared[split_at:]
                if cfg['refit_epochs']!=2 and keep:raise ValueError('screen requires exactly two refit epochs')
                # Stage1 always uses an identical minibatch prefix across candidates.
                for order,(kind,t,changed) in enumerate(alternatives):
                    initial_loss=losses(t,xgate,ygate);ledger.add('validation',loss_work(t,len(xgate)),len(xgate))
                    cost0=ledger.total;updates,clipped=train(t,x,y,first if keep else shared,lr,cfg,ledger,'branch_'+kind)
                    fit_cost=ledger.total-cost0
                    post=losses(t,xgate,ygate)
                    ledger.add('candidate_screen' if keep else 'validation',loss_work(t,len(xgate)),len(xgate))
                    rows.append({'order':order,'kind':kind,'state':t,'width':width(t),'params':params(t),'changed_ids':changed,
                                 'losses':post,'initial_ce':float(initial_loss.mean()),'ce':float(post.mean()),'updates':updates,'clipped':clipped,
                                 'fit_work':fit_cost,'minibatch_sha256':stream_hash if not keep else digest(np.concatenate(first)),
                                 'model_sha256':model_digest(t),'midpoint_ce':float(post.mean()) if keep else None})
                screen_record=None
                if keep:
                    ranking=sorted(rows[1:],key=lambda r:(r['ce']+cfg['width_penalty']*r['width'],r['width'],r['order']))
                    survivor_orders=[0]+[r['order'] for r in ranking[:keep]]
                    ledger.add('screening_sort',6*len(ranking)*int(np.ceil(np.log2(max(2,len(ranking))))))
                    screen_record={'keep':keep,'survivor_orders':survivor_orders,'ranking_orders':[r['order'] for r in ranking],
                                   'midpoint':[{'order':r['order'],'kind':r['kind'],'width':r['width'],'ce':r['ce'],
                                                'score':r['ce']+cfg['width_penalty']*r['width'],'losses':r['losses'].tolist(),
                                                'fit_work':r['fit_work'],'updates':r['updates'],'model_sha256':r['model_sha256']} for r in rows],
                                   'first_minibatch_sha256':digest(np.concatenate(first)),'second_minibatch_sha256':digest(np.concatenate(second)),
                                   'screened_out_orders':[r['order'] for r in ranking[keep:]]}
                    for row in rows:
                        survivor=row['order'] in survivor_orders
                        if not survivor and not shadows:continue
                        tic=time.perf_counter();active_ledger=ledger if survivor else shadow_ledger;cost0=active_ledger.total
                        more,clipped=train(row['state'],x,y,second,lr,cfg,active_ledger,'branch_'+row['kind'])
                        row['fit_work']+=active_ledger.total-cost0;row['updates']+=more;row['clipped']+=clipped
                        post=losses(row['state'],xgate,ygate);active_ledger.add('validation',loss_work(row['state'],len(xgate)),len(xgate))
                        row.update(losses=post,ce=float(post.mean()),model_sha256=model_digest(row['state']),minibatch_sha256=stream_hash)
                        if not survivor:shadow_seconds+=time.perf_counter()-tic
                    if shadows:
                        # Diagnostic winner is recorded AFTER shortlist fixation; never used below.
                        diagnostic_winner=select_candidate(rows,cfg)
                        cont_score=float(rows[0]['losses'].mean())+cfg['width_penalty']*rows[0]['width']
                        screen_record['shadow_full_winner_order']=diagnostic_winner['order']
                        screen_record['shadow_full_winner_kind']=diagnostic_winner['kind']
                        screen_record['missed_full_winner']=diagnostic_winner['order'] not in survivor_orders
                        screen_record['excluded_beneficial_orders']=[r['order'] for r in rows if r['order'] not in survivor_orders and r['eligible'] and r['score']<cont_score]
                        screen_record['shadow_all_final']=[{k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in r.items() if k!='state'} for r in rows]
                    rows=[r for r in rows if r['order'] in survivor_orders]
                chosen=select_candidate(rows,cfg);old=width(s);s=chosen['state']
                # Raw per-example paired gate losses allow independent reconstruction.
                events.append({'event':event,'epoch':end,'action':chosen['kind'],'selected_order':chosen['order'],'width_before':old,'width_after':width(s),
                               'start_model_sha256':before,'start_step':before_step,'end_step':s['step'],'proposal':pm,
                               'ablation_ranking':[{'gain':a,'index':b,'id':c} for a,b,c in ranked],
                               'screen':screen_record,
                               'candidates':[{k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in row.items() if k!='state'} for row in rows],
                               'cost_cumulative':ledger.record()})
            else:train(s,x,y,shared,lr,cfg,ledger)
            checkpoint(end)
    elapsed=time.perf_counter()-start
    result={'seed':seed,'method':method,'lr':lr,'config':cfg,'history':history,'events':events,'cost':ledger.record(),
            'learner_seconds':elapsed,'algorithm_seconds_excluding_shadow_blocks':elapsed-shadow_seconds,'shadow_seconds':shadow_seconds,
            'shadow_cost':shadow_ledger.record(),'structural_work':structural_work(ledger),'rank_diagnostics':rank_diagnostics,'monitor_seconds':evaluation_seconds,'width':width(s),'params':params(s),'step':s['step'],
            'nonzero_params':sum(int(np.count_nonzero(a)) for a in s['p'].values()),'dense_forward_work_per_example':forward_work(s,1),
            'final_state_bytes':state_bytes(s),'peak_branch_state_bytes':maxbytes,'final_model_sha256':model_digest(s),'work_cap':work_cap}
    return result,s,snapshots
