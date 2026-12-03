"""Independent original-odds replay for all synthetic parent-generated libraries."""
from collections import Counter
from functools import lru_cache
from itertools import combinations,product
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random

import numpy as np

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[3];OUT=HERE/'results'
PREVIOUS=HERE.parents[1]/'round_12/prototype/check_ledgers.py'
spec=importlib.util.spec_from_file_location('independent_panel_statistics',PREVIOUS)
pr=importlib.util.module_from_spec(spec);spec.loader.exec_module(pr)
near,same,digest=pr.near,pr.same,pr.digest
J,B,N,W,ON=12,216,64,24,56;E0=4*math.comb(J,2)+1
SEEDS=tuple(range(91600,91624));LAWS=('shared','one_overlap','disjoint','pair','stationary')
MODES=('base','warm_anchor','warm_two','warm_child','warm_flat','immediate','served_parent','flat','shifted_parent','ranked_generator','pair_residual')
GATED=MODES[-5:];DELAYS=(2,1); OFF=(-1.,-.5,.5,1.)
PRIMS=tuple(combinations(range(J),2))+tuple(combinations(range(J),3))
CAT=(None,)+tuple((*x,d) for x in PRIMS for d in OFF)
E=len(CAT); LOG10=math.log(10);RHO=2**(-.25)
CUBE=np.asarray(tuple(product((-1,1),repeat=J)),dtype=np.int8)
CUBE_PHI=np.column_stack([np.prod(CUBE[:,g],axis=1) for g in PRIMS]).astype(np.int8)
PER={'all':slice(W,None),'stable':slice(W,ON),'changed':slice(ON,None),'warm':slice(None,W)}


def raw(seed):
    coords=list(range(J));random.Random(seed+1_000_000).shuffle(coords)
    bits=np.empty((B,N,J),np.uint8);exo=np.empty((B,N));u=np.empty((B,N))
    rng=random.Random(seed)
    for t in range(B):
        for i in range(N):
            bits[t,i]=[rng.getrandbits(1) for _ in range(J)]
            exo[t,i]=2*rng.getrandbits(1)-1;u[t,i]=rng.random()
    z=2*bits.astype(np.int8)-1;h=.4*exo+.65*z[:,:,coords[0]]
    q=np.array([1/(1+math.exp(-v)) for v in h.ravel()]).reshape(B,N)
    masks=bits.astype(np.uint16)@(1<<np.arange(J)).astype(np.uint16)
    phi=np.stack([np.prod(z[:,:,g],axis=2) for g in PRIMS],axis=2).astype(np.int8)
    packed=np.ascontiguousarray(np.packbits(phi>0,axis=1,bitorder='little').transpose(0,2,1)).view('<u8').reshape(B,len(PRIMS))
    classes=np.minimum(packed,~packed)
    return coords[:6],bits,z,h,q,masks,u,phi,classes


def planted(coords,law):
    _,a,b,c,d,e=coords
    g={'shared':(a,b,c),'one_overlap':(a,c,d),'disjoint':(c,d,e),'pair':(c,d),'stationary':None}[law]
    return CAT.index((*sorted((a,b)),1.)),CAT.index((*sorted(g),-1.)) if g else 0


