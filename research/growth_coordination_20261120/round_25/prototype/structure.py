"""Price three-band structural choices on original histories and the declared physical domain."""
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import tempfile
import numpy as np
from study import HERE,COHORT,SEEDS,MODES,GATED,ROLES,RESIDUAL,NATIVE,IMMEDIATE,GRID,WARM,STOP,certificate

OUT=HERE/'results'
WINDOWS=dict(full=(24,216),stable=(24,56),changed=(56,216),early_changed=(56,72),post_early=(72,216),late=(120,216))
DOMAIN=certificate()
CODES=DOMAIN.astype('i4')@(1<<np.arange(12))
MAP=np.full(4096,-1,dtype='i2');MAP[CODES]=np.arange(len(CODES))
CL=2*DOMAIN[:,0]+DOMAIN[:,1]
GRID=np.array(GRID);PR=np.exp(GRID)/(1+np.exp(GRID));LL,HH=np.where(~np.eye(11,dtype=bool))
MATCH={'direct':'domain_direct','staged':'domain_staged','fixed_pair':'domain_pair','domain_direct':'direct','domain_staged':'staged','domain_pair':'fixed_pair','band':None}
FRAMES=('released','held','expected')
MARGINS={'ti':('I','T'),'tr':('R','T'),'ts0':('S0','T'),'ts1':('S1','T'),'ri':('I','R')}
WANTED={'band':{0,1},'threshold':{0},'stationary':set()}
WORK=('structural_candidates','eligible_candidates','historical_grid_values','candidate_objective_rows','scored_leaf_offset_options',
      'original_a_score_rows','served_a_score_rows','distinct_shadow_score_rows','review_loss_slots','raw_partition_attempts','distinct_partitions',
      'issued_rows','released_rows','bank_expert_rows_issued','bank_expert_rows_scored','pending_payload_bytes_written')


def encode(v):
    return json.dumps(v,separators=(',',':'))


def st(v):
    return None if v is None else (tuple(v[0]),tuple(v[1]))


def target(l,t):
    return set() if t<56 else WANTED[l]


def cell(x,axes):
    codes=np.zeros(len(x),dtype='i2')
    for j in axes:codes=codes*2+x[:,j]
    return codes


def offset(state,features):
    return GRID[np.asarray(state[1])[cell(features,state[0])]]


def apply(b,d):
    num=b*np.exp(d)
    return np.where(d==0,b,num/((1.-b)+num))


def canonical(cells):
    _,first,inv=np.unique(cells,return_index=True,return_inverse=True)
    return np.argsort(np.argsort(first))[inv].astype('u1')


def partition(axes):
    return canonical(cell(DOMAIN,axes))


def same(left,right):
    return bool(np.array_equal(left,right))


def bank_curve(w):
    experts=w[11:].reshape(12,110)
    lo=experts@PR[LL];hi=experts@PR[HH]
    return w[:11]@PR[[5,0,1,2,3,4,6,7,8,9,10]]+lo.sum()+DOMAIN@(hi-lo)


def native(tree):
    if tree[0]==0:
        return set(),np.full(len(DOMAIN),tree[1]),np.zeros(len(DOMAIN),dtype='i2')
    j=tree[1];la,li,lc=native(tree[2]);ra,ri,rc=native(tree[3]);on=DOMAIN[:,j]!=0
    return la|ra|{j},np.where(on,ri,li),np.where(on,rc+1+lc.max(),lc)


def structural_profile(axes,off,region):
    regions=np.unique(region,return_index=True)[1];n=len(regions)
    active=set()
    for j in axes:
        flip=MAP[CODES^(1<<j)];ok=flip>=0
        if np.any(off[ok]!=off[flip[ok]]):active.add(j)
    d=[off[CL==c] for c in (0,2,3)]
    constant_in_band=all(float(v.max()-v.min())==0. for v in d)
    pure=constant_in_band and d[1][0]>d[0][0] and d[1][0]>d[2][0]
    return dict(axes=axes,active=active,n=n,nonzero=int((off[regions]!=0).sum()),
                planted=same(canonical(region),canonical(CL)),both_edges=constant_in_band and d[0][0]!=d[1][0] and d[1][0]!=d[2][0],
                raised=pure,exact_shape=pure and d[0][0]==d[2][0])


