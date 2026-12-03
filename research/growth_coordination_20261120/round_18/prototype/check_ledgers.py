"""Independent replay of original likelihoods, H8 evidence, predictable exposures and worst completions."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import random
import sys
import numpy as np

import budget_fixture as f
HERE=Path(__file__).resolve().parent
OUT=HERE/'results';ROOT=HERE.parents[3]
OLD=HERE.parents[1]/'round_17/prototype/check_ledgers.py'
spec=importlib.util.spec_from_file_location('r17_independent',OLD)
r17=importlib.util.module_from_spec(spec);spec.loader.exec_module(r17)
older=r17.prior
near,same,digest=older.near,older.same,older.digest
W,N,B,ON=24,64,216,56
LAWS=('replace','persist','reverse','pulse','weak');SEEDS=range(91800,91824)
SINGLE=('base','warm_anchor','bank','empty_h8','reference','proposal');MODES=(*SINGLE,*f.WRAPPERS)
TYPES=('base','warm_anchor','bank','fitted_h8','warm_fitted','fitted_h8')
CLOCKS=(2,1);WINDOWS=r17.PER
PROTECTED=tuple(f.BUDGETS);ZERO=r17.ZERO

class Stream(r17.Context):
    def __init__(self,seed,law):
        g=older.raw(seed);self.gen=g
        coords=list(range(12));random.Random(seed+1000000).shuffle(coords)
        self.coords=coords[:7]
        _,a,b,c,d,e,k=self.coords
        assert self.coords[:6]==g[0]
        self.U=older.CAT.index((*sorted((a,b)),1.))
        self.T=r17.PHYS.index(tuple(sorted((a,b,c))))
        self.V=r17.PHYS.index(tuple(sorted((d,e,k))))
        self.ids=np.full(B,self.T);self.coef=np.full(B,-.625)
        if law in ('replace','pulse'):self.ids[ON:ON+16 if law=='pulse' else None]=self.V
        if law=='reverse':self.coef[ON:]=.625
        if law=='weak':
            self.ids[:ON]=0;self.coef[:ON]=0.;self.coef[ON:]=-.25
        added=np.take_along_axis(g[7],np.broadcast_to((self.ids-1)[:,None,None],(B,N,1)),axis=2)[:,:,0]*self.coef[:,None]
        self.theta=r17.sigmoid(g[3]+older.delta(g[7],self.U)+added)
        self.y=(g[6]<self.theta).astype('u1')
        single=older.direct_tables(g[4],g[7],self.y,0)
        self.pair_scores={d:older.warm_scores(single[:,:older.E0],d) for d in CLOCKS}
        self.group={};self.A={d:int(np.argmax(np.round(self.pair_scores[d],12))) for d in CLOCKS}


def warm_gate(ctx,d):
    g=ctx.grouped(ctx.A[d]);ids=r17.eligible('fitted_h8',ctx.A[d],ctx.T)
    S=g.warm_fit(d,ids);warm=S;ticket=None;outstanding={}
    served=ctx.gen[4].copy();shadow=np.full_like(served,np.nan);inc_shadow=shadow.copy()
    path=np.zeros((B,2));new=np.full((B,2),np.nan);chall=new.copy()
    origin=np.full(B,-1);stage=origin.copy();pending=origin.copy()
    reviews=[];progress=[];ranks=[]
    for t in range(W,B+d):
        b=t-d
        if b in outstanding:
            quote,k=outstanding.pop(b)
            x=dict(o=quote['origin'],t=b,k=k,S=quote['s'],T=quote['t'],used=quote is ticket,discarded=quote is not ticket)
            if x['used']:
                y=ctx.y[b]
                ll0=-np.log(np.where(y,inc_shadow[b],1-inc_shadow[b])).sum()
                ll1=-np.log(np.where(y,shadow[b],1-shadow[b])).sum();gain=float(ll0-ll1)
                quote['used'].append(b);n=len(quote['used']);quote['gain']+=gain
                x.update(l0=ll0,l1=ll1,gain=gain,cg=quote['gain'],n=n,valid=N*n)
                G=quote['gain']
                reason=('upper' if G>=math.log(10) else 'lower' if G<=-math.log(10) else 'horizon' if n==8 else
                        'terminal_censored' if t>=B and n==len(quote['issued']) else None)
                if reason:
                    passed=reason=='upper';apply=passed and t<B
                    reviews.append(dict(**x,reason=reason,qualified=passed,installed=apply,tail=t>=B,effective=t if apply else None,
                                        issued=quote['issued'][:],discard=quote['issued'][n:]))
                    if apply:S=quote['t']
                    ticket=None
            progress.append(x)
        if t>=B:continue
        if ticket is None:
            T,ls,lt,strict=g.rank(t-d,'fitted_h8',ids,S)
            ranks.append(dict(t=t,S=S,T=T,l0=ls,lt=lt,strict=strict))
            if strict:
                ticket=dict(origin=t,s=S,t=T,issued=[],used=[],gain=0.);new[t]=T
        path[t]=S;served[t]=g.p(t,S)
        if ticket:
            pending[t]=ticket['origin']
            if len(ticket['issued'])<8:
                ticket['issued'].append(t);stage[t]=len(ticket['issued'])
                origin[t]=ticket['origin'];chall[t]=ticket['t']
                shadow[t]=g.p(t,ticket['t']);inc_shadow[t]=served[t]
                outstanding[t]=(ticket,stage[t])
    return dict(p=served,shadow=shadow,incshadow=inc_shadow,res=path,new=new,shstate=chall,origins=origin,
                idx=stage,pending=pending,progress=progress,events=reviews,ranks=ranks,imm=[],warm=warm)


def underlying(ctx,arr,policies,clock,err,counts):
    d=CLOCKS[clock];r17.numerical_checks(ctx,d,err);paths={}
    for j,(mode,oldmode) in enumerate(zip(SINGLE,TYPES,strict=True)):
        rec=policies[mode];tr=warm_gate(ctx,d) if mode=='proposal' else r17.simulate(ctx,oldmode,d)
        paths[mode]=tr
        # Verify the warm-start selection through the fixed oracle, then use the same
        # ordinary R17 gate contract for every subsequent rank and prospective label.
        journal=rec
        if mode=='proposal':
            r17.state(rec['commission'],'selected_residual',tr['warm'],err)
            fixed=policies['reference']['commission']
            for k in ('anchor_id','selected_residual_id','selected_residual_coef','original_scores_at_cut','selection'):
                assert rec['commission'][k]==fixed[k],k
            cut=dict(rec['commission'],selected_residual_id=None,selected_residual_coef=None)
            journal=dict(rec,commission=cut)
        totals,sizes=r17.validate_journal(journal,tr,ctx,oldmode,d,err)
        counts.update(totals)
        def field(key):return arr[key][clock,j]
        assert np.array_equal(sizes,field('neighbor_counts'))
        a=np.full(B,-1);a[W:]=-1 if mode=='base' else ctx.A[d]
        assert np.array_equal(a,field('anchor_ids')) and np.array_equal(tr['res'][:,0],field('residual_tuple_ids'))
        near(field('residual_coefficients'),tr['res'][:,1],'structural_coefficient',err,1.5e-12)
        near(field('probabilities'),tr['p'],'underlying_p_'+mode,err,5e-13)
        if mode in ('empty_h8','proposal'):
            si=('empty_h8','proposal').index(mode)
            def gated(key):return arr[key][clock,si]
            for key,old in (('nominee',tr['new']),('shadow',tr['shstate'])):
                assert np.array_equal(gated(key+'_tuple_ids'),np.nan_to_num(old[:,0],nan=-1))
                near(gated(key+'_coefficients'),old[:,1],'shadow_coefficient',err,1.5e-12)
            for key,x in (('review_origins',tr['origins']),('shadow_indices',tr['idx']),('pending_review_blocks',tr['pending'])):
                assert np.array_equal(gated(key),x),key
            near(gated('shadow_probabilities'),tr['shadow'],'challenger_p',err,5e-13)
            near(gated('shadow_incumbent_probabilities'),tr['incshadow'],'prospective_incumbent_p',err,5e-13)
        if mode=='bank':near(arr['bank_weights'][clock],tr['weights'],'bank_weights',err,4e-13)
    a=paths['reference'];b=paths['proposal']
    assert a['warm']==b['warm'] and np.array_equal(arr['probabilities'][clock,4,W],arr['probabilities'][clock,5,W])
    return paths


def maxerr(key,absval,errors,tol):
    v=float(absval);assert np.isfinite(v) and v<=tol,(key,v,tol)
    errors[key]=max(errors[key],v)


def dense_binary64_prices(r,p,x):
    """Dense price in the published arithmetic convention, including stable far tails."""
    den=np.where(p>=r,1-r,r)
    complement=np.where(p>=r,1-p,p)/den
    frac=np.abs(p-r)/den*x[:,None]
    out=-np.log1p(-frac)
    far=frac>.5
    alt=(1-x[:,None])+x[:,None]*complement
    out[far]=-np.log(alt[far])
    return out


def wraps(ctx,arr,records,ci,errors,counts):
    d=CLOCKS[ci];r,p=arr['probabilities'][ci,4:6];y=ctx.y
    delta=np.where(p>=r,(p-r)/(1-r),(r-p)/r)
    near(arr['row_d'][ci],delta,'row_d',errors,2e-15)
    full=-np.log1p(-delta).sum(axis=1);frontier={}
    for mi,mode in enumerate(f.WRAPPERS):
        prot=mode in f.BUDGETS;rec=records[mode]
        m=arr['probabilities'][ci,6+mi];x=arr['exposures'][ci,mi]
        close_y=np.where(y,m,1-m);close_r=np.where(y,r,1-r);close_p=np.where(y,p,1-p)
        actual=np.sum(np.log(close_y)-np.log(close_r),axis=1)
        # Per-row extrema refer to the emitted binary64 m, independently of the price.
        adverse=np.maximum(np.log(r)-np.log(m),np.log1p(-r)-np.log1p(-m))
        assert len(rec['issues'])==len(rec['releases'])==B
        near(m,r+(p-r)*x[:,None],'wrapper_probability',errors,3e-15)
        opens={};cash=f.BUDGETS.get(mode,0.)*N;budget=cash
        min_free=cash;validgain=0.;pess=0.;lane_score=np.zeros(d)
        min_margin=math.inf;largest_settled_loss=0.;discarded=0.;largest_hold=0.
        expert=np.zeros((d,2));served=np.zeros(d);quote={}
        if prot:
            j=PROTECTED.index(mode);charges=arr['protected_row_charges'][ci,j]
            model=-np.log1p(-x[:,None]*delta)
            near(charges,model,'all_row_reservations',errors,2e-14)
            maxerr('emitted_loss_above_reservation',max(0.,(adverse-charges).max()),errors,2e-15)
            w=charges.sum(axis=1)
            priced=dense_binary64_prices(r,p,x)
            assert np.array_equal(priced,charges)
            rounded_totals=np.array([math.fsum(v) for v in priced])
            successor=dense_binary64_prices(r,p,np.nextafter(x,1.))
            upper=np.array([math.fsum(v) for v in successor])
            caps=np.array([v['capacity'] for v in rec['issues']])
            assert np.all(rounded_totals<=caps)
            assert np.all((x==1)|(upper>caps)|((x==0)&(caps==0)))
            assert np.array_equal(rounded_totals,arr['issue_reservations'][ci,j])
            counts['strict_next_float_maximality_checks']+=int(((x>0)&(x<1)).sum())
            near(w,arr['issue_reservations'][ci,j],'summed_issue_reserve',errors,2e-13)
        for op,t,tail in f.old.schedule(B,d):
            issued=op=='issue';rr=rec['issues' if issued else 'releases'][t]
            assert rr['block_id']==t and rr['row_count']==N
            before=cash;held=sum(opens.values());free=before-held;k=t%d
            if prot:
                if issued:
                    cap=max(0.,free/2)
                    if full[t]<=cap-2e-12 or full[t]==0:assert x[t]==1,(mode,t,x[t],full[t],cap)
                    # Monotone W gives a global optimum; the price residual at each
                    # restricted solution checks it without reproducing native bisection.
                    if x[t]<1:
                        maxerr('optimality_residual_nats',abs(w[t]-cap),errors,2e-10)
                        assert full[t]+2e-10>=cap
                    else:assert w[t]<=cap+2e-10
                    quote[t]=cap
                    opens[t]=w[t]
                else:
                    v=opens.pop(t);assert abs(v-w[t])<1e-13
                    validgain+=actual[t];pess+=actual[t]
                    cash+=min(0.,actual[t]) if mode=='no_reinvest' else actual[t]
                    if mode=='no_reinvest':discarded+=max(0.,actual[t])
                    assert rr['terminal']==tail and rr['release_before_issue']==(None if tail else t+d)
                    assert rr['valid_count']==N and rr['missing_count']==0
                    near(rr['realized_gain'],actual[t],'settled_gain',errors,1e-12)
                    near(rr['missing_charge'],0.,'missing_charge',errors,0.)
                    near(rr['pessimistic_gain'],actual[t],'pessimistic_settlement',errors,1e-12)
                    near(rr['capital_delta'],cash-before,'capital_delta',errors,2e-11)
                after_held=sum(opens.values());min_free=min(min_free,cash-after_held)
                for key,val in dict(capital_before=before,capital_after=cash,outstanding_before=held,outstanding_after=after_held,
                                    free_before=free,free_after=cash-after_held,min_free_capital=min_free,
                                    cumulative_realized_gain=validgain,cumulative_pessimistic_gain=pess,
                                    reservation=w[t],worst_full_charge=full[t],capacity=quote[t],exposure=x[t],budget=budget).items():
                    maxerr('ledger_'+key,abs(rr[key]-val),errors,3e-10)
                # Greedy independent row labels are a feasible joint completion,
                # hence this is the attained (not merely conservative) prefix loss.
                prefix=pess-sum(adverse[i].sum() for i in opens)
                assert prefix>=-budget-2e-10,(mode,d,t,prefix,budget)
                min_margin=min(min_margin,prefix+budget)
                largest_settled_loss=max(largest_settled_loss,-validgain)
                largest_hold=max(largest_hold,after_held)
                assert cash-after_held>=-2e-10 and prefix>=cash-after_held-budget-2e-10
                counts['protected_issue_release_prefixes']+=1
            elif mode=='half':
                assert x[t]==.5
            else:
                before_odds=lane_score[k]
                if issued:
                    maxerr('predictable_lane_exposure',abs(x[t]-f.lane_weight(before_odds)),errors,2e-13)
                else:
                    losses=-np.array([np.log(close_r[t]).sum(),np.log(close_p[t]).sum()]);lm=-np.log(close_y[t]).sum()
                    before_phi=-N*(np.logaddexp.reduce(-expert[k]/N)-math.log(2))
                    expert[k]+=losses;served[k]+=lm
                    lane_score[k]+=(losses[0]-losses[1])/N
                    phi=-N*(np.logaddexp.reduce(-expert[k]/N)-math.log(2))
                    assert lm<=phi-before_phi+2e-11 and served[k]<=min(expert[k])+N*math.log(2)+2e-10
                    counts['valid_label_lane_evidence_increments']+=1
                assert rr['lane']==k
                maxerr('bayes_log_odds_before',abs(rr['log_odds_before']-before_odds),errors,4e-13)
                maxerr('bayes_log_odds_after',abs(rr['log_odds_after']-lane_score[k]),errors,4e-13)
        assert not opens
        if prot:frontier[mode]=dict(minimum_guarantee_margin=min_margin,maximum_prefix_observed_loss=largest_settled_loss,
            minimum_free_capital=min_free,maximum_outstanding=largest_hold,cumulative_valid_gain=validgain,
            cumulative_pessimistic_gain=pess,terminal_capital=cash,discarded_gains=discarded)
    return frontier


def endpoints(ctx,ids,coefs,anchors,span):
    start,stop,_=span.indices(B);gt=ctx.ids[span];truec=ctx.coef[span]
    predicted=ids[span].astype(int);c=coefs[span];a=anchors[span]
    match=predicted==gt;active=gt!=0;good=np.flatnonzero(match)
    runs=[];n=0;cube=[]
    for v,old,cand,coef,truth,b in zip(match,a,predicted,c,gt,truec,strict=True):
        if v:n+=1
        elif n:runs.append(n);n=0
        err=defaultdict(float);err[older.CAT[ctx.U][:-1]]-=1.
        if old>0:err[older.CAT[old][:-1]]+=older.CAT[old][-1]
        if cand:err[r17.PHYS[cand]]+=coef
        if truth:err[r17.PHYS[truth]]-=b
        cube.append(sum(x*x for x in err.values()))
    if n:runs.append(n)
    out=dict(denominator=len(match)*N,anchor_id=int(a[0]),warm_anchor_correct=int(a[0]==ctx.U),
             initial_issue_tuple=int(ids[W]),initial_issue_coef=float(coefs[W]),
             target_matched_cases=N*int(match.sum()),true_nonempty_served_cases=N*int((match&active).sum()),
             missed_nonempty_target_cases=N*int((~match&active).sum()),false_residual_cases=N*int(((predicted!=0)&~match).sum()),
             wrong_sign_cases=N*int((match&active&(np.sign(c)!=np.sign(truec))).sum()),
             first_match_lag=int(good[0]) if len(good) else None,censored=int(not len(good)),end_matched=int(match[-1]),
             match_episodes=len(runs),first_match_duration=runs[0] if runs else 0,longest_match_duration=max(runs,default=0),
             mean_squared_full_cube_logit_error=float(np.mean(cube)))
    for key,code in (('ABC',ctx.T),('DEF',ctx.V)):
        out['mean_abs_'+key+'_error']=float(np.abs(c*(predicted==code)-truec*(gt==code)).mean())
    return out


def verify(seed,law,arr,row,errors):
    ctx=Stream(seed,law);coords,bits,z,h,q,mask,u,_,_=ctx.gen
    assert row['coordinates']==dict(zip(('main','A','B','C','D','E','F'),ctx.coords))
    same(row,dict(seed=seed,law=law,U=ctx.U,ABC=ctx.T,DEF=ctx.V,abc_tuple_id=ctx.T,def_tuple_id=ctx.V))
    packet=np.column_stack((q.astype('>f8').view('u1').reshape(-1,8),bits.reshape(-1,12),ctx.y.ravel()))
    for k,v in (('warm_sha256',packet[:W*N].tobytes()),('through_pre_sha256',packet[:ON*N].tobytes()),
                ('input_sha256',packet.tobytes()),('features_base_sha256',bits.tobytes()+q.astype('>f8').tobytes()),
                ('uniforms_sha256',u.astype('>f8').tobytes())):assert hashlib.sha256(v).hexdigest()==row[k],k
    for key,val in dict(bases=q,feature_masks=mask,exogenous_signs=np.sign(h-.65*z[:,:,coords[0]]),labels=ctx.y,label_uniforms=u,
                        true_residual_tuple_ids=ctx.ids,true_residual_coefficients=ctx.coef,true_anchor_ids=np.full(B,ctx.U)).items():
        assert np.array_equal(arr[key],val),key
    assert arr['valid'].all()
    near(arr['true_probabilities'],ctx.theta,'planted_probability',errors,2e-15)
    counts=Counter();payload={};frontiers={}
    for ci,d in enumerate(CLOCKS):
        policy=row['clocks'][str(d)]['policies']
        due=np.arange(B)+d;due[due>=B]=-1;history=np.full((B,4),-1)
        for t in range(d,B):
            v=range(max(0,t-d-3),t-d+1);history[t,-len(v):]=v
        assert np.array_equal(arr['history_block_ids'][ci],history) and np.array_equal(arr['release_before_issue'][ci],due)
        paths=underlying(ctx,arr,policy,ci,errors,counts)
        warm=paths['reference']['warm']
        ws=row['warm_selection'][str(d)]
        assert ws['anchor_id']==ctx.A[d] and ws['residual_tuple_id']==warm[0]
        near(ws['residual_coefficient'],warm[1],'reported_warm_start',errors,1.5e-12)
        for mode,val in wraps(ctx,arr,policy,ci,errors,counts).items():frontiers[d,mode]=val
        for mi,mode in enumerate((*MODES,'truth')):
            p=arr['probabilities'][ci,mi] if mode!='truth' else ctx.theta
            loss=-np.log(np.where(ctx.y,p,1-p));risk=-ctx.theta*np.log(p)-(1-ctx.theta)*np.log1p(-p)
            if mode!='truth':
                near(arr['expected_losses'][ci,mi],risk,'case_conditional_risk',errors,3e-15)
                assert policy[mode]['forecast_sha256']==hashlib.sha256(p.astype('>f8').tobytes()).hexdigest()
                assert policy[mode]['terminal_originals']==list(range(B-d,B))
            for phase,span in WINDOWS.items():
                service=None
                if mode in SINGLE and mode!='bank':
                    tr=paths[mode]
                    a=np.full(B,-1);a[W:]=ctx.A[d] if mode!='base' else -1
                    service=endpoints(ctx,tr['res'][:,0],tr['res'][:,1],a,span)
                payload[d,mode,phase]=(float(loss[span].sum()),float(risk[span].sum()),service)
    return counts,payload,frontiers


def law_audit(args):
    law,data=args
    totals=Counter();scores={};shared={};err=Counter();frontiers={}
    info=data['conditions'][law];arc=info['archive'];ev=info['events']
    assert digest(OUT/arc)==data['ledgers'][arc] and digest(OUT/ev)==data['event_ledgers'][ev]
    with np.load(OUT/arc,allow_pickle=False) as pack,gzip.open(OUT/ev,'rt') as events:
        assert set(pack.files)=={f'seed_{i}_{k}' for i in SEEDS for k in data['fields']}
        for i,meta,line in zip(SEEDS,info['seeds'],events,strict=True):
            row=json.loads(line);same(row,meta)
            arr={k:pack[f'seed_{i}_{k}'] for k in data['fields']}
            for k,v in arr.items():
                same(data['fields'][k],dict(shape=list(v.shape),bytes=v.nbytes,dtype=v.dtype.str))
                assert row['array_sha256'][k]==hashlib.sha256(np.ascontiguousarray(v).view('u1')).hexdigest()
            counts,payload,margins=verify(i,law,arr,row,err);totals.update(counts)
            for key,value in margins.items():frontiers[law,i,*key]=value
            for key,value in payload.items():scores[law,i,*key]=value
            shared[i]=tuple(row[k] for k in ('features_base_sha256','uniforms_sha256','warm_sha256','through_pre_sha256'))+(hashlib.sha256(arr['probabilities'][:,:,:ON].copy().tobytes()).hexdigest(),)
            if (i-SEEDS.start+1)%6==0:print(law,i-SEEDS.start+1,'of',len(SEEDS),'verified',flush=True)
    return totals,scores,shared,err,frontiers


def table_audit(scores,frontiers,err):
    sizes=Counter();groups={}
    def rows(name):
        with (OUT/(name+'.csv')).open(newline='') as src:yield from csv.DictReader(src)
    for rec in rows('seed_frontier'):
        v=frontiers[rec['law'],int(rec['seed']),int(rec['delay']),rec['policy']]
        for k,x in v.items():maxerr('frontier_'+k,abs(float(rec[k])-x),err,5e-10)
        sizes['seed_frontier']+=1
    assert sizes['seed_frontier']==len(frontiers)
    for rec in rows('seed_scores'):
        l,s,d,phase,m=rec['law'],int(rec['seed']),int(rec['delay']),rec['window'],rec['policy']
        loss,risk,_=scores[l,s,d,m,phase];l0,r0,_=scores[l,s,d,'truth',phase]
        start,stop,_=WINDOWS[phase].indices(B);k=(stop-start)*N
        for key,v in dict(cases=k,observed_loss=loss,expected_loss=risk,observed_per_case=loss/k,expected_per_case=risk/k,
                          realized_regret=loss-l0,expected_regret=risk-r0).items():maxerr('export_'+key,abs(float(rec[key])-v),err,3e-10)
        sizes['seed_scores']+=1
    for rec in rows('endpoint_service'):
        val=scores[rec['law'],int(rec['seed']),int(rec['delay']),rec['policy'],rec['window']][2]
        for key,v in val.items():
            if v is None:assert rec[key]==''
            else:maxerr('service_'+key,abs(float(rec[key])-v),err,2e-12)
        sizes['endpoint_service']+=1
    for rec in rows('seed_contrasts'):
        s=int(rec['seed']);l=rec['law'];a,b=rec['left'],rec['right'];d=rec['delay'];w=rec['window']
        d1,d2=(2,1) if d=='2-minus-1' else (int(d),int(d))
        aa=scores[l,s,d1,a,w];bb=scores[l,s,d2,b,w]
        for j,m in enumerate(('observed','expected')):
            val=aa[j]-bb[j];maxerr('seed_contrast',abs(float(rec[m])-val),err,5e-10)
            bucket=groups.setdefault((l,d,w,a,b,m),{})
            assert s not in bucket;bucket[s]=val
        sizes['seed_contrasts']+=1
    for rec in rows('paired_intervals'):
        vals=groups.pop(tuple(rec[k] for k in ('law','delay','window','left','right','metric')))
        assert set(vals)==set(SEEDS)
        for k,v in older.difference_stats(list(vals.values())).items():
            col={'positive':'higher','negative':'lower'}.get(k,k)
            maxerr('interval_'+k,abs(float(rec[col])-v),err,5e-10)
        sizes['paired_intervals']+=1
    assert not groups and sizes['seed_scores']==len(scores) and sizes['endpoint_service']==6000
    return sizes


def enumerate_emitted_fixture():
    from protection_head import WrapperHead
    checks=Counter();worst_margin=math.inf
    for clock in CLOCKS:
        for mode in PROTECTED:
            native=WrapperHead(mode,clock,f.WARM,f.M)
            open_rows={};closed_rows=[]
            budget=f.BUDGETS[mode]*f.M
            for stage,t,terminal in f.old.schedule(len(f.PANELS),clock):
                ref,prop,y=f.PANELS[t]
                if stage=='issue':
                    m=native.issue(t,ref,prop).probabilities;r=np.asarray(ref)
                    open_rows[t]=np.column_stack((np.log1p(-m)-np.log1p(-r),np.log(m)-np.log(r)))
                else:
                    native.release(t,y,terminal=terminal)
                    closed_rows.extend(zip(open_rows.pop(t),y,strict=True))
                fixed=sum(v[vv] for v,vv in closed_rows if vv is not None)
                unknown=[v for v,vv in closed_rows if vv is None]+[v for panel in open_rows.values() for v in panel]
                smallest=min(fixed+sum(v[j] for v,j in zip(unknown,path,strict=True))
                             for path in itertools.product((0,1),repeat=len(unknown)))
                assert smallest+budget>=-2e-14
                worst_margin=min(worst_margin,float(smallest+budget))
                checks['native_output_prefixes']+=1;checks['native_output_completions']+=2**len(unknown)
    return dict(checks,minimum_completion_margin_nats=worst_margin)


def main():
    import argparse
    arg=argparse.ArgumentParser();arg.add_argument('--tables',action='store_true');arg.add_argument('--freeze',required=True)
    arg.add_argument('--workers',type=int,default=3);arg.add_argument('--wait-tables',action='store_true');opts=arg.parse_args()
    assert digest(HERE/'freeze.json')==opts.freeze
    for path,sha in json.loads((HERE/'freeze.json').read_text())['sha256'].items():assert digest(ROOT/path)==sha,path
    manifest=json.loads((OUT/'controlled.json').read_text())
    same(manifest,dict(freeze_sha256=opts.freeze,laws=list(LAWS),seeds=list(SEEDS),policies=list(MODES),delays=list(CLOCKS)))
    errors=Counter();totals=Counter();scores={};shared={};frontiers={}
    with ProcessPoolExecutor(max_workers=opts.workers) as pool:
        for (cc,ss,hh,ee,ff),law in zip(pool.map(law_audit,[(s,manifest) for s in LAWS]),LAWS,strict=True):
            totals.update(cc);scores.update(ss);frontiers.update(ff)
            for s,v in hh.items():
                old=shared.setdefault(s,v)
                assert old[:2]==v[:2] and (law=='weak' or old==v)
            for k,v in ee.items():errors[k]=max(errors[k],v)
    primary={l:{str(d):older.difference_stats([scores[l,s,d,'protected','full'][0]-scores[l,s,d,'reference','full'][0] for s in SEEDS]) for d in CLOCKS} for l in LAWS}
    files=[Path(__file__),HERE/'budget_fixture.py',OLD,r17.PRIOR,older.PREVIOUS,older.pr.HELPER,older.pr.prev.HELPER]
    report=dict(status='PASS',freeze_sha256=opts.freeze,controlled_sha256=digest(OUT/'controlled.json'),case_archives=manifest['ledgers'],
        event_archives=manifest['event_ledgers'],sources={p.relative_to(ROOT).as_posix():digest(p) for p in files},
        streams=120,release_clock_streams=240,operational_trajectories=2880,probabilities_and_risks_per_quantity=240*len(MODES)*B*N,
        probability_bank_weights=240*(B-W)*1761,adverse_row_prices=240*len(PROTECTED)*B*N,
        clock_counts=totals,primary=primary,emitted_missingness_fixture=enumerate_emitted_fixture(),
        minimum_all_completion_margin_by_policy={m:min(v['minimum_guarantee_margin'] for k,v in frontiers.items() if k[3]==m) for m in PROTECTED},
        maximum_realized_prefix_loss_by_policy={m:max(v['maximum_prefix_observed_loss'] for k,v in frontiers.items() if k[3]==m) for m in PROTECTED},
        maximum_absolute_errors=dict(errors))
    (HERE/'ledger_verification.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n');print('Original replay PASS',flush=True)
    if opts.tables:
        if opts.wait_tables:
            import time
            while not ((OUT/'gain_support.csv').exists() and (OUT/'prefix_verification.json').exists()):time.sleep(5)
        report['verified_export_rows']=table_audit(scores,frontiers,errors);report['maximum_absolute_errors']=dict(errors)
        report['exports']={k:digest(OUT/(k+'.csv')) for k in report['verified_export_rows']}
        (HERE/'ledger_table_verification.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
        print('Tables PASS',report['verified_export_rows'],flush=True)


if __name__=='__main__':main()