def delta(phi,i):
    return CAT[i][-1]*phi[...,(i-1)//4] if i else 0.


def odds(q,change):
    return q/(q+(1-q)*np.exp(-change))


def law_data(gen,law):
    coords,_,_,h,q,_,u,phi,_=gen;U,V=planted(coords,law)
    eta=h+delta(phi,U)
    if V:eta[ON:]+=delta(phi[ON:],V)
    theta=1/(1+np.exp(-eta));y=(u<theta).astype(np.uint8)
    truth=np.zeros((B,2),int);truth[:,0]=U;truth[ON:,1]=V
    return U,V,y,theta,truth


@lru_cache(maxsize=1000)
def library(m,A,P,named=0):
    pair=CAT[A][:-1] if A else None
    gen=pair if m in ('served_parent','warm_child') else None
    if m=='ranked_generator':gen=CAT[P][:-1] if P else None
    if m=='shifted_parent' and pair:gen=tuple(sorted((j+1)%J for j in pair))
    legal=[0]
    target=CAT[named][:-1] if named else None
    for i,x in enumerate(CAT[1:],1):
        p=x[:-1]
        if ((m in ('pair_residual','warm_two') and len(p)==2 and p!=pair) or
            (m in ('flat','immediate','warm_flat') and len(p)==3) or
            (m=='named' and p==target and p!=pair) or
            (gen is not None and len(p)==3 and set(gen)<=set(p))):
            legal.append(i)
    return gen,np.array(legal)


def direct_tables(q,phi,y,a):
    """Compute every ID's loss by sign groups, using Bernoulli losses in probability space."""
    fixed=delta(phi,a); all_cost=np.empty((len(q),E))
    def ll(p):return -np.log(np.where(y,p,1-p))
    all_cost[:,0]=ll(odds(q,fixed)).sum(axis=1)
    for d in (.5,1.):
        hi=ll(odds(q,fixed+d));lo=ll(odds(q,fixed-d))
        center=.5*(hi+lo).sum(axis=1)[:,None];difference=.5*(hi-lo)
        cross=np.einsum('bnk,bn->bk',phi,difference)
        all_cost[:,1+OFF.index(d)::4]=center+cross
        all_cost[:,1+OFF.index(-d)::4]=center-cross
    return all_cost


def warm_scores(loss,delay):
    score=np.zeros(loss.shape[1])
    for j in range(W-delay+1):score=RHO*score+loss[j,0]-loss[j]
    return score


class Context:
    def __init__(self,gen,law):
        self.gen=gen;self.U,self.V,self.y,self.theta,self.truth=law_data(gen,law)
        self.q=gen[4];self.phi=gen[7];self.classes=gen[8];self.cost={};self.windows={};self.pop={}
    def table(self,A):
        if A not in self.cost:
            v=direct_tables(self.q,self.phi,self.y,A);self.cost[A]=v;w=v.copy()
            for j in range(1,4):w[j:]+=v[:-j]
            self.windows[A]=w
        return self.cost[A]
    def commission(self,delay):
        raw=warm_scores(self.table(0)[:,:E0],delay)
        A=int(np.argmax(np.round(raw,12)));P=1+int(np.argmax(np.round(raw[1:],12)))
        resid=warm_scores(self.table(A),delay)
        return A,P,raw,resid
    def pred(self,t,A,r):
        return odds(self.q[t],delta(self.phi[t],A)+delta(self.phi[t],r))
    def population(self,A,post):
        key=(A,post)
        if key in self.pop:return self.pop[key]
        main=self.gen[0][0]
        correction=delta(CUBE_PHI,self.U)+(delta(CUBE_PHI,self.V) if post else 0)
        reference=delta(CUBE_PHI,A)
        exact=np.ones(E,dtype=bool)
        exact[0]=np.array_equal(np.broadcast_to(reference,len(CUBE)),correction)
        for j,d in enumerate(OFF):
            exact[1+j::4]=np.all(d*CUBE_PHI+np.asarray(reference).reshape(-1,1)==correction[:,None],axis=0)
        risks=np.zeros(E);bayes=0.
        for exo in (-1,1):
            eta=.4*exo+.65*CUBE[:,main]
            target=1/(1+np.exp(-(eta+correction)))
            ent=-target*np.log(target)-(1-target)*np.log1p(-target)
            bayes+=.5*ent.mean()
            def ce(off):
                pred=1/(1+np.exp(-(eta+reference+off)))
                return -target*np.log(pred)-(1-target)*np.log1p(-pred)
            risks[0]+=.5*ce(0).mean()
            for d in (.5,1.):
                plus,minus=ce(d),ce(-d);center=.25*np.mean(plus+minus)
                co=np.einsum('ik,i->k',CUBE_PHI,(plus-minus)/4)/len(CUBE)
                risks[1+OFF.index(d)::4]+=center+co;risks[1+OFF.index(-d)::4]+=center-co
        self.pop[key]=(risks,exact,bayes)
        return self.pop[key]


def trial(ctx,mode,d,scheme):
    A,P,raw,res=scheme
    gen,ids=library(mode,A,P,ctx.V)
    a=A if mode!='base' else 0;r=0
    if mode in ('warm_two','warm_child','warm_flat'):r=int(ids[np.argmax(np.round(res[ids],12))])
    initial=r;p=ctx.q.copy();sh=np.full_like(p,np.nan)
    resident=np.zeros(B,np.int16);nom=np.full(B,-1,np.int16);pend=np.full(B,-1,np.int16)
    sizes=np.zeros(B,int);searches=[];reviews=[];edits=[];pending=None
    start=(mode in (*GATED,'named','immediate'))
    for t in range(W,B+d):
        origin=t-d
        if origin==pending:
            old=int(resident[origin]);new=int(nom[origin]);target=ctx.y[origin]
            def loss(v):return float(-np.log(np.where(target,v,1-v)).sum())
            ls,lt=loss(p[origin]),loss(sh[origin]);gain=ls-lt;yes=gain>=LOG10;apply=yes and t<B
            reviews.append(dict(t=origin,old=old,new=new,inc=ls,trial=lt,gain=gain,yes=yes,installed=apply,
                terminal=t>=B,effective=t if apply else None))
            if apply:r=new;edits.append((t,old,new))
            pending=None
        if t>=B:continue
        if start and pending is None:
            values=ctx.windows[a][origin,ids];ordered=np.round(values,10);i=int(np.argmin(ordered));winner=int(ids[i])
            oldcost=ctx.windows[a][origin,r];strict=ordered[i]<np.round(oldcost,10)
            sizes[t]=len(ids);searches.append(dict(t=t,history=list(range(origin-3,origin+1)),old=r,best=winner,inc=oldcost,cost=values[i],strict=strict))
            if strict:
                if mode=='immediate':edits.append((t,r,winner));r=winner
                else:pending=t;nom[t]=winner;sh[t]=ctx.pred(t,a,winner)
        if pending is not None:pend[t]=pending
        p[t]=ctx.pred(t,a,r);resident[t]=r
    panels=np.full(B,-1,np.int16)
    key=ctx.classes[:,(ids[1::4]-1)//4]
    panels[W:]=1 if key.shape[1]==0 else 5+4*np.count_nonzero(np.diff(np.sort(key[W:],axis=1),axis=1),axis=1)
    rr0,e0,h0=ctx.population(a,False);rr1,e1,h1=ctx.population(a,True)
    exact=np.zeros(B,bool);exact[W:ON]=e0[resident[W:ON]];exact[ON:]=e1[resident[ON:]]
    pop=np.empty(B);pop[:W]=ctx.population(0,False)[0][0];pop[W:ON]=rr0[resident[W:ON]];pop[ON:]=rr1[resident[ON:]]
    return dict(a=a,A=A,P=P,generator=gen,ids=ids,init=initial,p=p,shadow=sh,resident=resident,nom=nom,pend=pend,
                sizes=sizes,ranks=searches,reviews=reviews,edits=edits,panel=panels,exact=exact,pop=pop)


def check_source(gen,ctx,row,arrays):
    coords,bits,z,h,q,masks,u,_,_=gen
    assert np.array_equal(arrays['exogenous_signs'],np.where(h-.65*z[:,:,coords[0]]>0,1,-1))
    for key,val in (('bases',q),('feature_masks',masks),('label_uniforms',u),('labels',ctx.y),('valid',np.ones_like(ctx.y,bool)),('true_entry_ids',ctx.truth)):
        assert np.array_equal(arrays[key],val),key
    assert tuple(row['feature_order'][:6])==tuple(coords)
    same(row,dict(coordinates=dict(zip(('main','A','B','C','D','E'),coords)),U=ctx.U,V=ctx.V,named_residual=list(CAT[ctx.V][:-1]) if ctx.V else []))
    dummy=np.column_stack((q.astype('>f8').view('u1').reshape(-1,8),bits.reshape(-1,J),ctx.y.ravel())).astype(np.uint8)
    for k,bs in (('warm_sha256',dummy[:W*N].tobytes()),('through_pre_sha256',dummy[:ON*N].tobytes()),('input_sha256',dummy.tobytes()),
                 ('uniforms_sha256',u.astype('>f8').tobytes()),('features_base_sha256',bits.tobytes()+q.astype('>f8').tobytes())):
        assert row[k]==hashlib.sha256(bs).hexdigest()


def check_events(mode,d,rec,trial,ctx,scheme,errors):
    z=trial;A,P,orig,warm=scheme;lib=z['ids'];counts=Counter()
    assert list(lib)==rec['eligible_residual_ids']
    c=rec['commission']
    if mode=='base':assert c is None
    else:
        same(c,dict(anchor_id=A,ranked_parent_id=P,generator_pair=list(z['generator']) if z['generator'] else None,
              eligible_residual_ids=lib.tolist(),arrived_warm_block_ids=list(range(W-d+1)),pending_warm_block_ids=list(range(W-d+1,W)),
              arrived_warm_valid_rows=(W-d+1)*N,selected_residual_id=z['init'] if mode in ('warm_two','warm_child','warm_flat') else None))
        near(c['original_scores_at_cut'],orig,'warm_pair_scores',errors,1e-11)
        if mode in ('warm_two','warm_child','warm_flat'):near(c['residual_scores_at_cut'],warm[lib],'warm_residual_scores',errors,1e-11)
        else:assert c['residual_scores_at_cut'] is None
    for r,x in zip(z['ranks'],rec['rankings'],strict=True):
        same(x,dict(block_id=r['t'],history_block_ids=r['history'],history_valid_rows=4*N,incumbent_id=r['old'],winner_id=r['best'],
             neighborhood_size=len(lib),strict=r['strict']))
        for f,v in (('incumbent_loss',r['inc']),('winner_loss',r['cost'])):
            near(x[f],v,'historical_loss',errors,2e-12)
            near(x[f.replace('loss','rounded_loss')],np.round(v,10),'historical_rounded_loss',errors,1.1e-10)
    counts['ranked_issues']+=len(z['ranks']);counts['ranked_candidate_states']+=len(z['ranks'])*len(lib)
    for r,x in zip(z['reviews'],rec['reviews'],strict=True):
        t,old,new=r['t'],r['old'],r['new']
        action='fill' if not old else 'delete' if not new else 'swap'
        same(x,dict(block_id=t,anchor_id=A,incumbent_id=old,nominee_id=new,
             terminal=r['terminal'],valid_count=N,qualified=r['yes'],installed=r['installed'],action=action if r['installed'] else None,
             release_before_issue=None if r['terminal'] else t+d,effective_issue_id=r['effective']))
        for k,v in (('gain',r['gain']),('challenger_loss',r['trial']),('incumbent_loss',r['inc']),('threshold',LOG10)):
            near(x[k],v,'fresh_'+k,errors,2e-12)
        counts.update(dict(reviews=1,confirmed_installs=int(r['installed']),terminal_reviews=int(r['terminal']),
                           qualified_terminal=int(r['yes'] and r['terminal'])))
    if mode=='immediate':
        for (t,old,new),e in zip(z['edits'],rec['immediate_edits'],strict=True):
            same(e,dict(block_id=t,old_id=old,new_id=new,effective_issue_id=t,action='fill' if not old else 'delete' if not new else 'swap'))
        counts['immediate_edits']=len(z['edits'])
    else:assert not rec['immediate_edits']
    return counts


def population_rows(ctx,tr,mode,seed,law,d):
    rows=[];A,P=tr['A'],tr['P'];a=tr['a']
    for phase,lo,hi,post in (('stable',W,ON,False),('changed',ON,B,True)):
        signal=ctx.V if post else 0;lib=tr['ids'] if mode in (*GATED,'immediate','named') else np.asarray([tr['init']])
        risk,exact,bayes=ctx.population(a,post);opt=float(np.min(risk[lib]));good=lib[risk[lib]<opt+1e-13]
        target=CAT[signal][:-1] if signal else None;occ=tr['resident'][lo:hi]
        reachable=not signal or any(CAT[r][:-1]==target for r in lib if r)
        kind='correct' if A==ctx.U else 'empty' if not A else 'wrong_coefficient' if CAT[A][:-1]==CAT[ctx.U][:-1] else 'wrong_pair'
        rows.append(dict(law=law,seed=seed,delay=d,phase=phase,policy=mode,actual_anchor=A,ranked_pair=P,anchor_stratum=kind,
            physical_target_reachable=int(reachable),signed_residual_reachable=int(signal in lib),exact_function_representable=int(exact[lib].any()),
            library_size=len(lib),bayes=bayes,best_residual=int(good.min()),tied_best=len(good),best_risk=opt,excess_above_bayes=opt-bayes,
            exact_issued_blocks=int(exact[occ].sum()),denominator_blocks=hi-lo,mean_issued_population_risk=float(risk[occ].mean()),
            excess_over_library_optimum=float(risk[occ].mean()-opt)))
    return rows


def verify(gen,law,record,arr,errors):
    ctx=Context(gen,law);check_source(gen,ctx,record,arr)
    near(arr['true_probabilities'],ctx.theta,'true_probability',errors,1e-15)
    counts=Counter();pop=[];metrics={}
    for ci,d in enumerate(DELAYS):
        hist=np.full((B,4),-1)
        for t in range(d,B):
            ids=list(range(max(0,t-d-3),t-d+1));hist[t,-len(ids):]=ids
        due=np.arange(B)+d;due[due>=B]=-1
        assert np.array_equal(arr['release_before_issue'][ci],due) and np.array_equal(arr['history_block_ids'][ci],hist)
        scheme=ctx.commission(d)
        for k,m in enumerate((*MODES,'named')):
            tr=trial(ctx,m,d,scheme);oracle=m=='named'
            event=record['clocks'][str(d)]['oracle'] if oracle else record['clocks'][str(d)]['policies'][m]
            def col(key):return arr['oracle_'+key][ci] if oracle else arr[key][ci,k]
            def gatecol(key):return arr['oracle_'+key][ci] if oracle else arr[key][ci,GATED.index(m)]
            pp=col('probabilities');near(pp,tr['p'],'issued_'+m,errors,5e-14)
            actual=-np.log(np.where(ctx.y,pp,1-pp))
            risk=-np.log(pp)*ctx.theta-np.log1p(-pp)*(1-ctx.theta)
            near(col('expected_losses'),risk,'case_expected_loss',errors,6e-15)
            A,P=scheme[:2]; a=np.full(B,-1);pmeta=a.copy()
            if m!='base':a[W:]=A;pmeta[W:]=P
            act=np.zeros((B,2),int);ii=0
            if m!='base' and A:act[W:,0]=A;ii=1
            act[:,ii]=tr['resident']
            lc=np.full(B,-1);lc[W:]=len(tr['ids'])
            for key,val in (('active_ids',act),('anchor_ids',a),('ranked_parent_ids',pmeta),('residual_ids',tr['resident']),
                    ('neighbor_counts',tr['sizes']),('library_counts',lc),('panel_unique_counts',tr['panel']),('function_match',tr['exact'])):
                assert np.array_equal(col(key),val),(key,m,d)
            assert event['forecast_sha256']==hashlib.sha256(pp.astype('>f8').tobytes()).hexdigest()
            if m in (*GATED,'named'):
                for key,val in (('nominee_ids',tr['nom']),('pending_review_blocks',tr['pend'])):
                    assert np.array_equal(gatecol(key),val),(key,m,d)
                near(gatecol('shadow_probabilities'),tr['shadow'],'prelabel_nominee',errors,5e-14)
            counts.update(check_events(m,d,event,tr,ctx,scheme,errors))
            resources(m,tr,d,event)
            pop.extend(population_rows(ctx,tr,m,record['seed'],law,d))
            for phase,span in PER.items():
                metrics[d,m,phase]=dict(loss=float(np.sum(actual[span])),risk=float(np.sum(risk[span])),valid=ctx.y[span].size,
                                         exact_cases=np.count_nonzero(tr['exact'][span])*N)
    target=ctx.theta;yy=ctx.y
    achieved=-np.log(np.where(yy,target,1-target));bayes=-target*np.log(target)-(1-target)*np.log1p(-target)
    for d in DELAYS:
        for phase,span in PER.items():
            n=yy[span].size
            metrics[d,'bayes',phase]=dict(loss=float(achieved[span].sum()),risk=float(bayes[span].sum()),valid=n,exact_cases=n)
    return metrics,pop,counts


def resources(mode,t,d,rec):
    lib=t['ids'];A=t['a'];nr=len(t['ranks']); hist_rows=4*N*nr;nt=(len(lib)-1)//4
    fixed=mode in ('warm_flat','warm_child','warm_two'); active=mode in (*GATED,'named','immediate')
    warm,cut,w=(rec['work'][k] for k in ('warm','cut_work','scored'))
    n=W-d+1; reviews=t['reviews']; mult=N*int(bool(A))
    age=4*N*(8+J+1)
    same(rec['work'],dict(pending_blocks=[],pending_review_block=None,pending_rows=0,pending_payload_bytes=0,terminal=True,
        history_numeric_bytes=age if active else 0,archive_bytes=0,eligible_ids=lib.tolist(),residual_physical_count=nt))
    for ww,nb,term in ((warm,W,0),(w,B-W,d)):
        same(ww,dict(issue_blocks=nb,issued_rows=nb*N,release_blocks=nb,released_rows=nb*N,
                     valid_rows=nb*N,missing_rows=0,terminal_releases=term))
    if mode!='base':
        same(warm,dict(raw_score_blocks=n,raw_candidate_rows=n*N*E0,raw_base_losses=n*N,raw_offset_losses=4*n*N,
              raw_contraction_terms=2*n*N*math.comb(J,2),raw_sign_multiplications=n*N*math.comb(J,2),score_decay_entries=n*E0))
    else:same(warm,dict(raw_score_blocks=0))
    if fixed:
        same(cut,dict(archive_reread_blocks=n,archive_reread_rows=n*N,archive_reread_valid=n*N,
             residual_score_blocks=n,residual_candidate_rows=n*N*len(lib),residual_contraction_terms=2*n*N*nt,
             residual_offset_losses=4*n*N*bool(nt)))
    if active:
        exponent=len(CAT[lib[1]])-2 if nt else 0
        additional=bool(nt and t['generator'] is not None and (not A or CAT[A][:-1]!=t['generator']))
        products=nt+int(additional) if t['generator'] is not None else nt*exponent
        same(w,dict(history_searches=nr,ranked_entries=nr*len(lib),history_reread_rows=hist_rows,
             history_reread_valid_rows=hist_rows,history_reread_blocks=4*nr,history_candidate_rows=hist_rows*len(lib),
             history_pair_products=hist_rows*nt,history_anchor_products=int(bool(A))*hist_rows,
             history_generator_products=int(additional)*hist_rows,history_sign_multiplications=products*hist_rows,
             history_offset_losses=4*hist_rows*bool(nt),history_contraction_terms=2*hist_rows*nt,history_base_losses=hist_rows,
             nominations=len(reviews),reviews=len(reviews),qualified_reviews=sum(r['yes'] for r in reviews),
             installations=sum(r['installed'] for r in reviews),terminal_qualified_uninstalled=sum(r['terminal'] and r['yes'] for r in reviews),
             zero_valid_reviews=0,review_loss_rows=2*N*len(reviews),immediate_edits=len(t['edits']) if mode=='immediate' else 0))


def difference_stats(values,tol=1e-8):
    x=np.asarray(values,float);mu=float(x.mean());half=1.96*float(x.std(ddof=1))/math.sqrt(len(x))
    return dict(n=len(x),mean=mu,lo=mu-half,hi=mu+half,negative=int((x< -tol).sum()),
                tied=int((abs(x)<=tol).sum()),positive=int((x>tol).sum()))


def check_csv(metrics,rows,errors):
    import csv
    def csvrows(name):
        with (OUT/name).open(newline='') as f:yield from csv.DictReader(f)
    count=Counter(); keys=['law','seed','delay','phase','policy']
    popkey=lambda r:tuple(str(r[k]) for k in keys)
    population={popkey(r):r for r in rows}
    for row in csvrows('population.csv'):
        own=population.pop(popkey(row))
        for key,value in own.items():
            if isinstance(value,float):near(float(row[key]),value,'population_'+key,errors,3e-13)
            else:assert str(value)==row[key],(row[key],value)
        count['population']+=1
    assert not population
    def lookup(r,klabel):
        return metrics[r['law'],int(r['seed']),int(r['delay']),r[klabel],r['window']]
    allexpected=set(k for k in metrics if k[-1]!='warm')
    for row in csvrows('seed_scores.csv'):
        m=lookup(row,'policy');n=m['valid']
        same(row,dict(cases=str(n)))
        for k,val in (('observed_nats',m['loss']),('expected_nats',m['risk']),('observed_nats_per_case',m['loss']/n),
                      ('expected_nats_per_case',m['risk']/n)):
            near(float(row[k]),val,'export_'+k,errors,5e-10)
        allexpected.remove((row['law'],int(row['seed']),int(row['delay']),row['policy'],row['window']))
        count['seed_scores']+=1
    assert not allexpected
    groups={}
    for row in csvrows('seed_contrasts.csv'):
        delay=row['delay'];d1,d2=(2,1) if delay=='2-minus-1' else (int(delay),int(delay))
        law,seed,phase=row['law'],int(row['seed']),row['window']
        x=metrics[law,seed,d1,row['left'],phase];y=metrics[law,seed,d2,row['right'],phase]
        for k,val in (('observed',x['loss']-y['loss']),('expected',x['risk']-y['risk']),
                      ('exact_fraction',(x['exact_cases']-y['exact_cases'])/x['valid'])):
            near(float(row[k]),val,'export_'+k,errors,6e-10)
            vs=groups.setdefault((law,delay,phase,row['left'],row['right'],k),{});assert seed not in vs;vs[seed]=val
        count['seed_contrasts']+=1
    for row in csvrows('paired_intervals.csv'):
        key=tuple(row[k] for k in ('law','delay','window','left','right','metric'));v=groups.pop(key);assert set(v)==set(SEEDS)
        for name,val in difference_stats(list(v.values()),1e-12 if key[-1]=='exact_fraction' else 1e-8).items():
            near(float(row[name]),val,'aggregate_'+name,errors,6e-10)
        count['intervals']+=1
    assert not groups
    return count


def main(compare_exports=False):
    lock=HERE/'freeze.json';freeze='70e7a711474089ef632977ecaefcd531d4c68eba98850b5540fdb2bd17f37aa5'
    assert digest(lock)==freeze
    for src,value in json.loads(lock.read_text())['sha256'].items():assert digest(ROOT/src)==value,src
    doc=json.loads((OUT/'controlled.json').read_text());same(doc,dict(freeze_sha256=freeze,seeds=list(SEEDS),laws=list(LAWS),policies=list(MODES),
        search_policies=list(GATED),delays=list(DELAYS),oracle='named',width=J,warm_blocks=W,scored_blocks=B-W,block_rows=N,
        entries=[list(e) if e else None for e in CAT],phase_ranges=dict(warm=[0,W],stable=[W,ON],changed=[ON,B],all=[W,B])))
    errors=Counter();totals=Counter();details=[];metrics={};prefixes={}
    for law in LAWS:
        desc=doc['conditions'][law];arc=desc['archive'];journal=desc['events']
        assert digest(OUT/arc)==doc['ledgers'][arc] and digest(OUT/journal)==doc['event_ledgers'][journal]
        field_meta=doc['fields']
        with np.load(OUT/arc,allow_pickle=False) as pack,gzip.open(OUT/journal,'rt') as f:
            assert set(pack.files)=={f'seed_{seed}_{field}' for seed in SEEDS for field in field_meta}
            for i,(seed,meta,line) in enumerate(zip(SEEDS,desc['seeds'],f,strict=True)):
                row=json.loads(line);same(row,meta);assert (row['law'],row['seed'])==(law,seed)
                arr={k:pack[f'seed_{seed}_{k}'] for k in field_meta}
                for k,mat in arr.items():
                    same(field_meta[k],dict(dtype=mat.dtype.str,shape=list(mat.shape),bytes=mat.nbytes))
                    assert row['array_sha256'][k]==hashlib.sha256(np.ascontiguousarray(mat).view('u1')).hexdigest()
                prefix=(row['warm_sha256'],row['through_pre_sha256'],row['features_base_sha256'],row['uniforms_sha256'],
                        hashlib.sha256(arr['probabilities'][:,:,:ON].copy().tobytes()).hexdigest())
                assert prefixes.setdefault(seed,prefix)==prefix
                score,cube,operations=verify(raw(seed),law,row,arr,errors);totals.update(operations);details.extend(cube)
                for (d,m,phase),val in score.items():metrics[law,seed,d,m,'full' if phase=='all' else phase]=val
                if (i+1)%6==0:print(law,i+1,'of',len(SEEDS),'paths, full cube and journal matched',flush=True)
    primary={}
    for law in LAWS:
        primary[law]={}
        for d in DELAYS:
            dif=[metrics[law,s,d,'served_parent','full']['loss']-metrics[law,s,d,'flat','full']['loss'] for s in SEEDS]
            primary[law][str(d)]=difference_stats(dif)
    receipt=dict(status='PASS',freeze_sha256=freeze,manifest_sha256=digest(OUT/'controlled.json'),case_archives=doc['ledgers'],event_archives=doc['event_ledgers'],
        sources={p.relative_to(ROOT).as_posix():digest(p) for p in (Path(__file__),PREVIOUS,pr.HELPER,pr.prev.HELPER)},
        independent_streams=len(SEEDS)*len(LAWS),clock_streams=len(SEEDS)*len(LAWS)*len(DELAYS),operational_paths=240*len(MODES),named_diagnostic_paths=240,
        issued_and_casewise_risk_values_per_quantity=240*(1+len(MODES))*B*N,full_cube_profiles=8192,full_cube_policy_phase_records=len(details),
        operations=totals,served_parent_minus_flat=primary,maximum_absolute_errors=errors)
    if compare_exports:
        receipt['verified_export_rows']=check_csv(metrics,details,errors)
        receipt['export_sha256']={f:digest(OUT/f) for f in ('population.csv','seed_scores.csv','seed_contrasts.csv','paired_intervals.csv')}
    name='ledger_table_verification.json' if compare_exports else 'ledger_verification.json'
    (HERE/name).write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')
    print('PASS',totals)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--tables',action='store_true',help='Additionally compare the published population and score CSVs.')
    main(parser.parse_args().tables)