def services(key,src,get):
    catalog=[st(q) for q in src['residual_states']]
    rst=get('residual_state_ids');nt=get('native_tree_ids')
    masks=get('feature_masks');pred=get('a_probabilities');weights=get('bank_weights')
    items={}
    for i,state in enumerate(catalog):
        off=offset(state,DOMAIN);items['r',i]=(off,structural_profile(set(state[0]),off,cell(DOMAIN,state[0])))
    for i,tr in enumerate(src['native_trees']):
        axes,idx,codes=native(tr);off=GRID[idx];items['n',i]=(off,structural_profile(axes,off,codes))
    empty=np.zeros(len(DOMAIN));none=(empty,structural_profile(set(),empty,empty.astype(int)))
    series=defaultdict(list);errors=Counter()
    for ai,t in enumerate(range(WARM,STOP)):
        l=key['law'];wanted=target(l,t);b=bank_curve(weights[ai])
        true=1/(1+np.exp(-np.where(CL==2,1.5,-1.5))) if t>=56 and l=='band' else (1/(1+np.exp(-np.where(DOMAIN[:,0]!=0,1.,-1.))) if t>=56 and l=='threshold' else np.full(len(b),.5))
        for mi,m in enumerate(MODES):
            if m in RESIDUAL:off,info=items['r',rst[RESIDUAL.index(m),t]];curve=apply(b,off)
            elif m in NATIVE:off,info=items['n',nt[NATIVE.index(m),t]];curve=1/(1+np.exp(-off))
            else:
                off,info=none
                curve=b if m=='bank' else true if m=='truth' else np.full(len(b),pred[mi,t,0])
            rows=MAP[masks[t]];assert np.all(rows>=0)
            err=float(np.max(abs(curve[rows]-pred[mi,t])));errors[m]=max(errors[m],err);assert err<2e-13
            axes=info['axes'];active=info['active'];dist=abs(curve-true)
            flags=dict(nominal_xz=axes=={0,1},planted_partition=info['planted'],both_true_edges=info['both_edges'],
              raised_middle=info['raised'],equal_outer_raised=info['exact_shape'],false_nominal=bool(axes-wanted),
              false_active=bool(active-wanted),correct_active=active==wanted,irreversible_wrong_pair=len(axes)==2 and bool(axes-wanted),
              contains_x=0 in axes,contains_z=1 in axes,effective_x=0 in active,effective_z=1 in active,
              any_nonzero=info['nonzero']>0,whole_function_exact=float(dist.max())<=1e-12)
            for n in range(5):flags['nonneutral_'+str(n)]=info['nonzero']==n
            for n in (1,2,3,4):flags['reachable_'+str(n)]=info['n']==n
            series[m].append((flags,info['n'],info['nonzero'],float(dist.mean()),float(dist.max())))
    results=[]
    for m,vals in series.items():
        for w,(lo,hi) in WINDOWS.items():
            xs=vals[lo-WARM:hi-WARM];row=dict(**key,policy=m,window=w,lo=lo,hi=hi,issues=hi-lo)
            for k in xs[0][0]:
                hit=[i for i,v in enumerate(xs) if v[0][k]]
                row[k+'_issues']=len(hit);row['first_'+k]=lo+hit[0] if hit else None
                row[k+'_censored']=int(not hit)
            row.update(nonzero_leaf_issues=sum(v[2] for v in xs),reachable_leaf_issues=sum(v[1] for v in xs),
                       mean_domain_absolute_probability_error=float(np.mean([v[3] for v in xs])),
                       mean_domain_max_probability_error=float(np.mean([v[4] for v in xs])))
            results.append(row)
    return results,errors


def loss(role,ids,b,x,y,held,truth):
    costs={f:{} for f in FRAMES}
    for label,state in role.items():
        p=np.array([apply(b[t],offset(state,x[t])) for t in ids])
        zero=-np.log1p(-p);one=-np.log(p);loss_obs=np.where(y[ids],one,zero);mask=held[ids]
        costs['released'][label]=float(loss_obs[~mask].sum())
        costs['held'][label]=float(loss_obs[mask].sum())
        costs['expected'][label]=float(((1.-truth[ids])*zero+truth[ids]*one)[mask].sum())
    return costs


def outcome(roles,losses,full):
    if not full:return 'censored',None,()
    vals=losses['released'];gain={k:vals[a]-vals[b] for k,(a,b) in MARGINS.items() if a in vals and b in vals}
    vetoes=tuple(k for k in ('ti','tr','ts0','ts1') if k in gain and gain[k]<(math.log(20.) if k=='ti' else math.log(10.)))
    which=('T' if 'T' in roles and not vetoes else 'R' if gain['ri']>=math.log(20.) else 'I')
    return which,roles[which],vetoes


def role_set(r,nominee):
    out={'I':st(r['incumbent_state']),'R':st(r['refit_state'])}
    if nominee is None:return out
    out['T']=nominee
    if not out['I'][0] and len(nominee[0])==2:
        pool={tuple(c['features']):st(c['state']) for c in r['candidates']}
        for idx,j in enumerate(nominee[0]):
            out['S'+str(idx)]=pool[j,]
    return out


def milestone(ev,moment,t):
    return next((s for s in ev.get('milestone_work',[]) if s['kind']==moment and s['opening']==t),None)


def candidate_stats(rank,cat):
    raw=rank['candidates'];pids=[cat[tuple(c['features'])]['partition_id'] for c in raw]
    count=Counter();attempt=set();eligible=set();three=set();allfour=set()
    for c,part in zip(raw,pids):
        data=cat[tuple(c['features'])];n=data['reachable_leaves'];attempt.add(part)
        count['raw_'+str(n)]+=1
        if c['eligible']:
            eligible.add(part);count['eligible_'+str(n)]+=1
            if n==3:three.add(part)
            if n==4:allfour.add(part)
    return dict(raw=len(raw),distinct=len(attempt),eligible=sum(c['eligible'] for c in raw),eligible_distinct=len(eligible),
                raw_two=count['raw_2'],raw_three=count['raw_3'],raw_four=count['raw_4'],
                eligible_two=count['eligible_2'],eligible_three=count['eligible_3'],eligible_four=count['eligible_4'],
                eligible_three_partitions=len(three),eligible_four_partitions=len(allfour))


