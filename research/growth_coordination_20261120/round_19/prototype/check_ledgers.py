"""Independent tree reconstruction, dense single-hour pricing, and joint scheduling audit."""
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
from functools import lru_cache
import gzip
import hashlib
from itertools import combinations,product
import json
import math
from pathlib import Path
import random
import time
import numpy as np

import tree_fixture as f
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];OUT=HERE/'results'
W,B,N,J=24,216,64,12;SEEDS=range(91900,91924)
LAWS=('hetero','uniform','interaction','volume','stationary');MODES=(*f.MODES,'product','truth');CLOCKS=(2,1)
WINDOWS={'full':(24,216),'stable':(24,56),'changed':(56,216),'early':(56,72),'late':(72,216)}
REGIONS=[()]+[((j,a),) for j in range(J) for a in (0,1)]+[((j,a),(k,b)) for j,k in combinations(range(J),2) for a,b in product((0,1),repeat=2)]
INDEX={k:i for i,k in enumerate(REGIONS)}
def digest(path):
    with path.open('rb') as f1:return hashlib.file_digest(f1,'sha256').hexdigest()
def eq(a,b,tag=None):assert a==b,(tag,a,b)
def near(a,b,label,errors,tol=3e-10):
    a=np.asarray(a);b=np.asarray(b)
    assert a.shape==b.shape,(label,a.shape,b.shape)
    assert np.array_equal(np.isnan(a),np.isnan(b)),label
    dif=float(np.nanmax(np.abs(a-b),initial=0.));assert dif<=tol,(label,dif,tol)
    errors[label]=max(errors[label],dif)