def events(key,src,get):
    cat={tuple(v['features']):v for v in src['domain_catalog']};planted=cat[(0,1)]['partition_id']
    y=get('labels')[...,0];held=get('assessment_mask');truth=get('true_a');bank=get('bank_a')
    bits=((get('feature_masks')[...,None]>>np.arange(12))&1).astype('u1')
    state_idx=get('residual_state_ids');states=[st(x) for x in src['residual_states']]
    original=get('a_probabilities');role_arrays=get('role_a_probabilities')
    tabs={k:[] for k in ('openings','reviews','displacements','firsts','actions','cases')}
    all_roles={};numeric_worst=Counter()
    def part(s):return None if s is None else cat[s[0]]['partition_id']
    for ri,m in enumerate(RESIDUAL):
        ev=src['policies'][m];revs={r['origin']:r for r in ev['reviews']}
        first={f['review_origin']:f for f in ev['first_service']}
        work={(r['kind'],r['opening']):r for r in ev['milestone_work']}
        audited={o['ranking']['block_id']:o['ranking'] for o in ev.get('same_history_audits',[])}
        record=[];nom_events=[];conf_events=[];srv_events=[];rows=[];cmp=[]
        for rank in ev['openings']:
            t=rank['block_id'];cands=candidate_stats(rank,cat)
            orig=st(rank['incumbent_state']);nom=st(rank['challenger_state'])
            tr=rank.get('comparison');ds=audited[t] if t in audited else rank
            match=ds.get('comparison')
            cc=cat[nom[0]] if nom else None
            chosen=next((v for v in rank['candidates'] if nom and st(v['state'])==nom),None)
            target_now=target(key['law'],t)
            opened=dict(**key,policy=m,opening=t,history_ids=encode(rank['history_block_ids']),known_a=rank['known_a_count'],
                       incumbent=encode(orig),refit=encode(rank['refit_state']),nominee=encode(nom),selected=encode(rank['selected_state']),
                       nominee_partition=part(nom),nominee_reachable=cc['reachable_leaves'] if nom else None,
                       nominee_nonneutral=sum(nom[1][i]!=5 for i in cc['reachable_cells']) if nom else None,
                       nominee_planted=int(part(nom)==planted),nominee_wrong=int(nom is not None and bool(set(nom[0])-target_now)),
                       incumbent_global=int(not orig[0]),support_min=min(chosen['cell_counts'][i] for i in cc['reachable_cells']) if chosen else None,
                       support_all=encode(chosen['cell_counts']) if chosen else None,**cands)
            tabs['openings'].append(opened);rows.append(opened)
            if nom is not None:nom_events.append((t,t,nom,'opening'))
            if t in first:
                f=first[t];s=f['effective_issue'];sv=states[state_idx[ri,s]]
                assert st(f['state'])==sv
                srv_events.append((s,t,sv,'opening' if m in IMMEDIATE else 'first_service'))
            if m in GATED:
                r=revs[t];ids=r['issued_issue_ids'];full=r['reason']=='four_releases'
                role={k:st(v) for k,v in r['role_states'].items()}
                raw=loss(role,ids,bank,bits,y,held,truth)
                for label,s in role.items():
                    pp=np.array([apply(bank[j],offset(s,bits[j])) for j in ids])
                    np.testing.assert_allclose(pp,role_arrays[GATED.index(m),ROLES.index(label),ids],atol=3e-16,rtol=0)
                    e=abs(raw['released'][label]-r['role_losses'][label]);assert e<2e-10
                    numeric_worst['forward_role_loss']=max(numeric_worst['forward_role_loss'],e)
                oper,chosen_state,veto=outcome(role,raw,full)
                assert oper==r['decision_role'] and (not full or tuple(r['vetoes'])==veto)
                sr=r['effective_issue'];post=st(r['post_state'])
                assert (t in first)==(sr is not None)
                if sr is not None:assert chosen_state==post==st(first[t]['state'])
                rv=dict(**key,policy=m,opening=t,decisive_origin=r['block_id'],effective_issue=sr,
                    terminal=int(r['terminal']),reason=r['reason'],role=oper,installed_role=r['installed_role'],
                    post_state=encode(post),incumbent=encode(orig),nominee=encode(nom),nominee_partition=part(nom),
                    nominal_planted=int(part(nom)==planted),declared_three=int(nom is not None and cc['reachable_leaves']==3),
                    installed_planted=int(r['installed_role']=='T' and part(post)==planted),
                    installed_wrong=int(r['installed_role']=='T' and bool(set(post[0])-target(key['law'],sr))),
                    initial_global_to_pair=int(not orig[0] and nom is not None and len(nom[0])==2),
                    known_a=r['cumulative_known_a'],blocks=r['panels_used'],vetoes=encode(r['vetoes']))
                for k,(left,right) in MARGINS.items():
                    for frame in FRAMES:
                        v=raw[frame];rv[frame+'_'+k]=v[left]-v[right] if left in v and right in v else None
                tabs['reviews'].append(rv);record.append(rv)
                if r['installed_role']=='T':
                    conf_events.append((sr,t,chosen_state,'closure'))
            if match is None:continue
            four,decl=st(match['four_cell_state']),st(match['domain_state'])
            assert nom==(four if m in ('direct','staged','fixed_pair') else decl)
            att=candidate_stats(ds,cat)
            if 'distinct_partitions' in ds:assert att['distinct']==ds['distinct_partitions']
            if m=='band':
                assert four is None
            origin_off=offset(orig,DOMAIN);four_nom=(None if four is None else offset(four,DOMAIN));dom_nom=(None if decl is None else offset(decl,DOMAIN))
            nominal_change=four!=decl; function_change=(four_nom is None)!=(dom_nom is None) or (four_nom is not None and not same(four_nom,dom_nom))
            cm=dict(**key,policy=m,opening=t,history_ids=encode(rank['history_block_ids']),incumbent=encode(orig),
                    four_nominee=encode(four),domain_nominee=encode(decl),four_partition=part(four),domain_partition=part(decl),
                    four_obj=match['four_cell_objective'],domain_obj=match['domain_objective'],nominee_changed=int(nominal_change),
                    originally_absent=int(four is None),both_present=int(four is not None and decl is not None),
                    displaces_present=int(nominal_change and four is not None),same_nominee_function=int(not function_change),
                    same_partition=int(part(four)==part(decl)),domain_three=int(decl is not None and cat[decl[0]]['reachable_leaves']==3),
                    domain_planted=int(part(decl)==planted),either_search_opportunity=int(four is not None or decl is not None),
                    actual_original_history=int(m in ('staged','direct','fixed_pair')),informed=int(m=='band'),
                    **{'domain_'+k:v for k,v in att.items()})
            if m in GATED:
                er=revs[t];ids=er['issued_issue_ids'];when=er['effective_issue'];full=er['reason']=='four_releases'
                selections=[]
                for tag,alternative in [('four',four),('domain',decl)]:
                    roles=role_set(ds,alternative);comp=loss(roles,ids,bank,bits,y,held,truth)
                    decision,choose,veto=outcome(roles,comp,full)
                    selections.append(choose)
                    cm[tag+'_decision']=decision;cm[tag+'_chosen']=encode(choose);cm[tag+'_vetoes']=encode(veto)
                    for fr in FRAMES:
                        closs=comp[fr]
                        for gain,(left,right) in MARGINS.items():
                            cm[tag+'_'+fr+'_'+gain]=closs[left]-closs[right] if left in closs and right in closs else None
                actual=cm['four_decision'] if m in ('direct','staged') else cm['domain_decision']
                assert actual==er['decision_role']
                terminal=er['terminal']
            else:
                when=t;terminal=False;full=True
                selections=[]
                for tag,alternative in [('four',four),('domain',decl)]:
                    if alternative is None:
                        # Only the informed baseline or an entirely unsupported scan needs this
                        # fallback. On the synthetic tape every original fixed-pair scan is supported.
                        refit=st(ds['refit_state'])
                        if refit is None:
                            hist=rank['history_block_ids'];hbits=bits[hist];known=~held[hist]
                            hb=bank[hist][known];hy=y[hist][known]
                            vals=[]
                            for i,g in enumerate(GRID):
                                a=apply(hb,np.full(len(hb),g))
                                v=float(np.where(hy,-np.log(a),-np.log1p(-a)).sum()+g*g/2)
                                vals.append((v,abs(g),g,i))
                            refit=((),(min(vals)[-1],))
                        selected=refit
                    else:selected=alternative
                    selections.append(selected)
                    cm[tag+'_decision']='immediate' if alternative is not None else 'global_fallback'
                    cm[tag+'_chosen']=encode(selected);cm[tag+'_vetoes']=encode(())
                    for fr in FRAMES:
                        for gain in MARGINS:cm[tag+'_'+fr+'_'+gain]=None
            fst,sec=selections
            assert (fst is None)==(sec is None)
            cs=0 if fst is None else int(not same(offset(fst,DOMAIN),offset(sec,DOMAIN)))
            cm.update(complete=int(full),terminal=int(terminal),effective_issue=when,
                      decision_role_changed=int(cm['four_decision']!=cm['domain_decision']),
                      decided_state_changed=int(fst!=sec),decided_function_changed=cs,
                      issued_state_changed=int(when is not None and fst!=sec),
                      next_a_changed=0,next_changed_rows=0,next_held_n=0,next_held_gain=0.,next_expected_gain=0.)
            if when is not None and fst is not None:
                p0=apply(bank[when],offset(fst,bits[when]));p1=apply(bank[when],offset(sec,bits[when]))
                audit=held[when];yy=y[when];pa=truth[when];v0=np.log1p(-p1)-np.log1p(-p0);v1=np.log(p1)-np.log(p0)
                cm.update(next_a_changed=int(np.any(p0!=p1)),next_changed_rows=int((p0!=p1).sum()),next_held_n=int(audit.sum()),
                   next_held_gain=float(np.where(yy,v1,v0)[audit].sum()),next_expected_gain=float(((1-pa)*v0+pa*v1)[audit].sum()))
                actual=p0 if m in ('staged','direct','fixed_pair') else p1
                np.testing.assert_allclose(actual,original[MODES.index(m),when],atol=3e-16,rtol=0)
            tabs['displacements'].append(cm);cmp.append(cm)
        for w,(lo,hi) in WINDOWS.items():
            opens=[r for r in rows if lo<=r['opening']<hi]
            reviews=[r for r in record if lo<=r['opening']<hi];compare=[r for r in cmp if lo<=r['opening']<hi]
            di=dict(**key,policy=m,window=w,lo=lo,hi=hi,openings=len(opens),reviews=len(reviews),paired_choices=len(compare))
            for name in ('raw','eligible','distinct','eligible_distinct','raw_three','eligible_three','eligible_three_partitions','raw_four','eligible_four',
                         'nominee_planted','nominee_wrong'):
                di[name]=sum(r[name] for r in opens)
            for name in ('terminal','installed_planted','installed_wrong','initial_global_to_pair'):
                di[name]=sum(r[name] for r in reviews)
            for name in ('T','R','I','censored'):
                di['decided_'+name]=sum(r['role']==name for r in reviews)
                di['installed_'+name]=sum(r['installed_role']==name for r in reviews)
            for name in ('nominee_changed','displaces_present','same_partition','originally_absent','either_search_opportunity','domain_three','domain_planted',
                         'decided_state_changed','decided_function_changed','issued_state_changed','next_a_changed','next_changed_rows','next_held_n','next_held_gain','next_expected_gain'):
                di[name if name not in di else 'paired_'+name]=sum(r[name] for r in compare)
            tabs['actions'].append(di)
        for metric,events_,identity in [('nomination',nom_events,'nominate'),('confirmation',conf_events,'confirm'),('service',srv_events,'serve')]:
            for name,test in [('planted_partition',lambda s,t:part(s)==planted),
                              ('raised_middle',lambda s,t:part(s)==planted and GRID[s[1][2]]>max(GRID[s[1][0]],GRID[s[1][3]])),
                              ('wrong_feature',lambda s,t:bool(set(s[0])-target(key['law'],t)))]:
                for label,lo,hi in [('full',24,216),('stable',24,56),('changed',56,216)]:
                    hit=next((v for v in events_ if lo<=v[0]<hi and test(v[2],v[0])),None)
                    # A preexisting served state at the start of a phase has zero
                    # service lag. Charge its latest actual selection/closure.
                    if metric=='service':
                        prior=[z for z in events_ if z[0]<lo]
                        live=states[state_idx[ri,lo]]
                        if prior and test(live,lo) and hit is not None and hit[0]<=lo:
                            pass
                        elif prior and test(live,lo):
                            if prior[-1][2]==live:
                                _,u,s,kind=prior[-1];hit=(lo,u,s,kind)
                    first_work={} if hit is None else work[hit[3],hit[1]]
                    row=dict(**key,policy=m,window=label,criterion=name,event=metric,lo=lo,hi=hi,
                             first_issue=hit[0] if hit else None,lag=hit[0]-lo if hit else None,censored=int(hit is None),
                             originating_opening=hit[1] if hit else None,state=encode(hit[2]) if hit else None)
                    for actor in ('own','shared_bank'):
                        for k in WORK:row[actor+'_'+k]=first_work.get(actor,{}).get(k,0) if hit else None
                    tabs['firsts'].append(row)
        all_roles[m]=record
    for old,new in (('direct','domain_direct'),('staged','domain_staged'),('fixed_pair','domain_pair')):
        a=original[MODES.index(old)];b=original[MODES.index(new)]
        yy=y[WARM:];h=held[WARM:];p0=a[WARM:];p1=b[WARM:]
        delta=np.where(yy,np.log(p1)-np.log(p0),np.log1p(-p1)-np.log1p(-p0))[h]
        different=np.flatnonzero(np.any(p0!=p1,axis=1));result=float(delta.sum())
        item=dict(**key,original=old,certified=new,held_gain=result,negative=int(result< -1e-8),tied=int(abs(result)<=1e-8),
                  first_forecast_difference=WARM+int(different[0]) if len(different) else None,changed_issues=len(different))
        for name,mode in [('old',old),('new',new)]:
            es=src['policies'][mode]
            for when,lo in [('initial',24),('post',56)]:
                rr=next(k for k in es['openings'] if k['block_id']>=lo)
                item[name+'_'+when+'_opening']=rr['block_id'];item[name+'_'+when+'_nominee']=encode(rr['challenger_state'])
            earliest=next((q for q in es['first_service'] if q.get('installed_role')=='T' or q['source']=='immediate'),None)
            item[name+'_first_growth_service']=earliest['effective_issue'] if earliest else None
            item[name+'_first_growth_state']=encode(earliest['state']) if earliest else None
        tabs['cases'].append(item)
    return tabs,numeric_worst


def synchronized(key,src,get,tabs):
    a=get('a_probabilities');ids=get('residual_state_ids');states=[st(v) for v in src['residual_states']];held=get('assessment_mask')
    same_hist={(r['policy'],r['opening']):r for r in tabs['displacements']}
    out=[]
    for old,new in [('staged','domain_staged'),('direct','domain_direct'),('fixed_pair','domain_pair')]:
        r0=src['policies'][old];r1=src['policies'][new]
        rev0={r['origin']:r for r in r0['reviews']};rev1={r['origin']:r for r in r1['reviews']}
        p0=a[MODES.index(old)];p1=a[MODES.index(new)]
        for rank0,rank1 in zip(r0['openings'],r1['openings'],strict=True):
            t=rank0['block_id'];assert t==rank1['block_id'] and rank0['history_block_ids']==rank1['history_block_ids']
            n0=st(rank0['challenger_state']);n1=st(rank1['challenger_state'])
            i0=st(rank0['incumbent_state']);i1=st(rank1['incumbent_state'])
            a0=same_hist[old,t];a1=same_hist[new,t]
            if old=='fixed_pair':
                target_t=t;role0=role1='immediate'
            else:
                target_t=rev0[t]['effective_issue'];assert target_t==rev1[t]['effective_issue']
                role0=rev0[t]['decision_role'];role1=rev1[t]['decision_role']
            d0=bool(a0['nominee_changed']);d1=bool(a1['nominee_changed'])
            at_open=(p0[t]!=p1[t])
            s0=s1=None;diff=np.empty(0,bool);domain_equal=None;mean_diff=None
            if target_t is not None:
                s0=states[ids[RESIDUAL.index(old),target_t]];s1=states[ids[RESIDUAL.index(new),target_t]]
                diff=(p0[target_t]!=p1[target_t]);domain_equal=same(offset(s0,DOMAIN),offset(s1,DOMAIN))
                mean_diff=float(np.abs(p0[target_t]-p1[target_t]).mean())
            out.append(dict(**key,original=old,certified=new,opening=t,effective_issue=target_t,terminal=int(target_t is None),
               original_incumbent=encode(i0),domain_incumbent=encode(i1),original_nominee=encode(n0),domain_nominee=encode(n1),
               same_incumbent=int(i0==i1),same_incumbent_function=int(same(offset(i0,DOMAIN),offset(i1,DOMAIN))),
               same_nominee=int(n0==n1),certified_nominee_three=int(n1 is not None and n1[0]==(0,1)),
               original_history_displaced=int(d0),domain_history_displaced=int(d1),
               original_rule_winner_differs_across_histories=int(a0['four_nominee']!=a1['four_nominee']),
               certified_rule_winner_differs_across_histories=int(a0['domain_nominee']!=a1['domain_nominee']),
               different_on_shared_incumbent=int(i0==i1 and n0!=n1),
               different_nominees_without_either_local_displacement=int(n0!=n1 and not d0 and not d1),
               different_nominees_with_inherited_state_and_local_displacement=int(n0!=n1 and i0!=i1 and (d0 or d1)),
               opening_changed_rows=int(at_open.sum()),opening_equal_rows=len(at_open)-int(at_open.sum()),
               original_decision_role=role0,domain_decision_role=role1,original_first_state=encode(s0),domain_first_state=encode(s1),
               next_state_differs=int(s0!=s1) if target_t is not None else None,
               next_full_domain_function_equal=None if domain_equal is None else int(domain_equal),
               first_issued_identical=int(not diff.any()) if target_t is not None else None,
               different_state_equal_first_forecast=int(s0!=s1 and not diff.any()) if target_t is not None else None,
               first_rows=len(diff),first_changed_rows=int(diff.sum()),first_equal_rows=len(diff)-int(diff.sum()),
               first_changed_held_rows=int((diff&held[target_t]).sum()) if target_t is not None else 0,
               first_held_rows=int(held[target_t].sum()) if target_t is not None else 0,mean_abs_first_probability_difference=mean_diff))
    return out