def generator(seed,law):
    axes=list(range(J));random.Random(seed+1000000).shuffle(axes)
    bits=np.zeros((B,N,J),np.int8);v=np.empty((B,N),np.int8)
    ua=np.empty((B,N));ud=ua.copy();rng=random.Random(seed)
    for t in range(B):
        for n in range(N):
            bits[t,n]=[rng.randrange(2) for _ in range(J)]
            v[t,n]=2*rng.randrange(2)-1;ua[t,n]=rng.random();ud[t,n]=rng.random()
    h,a,b=(2*bits[:,:,j]-1 for j in axes[:3])
    target=np.zeros_like(ua)
    if law=='hetero':target[56:]=a[56:]
    if law=='uniform':target[56:]=1.
    if law=='interaction':target[56:]=a[56:]*b[56:]
    base_s=.35*h+.10*v
    def joint(eta,s):
        wt=np.exp(eta);disc=2*np.exp(-.4*v);den=1+wt+disc;c=1/(1+np.exp(-s))
        return np.stack((1/den,disc/den*c,disc/den*(1-c),wt/den),axis=-1)
    q=joint(.8*v,base_s);both=.8*v
    if law=='volume':both[56:]+=1.
    theta=joint(both,base_s+target)
    npro=theta[...,1]/(theta[...,1]+theta[...,2])
    states=np.where(ua<theta[...,0],0,np.where(ua<theta[...,0]+theta[...,3],3,np.where(ud<npro,1,2)))
    y=np.stack((states%2,states//2),axis=-1)
    return axes,bits,v,ua,ud,q,theta,states,y,target


class BlockTable(f.Table):
    def __init__(self,ctx,last,warm,marg):
        t0=0 if warm else max(0,last-3)
        w=2**(-np.arange(last-t0,-1,-1)/4) if warm else np.ones(last-t0+1)
        self.v=np.einsum('b,brk->rk',w,ctx.raw[int(marg)][t0:last+1])
        self.dis=ctx.nd[t0:last+1].sum(axis=0);ss=slice(t0,last+1)
        self.x=ctx.x[ss].reshape(-1,J);self.discord=ctx.discord[ss].ravel()
        self.complete=np.ones(len(self.x),bool);self.rowids=list(range(t0,last+1));self.n=len(self.x)
        self.support={}
    def region(self,used):
        j=INDEX[tuple(sorted(used))];return self.dis[j],self.v[j]
    def partitions(self,used,cols):
        key=(tuple(sorted(used)),tuple(cols))
        if key not in self.support:self.support[key]=super().partitions(used,cols)
        return self.support[key]

class Hist:
    def __init__(self,q,x,y):
        self.q=q;self.x=x;self.y=y;self.discord=y[:,:,0]!=y[:,:,1]
        proj=np.ones((B,N,len(REGIONS)),np.float64)
        for j,terms in enumerate(REGIONS):
            for k,b in terms:proj[:,:,j]*=(x[:,:,k]==b)
        self.nd=np.einsum('bnr,bn->br',proj,self.discord).astype(int)
        qflat=q.reshape(-1,4);yflat=y.reshape(-1,2);self.raw=[];self.pgrid=[]
        for k in range(11):self.pgrid.append(f.forecasts(qflat,k).reshape(B,N,4))
        self.pgrid=np.stack(self.pgrid,axis=2)
        for marginal in (False,True):
            costs=np.stack([f.score(self.pgrid[:,:,k].reshape(-1,4),yflat,marginal).reshape(B,N) for k in range(11)],axis=2)
            self.raw.append(proj.transpose(0,2,1)@costs)
        self.cache={}
    def table(self,last,warm,marg):
        key=(last,warm,marg)
        if key not in self.cache:self.cache[key]=BlockTable(self,*key)
        return self.cache[key]
    def bank(self,t,d):
        tbl=self.table(t-d,False,False)
        loss=[tbl.v[0,5],*np.delete(tbl.v[0],5)];pairs=np.where(~np.eye(11,dtype=bool))
        for j in range(J):
            a=tbl.region(((j,0),))[1];b=tbl.region(((j,1),))[1]
            loss.extend((a[:,None]+b[None,:])[pairs])
        loss=np.asarray(loss);weights=np.exp(loss.min()-loss);weights[1:]/=len(weights)-1;weights/=weights.sum()
        # Project each stump prior onto its selected child coefficient per row.
        z=self.x[t];coef=np.zeros((N,11));coef[:,5]=weights[0]
        coef[:,np.arange(11)!=5]=weights[1:11];wj=weights[11:].reshape(J,110)
        for j in range(J):
            mat=np.zeros((11,11));mat[pairs]=wj[j]
            coef+=np.where(z[:,j,None],mat.sum(axis=0),mat.sum(axis=1))
        p=np.einsum('nk,nkb->nb',coef,self.pgrid[t])
        return p,weights

class PathOracle(f.Oracle):
    def __init__(self,m,ctx,preds):super().__init__(m,preds,J,W);self.ctx=ctx
    def table(self,warm=False,marginal=False):return self.ctx.table(self.history[-1][0],warm,marginal)


def checked_rank(r,e,h,err,counts,warm=False):
    assert f.canonical(r['incumbent_tree'])==e['S'] and f.canonical(r['winner_tree'])==e['T']
    eq(r['strict'],e['action'] is not None);eq(r['edit'],e['action'])
    eq(f.canonical(r['parent_tree']),e['parent'])
    for a,b in [('eligible_splits','eligible'),('ineligible_splits','ineligible'),('distinct_partitions','partitions'),('candidate_count','count')]:eq(r[a],e[b],a)
    for k,v in [('incumbent_loss',e['ls']),('winner_loss',e['lt'])]:near(r[k],v,'warm_rank' if warm else 'rank_loss',err,1.5e-9)
    if e['parent'] is not None:near(r['parent_history_loss'],h.loss(e['parent']),'parent_history_score',err)
    eq(r['history_block_ids'],h.rowids);eq(r['complete_rows'],len(h.x));eq(r['discordant_rows'],int(h.discord.sum()))
    counts['warm_rankings' if warm else 'live_rankings']+=1;counts['warm_candidates' if warm else 'live_candidates']+=e['count']


def check_path(mode,ctx,arr,ci,preds,catalog,rec,errors,counts):
    d=CLOCKS[ci];mi=f.MODES.index(mode);si=f.GATED.index(mode) if mode in f.GATED else None
    o=PathOracle(mode,ctx,preds);ranked=0;progs=0;closed=0;service_idx=0;immediate_idx=0;service_records=[]
    mar=mode in ('marginal','marginal_root')
    def tree_at(field,t,index):
        v=arr[field][ci,index,t];return None if v<0 else catalog[v]
    for op,t,terminal in f.clock(B,d):
        q,x,y=ctx.q[t],ctx.x[t],ctx.y[t]
        if op=='issue':
            if mode=='bank':
                p,w=ctx.bank(t,d) if t>=W else (q,None)
                if w is not None:near(arr['bank_weights'][ci,t-W],w,'bank_weight',errors,1.5e-12)
                # Bank warm and scored identifiers follow the published panel field.
                eq(tree_at('tree_ids',t,mi),None)
                rank=None
            else:
                v=o.issue(t,q,x);p=v['p'];rank=v['rank'];eq(tree_at('tree_ids',t,mi),v['tree'])
                if t==W and mode!='base':
                    cut=rec['commission'];eq(f.canonical(cut['root_tree']),o.root);eq(f.canonical(cut['tree']),o.start)
                    eq(cut['arrived_warm_block_ids'],list(range(W-d+1)));eq(cut['pending_warm_block_ids'],list(range(W-d+1,W)))
                    tab=o.table(True);checked_rank(cut['root_ranking'],o.root_rank,tab,errors,counts,True)
                    for rr,e in zip(cut['warm_rankings'],o.warm_ranks,strict=True):checked_rank(rr,e,tab,errors,counts,True)
                service=[(W,'warm',e['T'],e['parent']) for e in o.initial_splits] if t==W else []
                if v['service']:service.append((v['service']['origin'],'confirmed',v['tree'],v['service']['parent']))
                if mode=='immediate' and rank and rank['action']:
                    e0=rec['immediate_edits'][immediate_idx];immediate_idx+=1
                    eq(e0['block_id'],t);eq(e0['edit'],rank['action'])
                    if rank['action']=='split':service.append((t,'immediate',rank['T'],rank['parent']))
                for origin,src,actual,alt in service:
                    item=rec['service_comparisons'][service_idx];service_idx+=1
                    eq((item['origin'],item['source'],item['block_id'],f.canonical(item['tree']),f.canonical(item['parent_tree'])),(origin,src,t,actual,alt))
                    child=f.forecasts(q,f.choose(actual,x));parentp=f.forecasts(q,f.choose(alt,x))
                    near(item['probabilities'],child,'first_service_child',errors,2e-14);near(item['parent_probabilities'],parentp,'first_service_parent',errors,2e-14)
                    service_records.append((t,origin,src,f.score(child,y,mar).sum(),f.score(parentp,y,mar).sum()))
                    counts['first_service_'+src]+=1
                if rank:
                    rr=rec['rankings'][ranked];ranked+=1;eq(rr['block_id'],t)
                    checked_rank(rr,rank,o.table(marginal=mode in ('marginal','marginal_root')),errors,counts)
                if si is not None:
                    gt=lambda k:tree_at(k,t,si)
                    eq(gt('nominee_tree_ids'),v['new']);eq(gt('shadow_tree_ids'),v['T'])
                    eq(arr['shadow_indices'][ci,si,t],v['idx'] or -1);eq(arr['pending_review_blocks'][ci,si,t],-1 if v['pending'] is None else v['pending'])
                    eq(arr['review_origins'][ci,si,t],v['pending'] if v['idx'] else -1)
                    for key,pp in [('shadow_probabilities',v['sh']),('shadow_incumbent_probabilities',p if v['sh'] is not None else None)]:
                        actual=arr[key][ci,si,t]
                        if pp is None:assert np.isnan(actual).all()
                        else:near(actual,pp,key,errors,2e-14)
                    parent=o.pending['parent'] if v['T'] is not None else None
                    service=v['service']['parent'] if v['service'] else None
                    for key,prob,tr in [('parent_tree_ids','parent_probabilities',parent),('split_service_parent_tree_ids','split_service_parent_probabilities',service)]:
                        eq(gt(key),tr)
                        got=arr[prob][ci,si,t]
                        if tr is None:assert np.isnan(got).all()
                        else:near(got,f.forecasts(q,f.choose(tr,x)),prob,errors,2e-14)
            eq(arr['neighbor_counts'][ci,mi,t],rank['count'] if rank else 0)
            near(arr['probabilities'][ci,mi,t],p,'issued_'+mode,errors,3e-14)
        elif mode!='bank':
            original=o.queue[t]
            stage,event=o.release(t,y,terminal)
            if stage:
                r=rec['progress'][progs];progs+=1
                eq((r['origin'],r['block_id'],r['shadow_index'],r['used'],r['discarded'],r['release_before_issue']),
                   (stage['origin'],t,stage['idx'],stage['used'],not stage['used'],None if terminal else t+d))
                if stage['used']:
                    for k,j in [('incumbent_loss',2),('nominee_loss',3),('parent_loss',4)]:
                        if original[j] is None:assert r[k] is None
                        else:near(r[k],f.score(original[j],y,mar).sum(),'fresh_'+k,errors,2e-11)
                    near(r['gain'],stage['gain'],'stage',errors,2e-11);near(r['cumulative_gain'],stage['cg'],'cumulative_stage',errors,8e-11)
                    counts['authoritative_stages']+=1
                else:assert r['gain'] is None;counts['discarded_stages']+=1
            if event:
                r=rec['reviews'][closed];closed+=1
                for kk,oc in [('block_id','t'),('origin','origin'),('edit','action'),('reason','reason'),('effective_issue_id','effective'),('terminal','tail'),
                              ('installed','installed'),('qualified','qualified'),('cumulative_discordant','discord'),('cumulative_complete','complete'),
                              ('issued_issue_ids','sent'),('discarded_issue_ids','discard')]:eq(r[kk],event[oc],kk)
                eq(f.canonical(r['parent_tree']),event['parent']);eq(f.canonical(r['nominee_tree']),event['T']);eq(f.canonical(r['incumbent_tree']),event['S'])
                near(r['cumulative_gain'],event['gain'],'closed_gain',errors,8e-11)
                if event['parent'] is not None:near(r['split_gain_over_parent'],event['pg'],'parent_gain',errors,8e-11);counts['split_reviews']+=1
                counts['installed_'+event['action']]+=int(event['installed']);counts['terminal_upper']+=int(terminal and event['qualified'])
    eq((ranked,progs,closed),(len(rec['rankings']),len(rec['progress']),len(rec['reviews'])))
    eq(immediate_idx,len(rec['immediate_edits']));eq(service_idx,len(rec['service_comparisons']))
    for (t,origin,src,ct,pt),r in zip(service_records,rec['split_service'],strict=True):
        eq((r['block_id'],r['origin'],r['source'],r['release_before_issue']),(t,origin,src,t+d if t+d<B else None))
        for k,val in [('tree_loss',ct),('parent_loss',pt),('gain_over_parent',pt-ct)]:near(r[k],val,'first_service_'+k,errors)
    return o


def verify(seed,law,a,row,errors):
    axes,x,v,ua,ud,q,theta,g,y,offs=generator(seed,law)
    eq(axes,row['feature_order']);eq(row['coordinates'],dict(zip(('H','A','B'),axes[:3],strict=True)))
    preds={'hetero':[axes[1]],'interaction':sorted(axes[1:3])}.get(law,[])
    eq(preds,row['named_predicates'])
    for k,expected in dict(exogenous_signs=v,feature_masks=(x*(2**np.arange(J))).sum(axis=2),labels=y,label_states=g,
                           aggregate_uniforms=ua,direction_uniforms=ud,true_offsets=offs).items():assert np.array_equal(a[k],expected),k
    near(a['bases'],q,'base',errors,3e-16);near(a['true_probabilities'],theta,'truth',errors,3e-16)
    assert a['valid'].all() and a['complete'].all()
    cat=list(map(f.canonical,row['tree_catalog']));eq(len(cat),len(set(cat)));eq(cat[0],f.ZERO)
    # Once its independently generated value agrees to machine precision, use the
    # original issued q to disambiguate contractual binary64 ties.
    ctx=Hist(a['bases'],x,y);counts=Counter()
    for ci,d in enumerate(CLOCKS):
        due=np.arange(B)+d;due[due>=B]=-1
        assert np.array_equal(a['release_before_issue'][ci],due)
        for t in range(B):
            h=list(range(max(0,t-d-3),t-d+1)) if t>=d else []
            assert a['history_block_ids'][ci,t].tolist()==[-1]*(4-len(h))+h
        for mode in f.MODES:
            rec=row['clocks'][str(d)]['policies'][mode]
            check_path(mode,ctx,a,ci,preds if mode=='named' else range(J),cat,rec,errors,counts)
        pn=q[...,1]+q[...,3];ps=q[...,2]+q[...,3]
        prod=np.stack(((1-pn)*(1-ps),pn*(1-ps),(1-pn)*ps,pn*ps),axis=-1)
        near(a['probabilities'][ci,-2],prod,'product',errors,5e-16);near(a['probabilities'][ci,-1],theta,'truth_served',errors,3e-16)
        near(a['expected_losses'][ci],-(theta*np.log(a['probabilities'][ci])).sum(axis=-1),'all_case_risk',errors,2e-15)
    return counts

def law_audit(task):
    law,manifest=task;totals=Counter();errors=Counter();shared={}
    files=manifest['conditions'][law];base=files['archive'];ev=files['events']
    assert digest(OUT/base)==manifest['ledgers'][base] and digest(OUT/ev)==manifest['event_ledgers'][ev]
    with np.load(OUT/base) as data,gzip.open(OUT/ev,'rt') as events:
        for i,info,line in zip(SEEDS,files['seeds'],events,strict=True):
            rec=json.loads(line);eq(rec['seed'],i)
            for k,v in info.items():eq(rec[k],v,k)
            arr={k:data[f'seed_{i}_{k}'] for k in manifest['fields']}
            for k,v in arr.items():
                eq(rec['array_sha256'][k],hashlib.sha256(np.ascontiguousarray(v).view('u1')).hexdigest())
                eq(manifest['fields'][k],dict(shape=list(v.shape),dtype=v.dtype.str,bytes=v.nbytes))
            totals.update(verify(i,law,arr,rec,errors))
            ids=[j for j,m in enumerate(MODES) if m!='named'];shared[i]=tuple(rec[k] for k in ('features_base_sha256','uniforms_sha256','warm_sha256','through_pre_sha256'))+(hashlib.sha256(arr['probabilities'][:,ids,:56].tobytes()).hexdigest(),)
            if (i-SEEDS.start+1)%6==0:print('Independent model replay',law,i-SEEDS.start+1,flush=True)
    return totals,errors,shared


@lru_cache(maxsize=1)
def tie_order():
    return np.array([sorted(range(2*N),key=lambda hh:f.rank_key(t,*divmod(hh,2))) for t in range(W,B)])

def decisions(p,theta,state):
    """Rank all directed scores first, independently suppressing the losing direction in each hour."""
    H=B-W
    take=[];ties=[];dt=[];p=p[:,:,W:];truth=theta[W:];gg=state[W:];ranks=np.argsort(tie_order(),axis=1)
    for obj in ('exclusive','busy'):
        pp=p[...,1:3].copy()
        if obj=='busy':pp+=p[...,3,None]
        both_orders=tie_order()
        dir_tie=pp[...,0]==pp[...,1]
        win=(pp[...,1]>pp[...,0])|(dir_tie&(ranks[:,1::2]<ranks[:,0::2]))
        data=np.where(np.arange(2)==win[...,None],pp,-np.inf).reshape(2,len(MODES),H,2*N)
        reordered=np.take_along_axis(data,both_orders[None,None],axis=-1)
        order=np.take_along_axis(np.broadcast_to(both_orders,data.shape),np.argsort(-reordered,kind='stable',axis=-1),axis=-1)[...,:6]
        chosen=data.max(axis=-1)
        prices=np.maximum(pp[...,0],pp[...,1]);threshold=np.take_along_axis(prices,order[...,-1:]//2,axis=-1)
        cutoff=(prices==threshold).sum(axis=-1)+(prices>threshold).sum(axis=-1)>6
        if obj=='exclusive':
            baseh=np.broadcast_to(order[:,0:1]//2,order.shape)
            held=2*baseh+np.take_along_axis(win,baseh,axis=-1)
            take.extend((order,held));ties.extend((cutoff,np.broadcast_to(cutoff[:,0:1],cutoff.shape)));dt.extend((dir_tie,dir_tie))
        else:take.append(order);ties.append(cutoff);dt.append(dir_tie)
    ids=np.stack(take,axis=2);hr=ids//2;side=ids%2
    physical=np.take_along_axis(np.broadcast_to(gg,hr.shape[:-1]+(N,)),hr,axis=-1)
    exclusive=(physical==1+side);opposite=(physical==2-side)
    hit=exclusive.copy();hit[:,:,2]|=physical[:,:,2]==3
    def pay(joints):
        joint=np.broadcast_to(joints,p.shape)
        prob=joint[...,1:3].reshape(2,len(MODES),H,128)
        both=np.take_along_axis(joint[...,3],hr[:,:,2],axis=-1)
        values=np.take_along_axis(np.broadcast_to(prob[:,:,None],ids.shape[:-1]+(128,)),ids,axis=-1)
        values[:,:,2]+=both
        return values
    expect=pay(truth);offered=pay(p)
    arrays=dict(assignments=ids,hits=hit,expected_hits=expect,selected_probability=offered)
    details=dict(north=side==0,exclusive_ok=exclusive,opposite_only=opposite,both_busy=physical==3,both_quiet=physical==0,hits=hit,expected_hits=expect)
    root=MODES.index('root');rootc=ids[:,root:root+1];same=hr[...,None]==(rootc//2)[...,None,:]
    on=same.any(axis=-1);roff=same.any(axis=-2);equal=(ids[...,None]==rootc[...,None,:]).any(axis=-1)
    details.update(common_hour=on,common_assignment=equal,flipped_direction=on&~equal,different_selected_hours=~on)
    for name,v in [('hits',hit.astype(float)),('expected_hits',expect)]:
        rv=v[:,root:root+1]
        counterpart=(same*rv[...,None,:]).sum(axis=-1)
        details[name+'_shared_switch']=np.where(on,v-counterpart,0.)
        details[name+'_added_hour']=np.where(on,0.,v);details[name+'_removed_hour']=np.where(roff,0.,rv)
    return arrays,details,np.stack(ties,axis=2),np.stack(dt,axis=2)

def score_dict(a):
    p=a['probabilities'][:,:,W:];theta=a['true_probabilities'][W:];state=a['label_states'][W:].astype(int)
    y=a['labels'][W:].astype(float)
    obs=-np.log(np.take_along_axis(p,np.broadcast_to(state,p.shape[:-1])[...,None],axis=-1)[...,0])
    expected=-np.sum(theta*np.log(p),axis=-1)
    cond=p[...,1:3]/p[...,1:3].sum(axis=-1,keepdims=True)
    lc=np.where(state==1,-np.log(cond[...,0]),np.where(state==2,-np.log(cond[...,1]),0.))
    ec=-np.sum(theta[...,1:3]*np.log(cond),axis=-1)
    marg=p[...,1:3]+p[...,3,None];activity=theta[...,1:3]+theta[...,3,None]
    lm=-np.log(np.where(y,marg,1-marg)).mean(axis=-1);em=-(activity*np.log(marg)+(1-activity)*np.log1p(-marg)).mean(axis=-1)
    return dict(joint=obs,conditional=lc,marginal=lm,expected_joint=expected,expected_conditional=ec,expected_marginal=em)

def export_law(args):
    law,fields=args;errors=Counter();metrics={}
    with np.load(OUT/(law+'.npz')) as values,np.load(OUT/'issued_schedules.npz') as schedules:
        for s in SEEDS:
            a={k:values[f'seed_{s}_{k}'] for k in ('probabilities','true_probabilities','label_states','labels')}
            numbers=score_dict(a);out,details,ties,dir_ties=decisions(a['probabilities'],a['true_probabilities'],a['label_states'])
            for k,v in out.items():
                original=schedules[f'{law}_{s}_{k}']
                if k in ('hits','assignments'):assert np.array_equal(v,original),(law,s,k)
                else:near(v,original,'scheduled_'+k,errors,5e-16)
            for w,(lo,hi) in WINDOWS.items():
                sl=slice(lo-W,hi-W);state=a['label_states'][lo:hi]
                gt=a['true_probabilities'][lo:hi,:,1:3].sum(axis=-1);n=(hi-lo)*N
                dic={k:v[:,:,sl].sum(axis=(-1,-2)) for k,v in numbers.items()}
                su={k:v[:,:,:,sl].sum(axis=(-1,-2)) for k,v in details.items()}
                true_disc=(state==1)|(state==2);dcount=int(true_disc.sum());mass=float(gt.sum())
                for ci,d in enumerate(CLOCKS):
                    for mi,m in enumerate(MODES):
                        score={k:float(v[ci,mi]) for k,v in dic.items()}
                        summ=dict(hours=n,complete=n,quiet=int((state==0).sum()),north_only=int((state==1).sum()),south_only=int((state==2).sum()),
                                  both=int((state==3).sum()),discordant=dcount,expected_discordant=mass,**score,**{k+'_per_hour':v/n for k,v in score.items()},
                                  conditional_per_discordant=score['conditional']/dcount,expected_conditional_per_discordant=score['expected_conditional']/mass)
                        decision={}
                        for j,name in enumerate(('exclusive','base_hours','busy')):
                            hrs=out['assignments'][ci,mi,j,sl]//2
                            ceiling=np.minimum(6,(true_disc if j!=2 else (state!=0)).sum(axis=-1)).sum() if j!=1 else np.take_along_axis(true_disc,hrs,axis=-1).sum()
                            col={k:float(v[ci,mi,j]) for k,v in su.items()}
                            decision[name]=dict(slots=(hi-lo)*6,**col,hindsight_hits=int(ceiling),cutoff_tied_panels=int(ties[ci,mi,j,sl].sum()),
                                                direction_ties=int(dir_ties[ci,mi,j,sl].sum()))
                            for k in ('hits','expected_hits'):score[name+'_'+k]=col[k]
                        metrics[law,s,d,w,m]=(score,summ,decision)
    return metrics,errors

def audit_tables(manifest,nworkers):
    metrics={};errors=Counter();counts=Counter();groups={}
    with ProcessPoolExecutor(max_workers=nworkers) as pool:
        for rows,err in pool.map(export_law,[(l,manifest['fields']) for l in LAWS]):
            metrics.update(rows)
            for k,v in err.items():errors[k]=max(errors[k],v)
    def key(r):return r['law'],int(r['seed']),int(r['delay']),r['window'],r['policy']
    for table,idx in [('seed_scores',1),('seed_decisions',2)]:
        for rec in csv.DictReader((OUT/(table+'.csv')).open()):
            vv=metrics[key(rec)][idx]
            if idx==2:vv=vv[rec['schedule']]
            for k,ex in vv.items():
                diff=abs(float(rec[k])-ex);assert diff<1e-9,(table,k,diff)
                errors['export_'+k]=max(errors['export_'+k],diff)
            counts[table]+=1
    with gzip.open(OUT/'seed_contrasts.csv.gz','rt') as fc:
        for rec in csv.DictReader(fc):
            law,d,w=rec['law'],rec['delay'],rec['window'];s=int(rec['seed']);m=rec['metric'];left,right=rec['left'],rec['right']
            d1,d2=(2,1) if d=='2-minus-1' else (int(d),int(d))
            v=metrics[law,s,d1,w,left][0][m]-metrics[law,s,d2,w,right][0][m]
            diff=abs(float(rec['difference'])-v);assert diff<1e-9,(m,diff)
            errors['export_paired_contrast']=max(errors['export_paired_contrast'],diff)
            group=groups.setdefault((law,d,w,left,right,m),{});assert s not in group;group[s]=v
            counts['seed_contrasts']+=1
    for rec in csv.DictReader((OUT/'paired_intervals.csv').open()):
        v=groups.pop(tuple(rec[k] for k in ('law','delay','window','left','right','metric')))
        eq(set(v),set(SEEDS));a=np.array(list(v.values()))
        mu=a.mean();half=1.96*a.std(ddof=1)/math.sqrt(len(a))
        for k,x in dict(n=len(a),mean=mu,lo=mu-half,hi=mu+half,lower=(a< -1e-8).sum(),tied=(abs(a)<=1e-8).sum(),higher=(a>1e-8).sum()).items():
            diff=abs(float(rec[k])-x);assert diff<1e-9,(k,diff)
            errors['interval_'+k]=max(diff,errors['interval_'+k])
        counts['paired_intervals']+=1
    assert not groups
    primary={law:{str(d):[metrics[law,s,d,'full','conditional'][0]['exclusive_hits']-metrics[law,s,d,'full','root'][0]['exclusive_hits'] for s in SEEDS] for d in CLOCKS} for law in LAWS}
    return counts,errors,primary

def main():
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--freeze',required=True);a.add_argument('--workers',type=int,default=3)
    a.add_argument('--tables',action='store_true');a.add_argument('--tables-only',action='store_true');opts=a.parse_args()
    eq(digest(HERE/'freeze.json'),opts.freeze)
    for p,h in json.loads((HERE/'freeze.json').read_text())['sha256'].items():eq(digest(ROOT/p),h,p)
    manifest=json.loads((OUT/'controlled.json').read_text())
    for k,v in dict(freeze_sha256=opts.freeze,policies=list(MODES),native_policies=list(f.MODES),search_policies=list(f.GATED),seeds=list(SEEDS),laws=list(LAWS),delays=list(CLOCKS)).items():eq(manifest[k],v)
    eq([f.canonical(x) for x in manifest['bank_entries']],f.bank_entries(tuple(range(J))))
    path=HERE/'ledger_verification.json'
    if not opts.tables_only:
        total=Counter();errors=Counter();shared={}
        with ProcessPoolExecutor(max_workers=opts.workers) as pool:
            for cc,ee,sh in pool.map(law_audit,[(l,manifest) for l in LAWS]):
                total.update(cc)
                for k,v in ee.items():errors[k]=max(errors[k],v)
                for s,ref in sh.items():eq(shared.setdefault(s,ref),ref)
        base=dict(status='PASS',freeze_sha256=opts.freeze,controlled_sha256=digest(OUT/'controlled.json'),
                  sources={v:digest(HERE/v) for v in ('tree_fixture.py','check_ledgers.py')},
                  seed_streams=120,clock_streams=240,model_trajectories=240*13,
                  original_joint_forecast_vectors=240*13*B*N,individual_probabilities=240*13*B*N*4,bank_weights=240*(B-W)*1331,
                  case_archives=manifest['ledgers'],event_archives=manifest['event_ledgers'],operations=total,maximum_absolute_errors=errors)
        path.write_text(json.dumps(base,indent=2,allow_nan=False)+'\n');print('Independent source ledgers PASS',flush=True)
    if opts.tables or opts.tables_only:
        base=json.loads(path.read_text());eq(base['controlled_sha256'],digest(OUT/'controlled.json'))
        counts,errors,primary=audit_tables(manifest,opts.workers)
        base.update(verified_table_rows=counts,table_errors=errors,primary_exclusive_differences=primary,actual_assignments_checked=240*13*3*192*6)
        base['export_files']={v:digest(OUT/v) for v in ('issued_schedules.npz','seed_scores.csv','seed_decisions.csv','seed_contrasts.csv.gz','paired_intervals.csv')}
        (HERE/'ledger_table_verification.json').write_text(json.dumps(base,indent=2,allow_nan=False)+'\n');print('Original schedules and tables PASS',counts,flush=True)
if __name__=='__main__':main()