def cohort_row(args):
    law,d,seed,source,filename,temp=args
    meta=dict(law=law,delay=d,seed=seed);src=json.loads(source)
    with np.load(filename) as arr:
        get=lambda k:arr[f'seed_{seed}_{k}']
        rows,role_error=events(meta,src,get)
        rows['service'],fx_error=services(meta,src,get)
        rows['synchronized']=synchronized(meta,src,get,rows)
    p=Path(temp)/f'{seed}.jsonl.gz'
    with gzip.open(p,'wt',compresslevel=2) as o:
        for k,vals in rows.items():
            for v in vals:o.write(json.dumps((k,v),separators=(',',':'))+'\n')
    return str(p),max(fx_error.values()),role_error['forward_role_loss']


NAMES=('openings','reviews','displacements','firsts','service','actions','cases','synchronized')
FILES={k:('structure_'+k+('.csv' if k in ('actions','cases','service') else '.csv.gz')) for k in NAMES}


def records(name):
    path=OUT/FILES[name]
    with (gzip.open if path.suffix=='.gz' else open)(path,'rt',newline='') as f:yield from csv.DictReader(f)


def markdown(cols,rows):
    return ['| '+' | '.join(cols)+' |','| '+' | '.join('---' for _ in cols)+' |',*['| '+' | '.join(map(str,row))+' |' for row in rows],'']


def milestone_timings():
    timings=json.loads((OUT/'runtime.json').read_text())
    by={(v['law'],v['delay'],v['seed']):{m:{(t['kind'],t['opening']):t for t in v['policies'][m]['milestone_times']} for m in RESIDUAL} for v in timings['streams']}
    with (OUT/'structure_milestone_timing.csv').open('w',newline='') as f:
        writer=None
        for v in records('firsts'):
            m=v['policy'];event=v['event']
            k='opening' if event=='nomination' or m in IMMEDIATE else 'closure' if event=='confirmation' else 'first_service'
            rv={name:v[name] for name in ('law','delay','seed','policy','window','criterion','event','first_issue','originating_opening','censored','lag')}
            rec=None if v['originating_opening']=='' else by[v['law'],int(v['delay']),int(v['seed'])][m][k,int(v['originating_opening'])]
            rv.update(residual_cumulative_call_ns=rec['own_call_ns'] if rec else None,bank_cumulative_call_ns=rec['bank_call_ns'] if rec else None,
                      standalone_cumulative_call_ns=rec['own_call_ns']+rec['bank_call_ns'] if rec else None)
            if writer is None:writer=csv.DictWriter(f,fieldnames=list(rv));writer.writeheader()
            writer.writerow(rv)


def report():
    milestone_timings()
    human_time=defaultdict(list)
    with (OUT/'structure_milestone_timing.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            if r['law']=='band' and r['delay']=='2' and r['window']=='changed' and r['criterion']=='planted_partition' and not int(r['censored']):
                human_time[r['policy'],r['event']].append(int(r['standalone_cumulative_call_ns'])/1e6)
    totals=defaultdict(Counter);services=defaultdict(list);lat=defaultdict(list);pairs=defaultdict(Counter);cases=defaultdict(list)
    for r in records('actions'):
        if r['window']=='full':
            tot=totals[r['law'],int(r['delay']),r['policy']]
            for k,v in r.items():
                if k not in ('window','policy','seed','law','delay','lo','hi'):tot[k]+=float(v)
    for r in records('service'):
        if r['window']=='changed':services[r['law'],int(r['delay']),r['policy']].append(r)
    for r in records('firsts'):
        if r['window']=='changed' and r['criterion']=='planted_partition':
            lat[r['law'],int(r['delay']),r['policy'],r['event']].append(r)
    for r in records('synchronized'):
        c=pairs[r['law'],int(r['delay']),r['original']];c['n']+=1
        for k in ('same_incumbent','same_nominee','certified_nominee_three','different_on_shared_incumbent','different_nominees_without_either_local_displacement',
                  'different_nominees_with_inherited_state_and_local_displacement','terminal','first_rows','first_equal_rows','first_changed_rows',
                  'different_state_equal_first_forecast','original_history_displaced','domain_history_displaced','first_issued_identical'):
            c[k]+=int(r[k]) if r[k] else 0
    for r in records('cases'):cases[r['law'],int(r['delay']),r['original']].append(r)
    lines=['# What the certified three-cell search changed','',
           'The declared domain has 3,072 physical feature vectors. Only the pair (0,1) has three reachable leaves, 00, 10, and 11. Its fourth binary cell, 01, never enters a support denominator or penalty. The other 65 pairs retain four physical cells. Every rate below uses the fixed 24 seeds in its law and release clock.','',
           '## When the planted partition reached service','']
    rows=[]
    for law,d in COHORT:
        for m in ('staged','direct','domain_staged','domain_direct','domain_pair','band'):
            s=services[law,d,m]
            first=lat[law,d,m,'service'];seen=[int(r['lag']) for r in first if r['lag']]
            n=lambda f:sum(int(r[f]) for r in s)
            rows.append((law,d,m,f'{len(seen)}/24',f'{np.mean(seen):.2f}' if seen else '—',n('planted_partition_issues'),
                        n('raised_middle_issues'),n('false_active_issues'),n('nonzero_leaf_issues'),n('whole_function_exact_issues')))
    lines+=markdown(['Law','Delay','Policy','Seeds serving pair','Mean lag if served','Pair issues','Raised-middle issues','Wrong active feature issues','Nonneutral leaf-issues','Whole probability exact'],rows)
    lines+=['Each row has 3,840 post-change issue opportunities. Lag counts blocks from 56; a qualifying state already serving on 56 has zero lag. A nonneutral leaf-issue is one reachable leaf with nonzero fitted offset on one issue. Raised middle requires the residual correction to be constant within each true band and larger in 10 than in both outer bands. Wrong features are judged against the generating law in that phase.','',
           '## Real decisions at synchronized openings','',
           'The paired paths use the same released features, bank probabilities and readings. Their retained states can differ after an earlier decision. The three columns after “Different nominees” partition the openings with different actual nominees using the two detached same-history screens.','']
    rows=[]
    for l,d in COHORT:
        for m in ('staged','direct','fixed_pair'):
            c=pairs[l,d,m]
            rows.append((l,d,m,c['n'],c['n']-c['same_nominee'],c['different_on_shared_incumbent'],
               c['different_nominees_without_either_local_displacement'],c['different_nominees_with_inherited_state_and_local_displacement'],
               c['certified_nominee_three'],c['first_equal_rows'],c['first_changed_rows'],c['different_state_equal_first_forecast']))
    lines+=markdown(['Law','Delay','Original policy','Openings','Different nominees','Shared incumbent','Inherited state, neither local screen changed','Inherited state, local screen changed','Certified three-cell nominee','Equal first-service hours','Changed first-service hours','Different states, identical first forecast'],rows)
    lines+=['The first-service counts include every ordinary review closure, including a keep decision, and each opening of the immediately fitted pair. Terminal closures have zero service hours. Comparisons across histories describe paired deployments and include their subsequent adaptations.','',
           '## Selection on identical original evidence','']
    rows=[]
    for l,d in COHORT:
        for m in ('direct','domain_direct'):
            c=totals[l,d,m]
            rows.append((l,d,m,int(c['paired_choices']),int(c['nominee_changed']),int(c['displaces_present']),int(c['decided_state_changed']),
                         int(c['issued_state_changed']),int(c['next_a_changed']),int(c['next_changed_rows']),int(c['next_held_n']),f"{c['next_held_gain']:+.2f}"))
    lines+=markdown(['Law','Delay','Incumbent history','Openings','New nominee','Displaced existing nominee','Different decided state','Different effective state','Different first panels','Changed first hours','All held first hours','Held gain on first panels, nats'],rows)
    lines+=['These contrasts hold the incumbent, training history, subsequent four released panels and first-service bank fixed. The two finalists each face their own fitted component stumps where required. Positive first-panel gain is four-cell loss minus declared-domain loss. This matched comparison ends at the first panel and does not price later learning.','',
           '## Work to the planted partition after onset','']
    rows=[]
    for m in ('direct','staged','domain_staged','domain_direct','domain_pair','band'):
        for ev in ('nomination','confirmation','service'):
            arr=lat['band',2,m,ev];ok=[r for r in arr if not int(r['censored'])]
            avg=lambda k:'—' if not ok else f'{np.mean([float(r[k]) for r in ok]):,.1f}'
            rows.append((m,ev,f'{len(ok)}/24',avg('lag'),avg('own_structural_candidates'),avg('own_historical_grid_values'),
                         avg('shared_bank_bank_expert_rows_issued'),f'{np.mean(human_time[m,ev]):.2f}' if ok else '—'))
    lines+=markdown(['Policy','First event','Seeds','Mean lag if reached','Cumulative raw candidates','Historical grid values','Cumulative bank expert-row issues','Mean standalone call time, ms'],rows)
    lines+=['Costs accumulate from issue zero through the named call, separately for the residual and shared bank. At a closure the due bank release has run; first service also charges the new bank issue and the residual opening if due. Immediate policies choose and serve at the same opening and run no prospective confirmations.','',
           '## Original full probabilities on the physical domain','']
    rows=[]
    for m in ('truth','bank','root','guarded','unguarded','global','direct','domain_direct','domain_staged','fixed_pair','domain_pair','band'):
        ss=services['band',2,m]
        rows.append((m,sum(int(r['whole_function_exact_issues']) for r in ss),
                  f"{np.mean([float(r['mean_domain_absolute_probability_error']) for r in ss]):.5f}",
                  f"{np.mean([float(r['mean_domain_max_probability_error']) for r in ss]):.5f}"))
    lines+=markdown(['Policy','Correct whole probability / 3,840 issues','Mean absolute probability error','Mean worst-cell error'],rows)
    lines+=['For every issue the original fixed-bank weights give an intercept plus twelve probability differences. Evaluate the served offset on that bank on every physically allowed input. Whole-function recovery requires every probability to be within 10⁻¹² of the generating law. The planted partition and its nonneutral coefficients are counted independently of probability recovery.','',
            '## Negative and unchanged deployments','']
    rows=[]
    for l,d in COHORT:
        v=cases[l,d,'direct'];neg=[r for r in v if int(r['negative'])];tied=sum(int(r['tied']) for r in v)
        worst=min(v,key=lambda r:float(r['held_gain']))
        rows.append((l,d,len(v)-len(neg)-tied,tied,len(neg),worst['seed'],f"{float(worst['held_gain']):+.2f}",
                     worst['first_forecast_difference'] or '—',worst['old_first_growth_state'],worst['new_first_growth_state']))
    lines+=markdown(['Law','Delay','Certified wins','Ties','Losses','Least favorable seed','Gain, nats','First differing issue','Original first admitted state','Certified first admitted state'],rows)
    lines+=['Cases use withheld loss on all 192 scored issues; positive values favor the certified direct policy. State encodings give feature IDs and grid indices. A null first state means no ordinary growth was served. All seeds and each policy’s original first challenger and first post-onset challenger remain in the case ledger.','',
         '[Measured milestone call times](structure_milestone_timing.csv) · [Whole-domain service](structure_service.csv) · [Every opening](structure_openings.csv.gz) · [Review evidence](structure_reviews.csv.gz) · [Same-history choices](structure_displacements.csv.gz) · [Synchronized deployments](structure_synchronized.csv.gz) · [Milestones and censoring](structure_firsts.csv.gz) · [All seed cases](structure_cases.csv) · [Phase denominators](structure_actions.csv)']
    (OUT/'structure.md').write_text('\n'.join(lines)+'\n')


def main():
    assert (OUT/'controlled.json').is_file()
    nums=Counter();maxcube=maxprice=0.
    with tempfile.TemporaryDirectory(dir=OUT) as temp,ExitStack() as stack,ProcessPoolExecutor(max_workers=3) as pool:
        file={};writers={}
        for k,name in FILES.items():
            if name.endswith('.gz'):
                b=stack.enter_context((OUT/name).open('wb'));z=stack.enter_context(gzip.GzipFile(filename='',mode='wb',mtime=0,fileobj=b,compresslevel=4))
                file[k]=stack.enter_context(io.TextIOWrapper(z,encoding='utf8',newline=''))
            else:file[k]=stack.enter_context((OUT/name).open('w',newline=''))
        for l,d in COHORT:
            stem=f'{l}_d{d}'
            with gzip.open(OUT/(stem+'.jsonl.gz'),'rt') as src:
                jobs=((l,d,seed,line,str(OUT/(stem+'.npz')),temp) for seed,line in zip(SEEDS,src,strict=True))
                import itertools
                while batch:=list(itertools.islice(jobs,3)):
                    for fn,c,r in pool.map(cohort_row,batch):
                        maxcube=max(maxcube,c);maxprice=max(maxprice,r)
                        with gzip.open(fn,'rt') as part:
                            for line in part:
                                k,record=json.loads(line)
                                if k not in writers:writers[k]=csv.DictWriter(file[k],fieldnames=list(record));writers[k].writeheader()
                                writers[k].writerow(record);nums[k]+=1
                        Path(fn).unlink()
            print(stem,'shape and same-history rows priced',flush=True)
    report()
    print(dict(rows=nums,max_cube_reconstruction_error=maxcube,max_original_gate_price_error=maxprice),flush=True)


if __name__=='__main__':main()
