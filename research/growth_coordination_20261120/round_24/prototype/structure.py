"""Read frozen selected states, original bank weights and all prospective role prices."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import tempfile

import numpy as np

from scores import STRATA, SEEDS, WINDOWS
from study import HERE, MODES, RESIDUAL, GATED, ROLES, NATIVE, GRID, WARM, STOP

OUT=HERE/'results'
RATES=1/(1+np.exp(-np.asarray(GRID)))
FEAT=((np.arange(4096)[:,None]>>np.arange(12))&1).astype('u1')
STUMP_L,STUMP_H=np.where(~np.eye(11,dtype=bool))
FRAMES=('released','held','expected')
MARGINS={'ti':('I','T'),'tr':('R','T'),'ts0':('S0','T'),'ts1':('S1','T'),'ri':('I','R')}
NAMES=('structural_pair','nominal_x','nominal_z','nominal_xz','nominal_only_xz','nominal_wrong',
       'function_x','function_z','function_both','function_wrong','function_exact_features',
       'function_only_xz','nonadditive_xz','any_nonzero_offset','wrong_pair','whole_probability_exact')
TOL=1e-12


def pjson(v):
    return json.dumps(v,separators=(',',':'))


def state(v):
    return (tuple(v[0]),tuple(v[1])) if v is not None else None


def target_features(law,t):
    return set() if t<56 or law=='stationary' else {0} if law=='main_effect' else {0,1}


def reference_cube(law,t):
    xx=2*FEAT[:,0].astype(float)-1;zz=2*FEAT[:,1].astype(float)-1
    eta=np.zeros_like(xx) if not target_features(law,t) else .5*xx+(xx*zz if law=='interaction' else 0.)
    return 1/(1+np.exp(-eta))


def bank_cube(w):
    # Each stump is a one-feature function in probability space. Marginalize
    # its original mixture weight over the original unequal low/high grid IDs.
    ex=w[11:].reshape(12,110)
    low=ex@RATES[STUMP_L];high=ex@RATES[STUMP_H]
    intercept=(w[:11]@RATES[[5,0,1,2,3,4,6,7,8,9,10]])+low.sum()
    return intercept+FEAT@(high-low)


def residual_pattern(st):
    fs,idx=st
    cells=np.zeros(len(FEAT),dtype=int)
    for j in fs:cells=2*cells+FEAT[:,j]
    return set(fs),np.asarray(GRID)[np.asarray(idx)[cells]]


def native_pattern(tr):
    if tr[0]==0:
        return set(),np.full(len(FEAT),GRID[tr[1]])
    j=tr[1];la,lv=native_pattern(tr[2]);ra,rv=native_pattern(tr[3])
    return {j}|la|ra,np.where(FEAT[:,j]!=0,rv,lv)


def freeze_tuple(v):
    return tuple(freeze_tuple(x) if isinstance(x,list) else x for x in v)


def shape_info(axes,offset):
    # The grid is dyadic; original offset contrasts and equalities are exact.
    active={j for j in axes if np.any(offset!=offset[np.arange(len(offset))^(1<<j)])}
    v=offset.reshape(-1,4)
    phi=v[:,0]-v[:,1]-v[:,2]+v[:,3]
    return axes,active,bool(np.any(phi!=0)),float(np.max(abs(phi))),bool(np.any(offset!=0))


def output_service(key,src,get):
    law=key['law']
    weights=get('bank_weights');a=get('a_probabilities');mask=get('feature_masks');ids=get('residual_state_ids');old=get('native_tree_ids')
    cat=list(map(state,src['residual_states']));native=list(map(freeze_tuple,src['native_trees']))
    patterns={}
    for k,model in [('residual',cat),('native',native)]:
        for i,st in enumerate(model):
            axes,off=residual_pattern(st) if k=='residual' else native_pattern(st)
            patterns[k,i]=(off,shape_info(axes,off))
    null=(np.zeros(4096),shape_info(set(),np.zeros(4096)))
    series={m:[] for m in MODES};errors=Counter()
    for t in range(WARM,STOP):
        b=bank_cube(weights[t-WARM]);truth=reference_cube(law,t)
        oracle=target_features(law,t)
        for mi,m in enumerate(MODES):
            flag=None
            if m in RESIDUAL:
                off,info=patterns['residual',ids[RESIDUAL.index(m),t]]
            elif m in NATIVE:
                off,info=patterns['native',old[NATIVE.index(m),t]]
            else:
                off,info=null
            nom,act,phi,phimax,nonzero=info
            # Truth is an outcome comparator. Its structural encoding and the bank/rate
            # controls have no fitted offset state; their deployed functions are still priced.
            if m in RESIDUAL:
                num=b*np.exp(off);curve=num/((1-b)+num)
            elif m in NATIVE:
                curve=1/(1+np.exp(-off))
            elif m=='bank':curve=b
            elif m=='truth':curve=truth
            else:curve=np.full(4096,a[mi,t,0])
            err=float(np.max(np.abs(curve[mask[t]]-a[mi,t])))
            assert err<2e-13,(m,t,err)
            errors[m]=max(errors[m],err)
            maxerr=float(np.max(np.abs(curve-truth)))
            totals=dict(structural_pair=len(nom)==2,nominal_x=0 in nom,nominal_z=1 in nom,
                 nominal_xz={0,1}<=nom,nominal_only_xz=nom=={0,1},nominal_wrong=bool(nom-oracle),
                 function_x=0 in act,function_z=1 in act,function_both={0,1}<=act,function_wrong=bool(act-oracle),
                 function_exact_features=act==oracle,function_only_xz=act=={0,1},nonadditive_xz=phi,
                 any_nonzero_offset=nonzero,wrong_pair=len(nom)==2 and bool(nom-oracle),whole_probability_exact=maxerr<=TOL)
            series[m].append((totals,phimax,maxerr,float(np.mean(abs(curve-truth)))))
    rows=[]
    for m in MODES:
        for window,(lo,hi) in WINDOWS.items():
            subset=series[m][lo-WARM:hi-WARM]
            row=dict(**key,policy=m,window=window,lo=lo,hi=hi,issues=hi-lo)
            for name in NAMES:
                positions=[i for i,(val,*_) in enumerate(subset) if val[name]]
                row[name+'_issues']=len(positions)
                row['first_'+name+'_issue']=lo+positions[0] if positions else None
                row['first_'+name+'_delay']=positions[0] if positions else None
                row[name+'_censored']=int(not positions)
            row['max_abs_xz_offset_contrast']=max(v[1] for v in subset)
            row['mean_full_cube_max_abs_probability_error']=np.mean([v[2] for v in subset])
            row['mean_full_cube_absolute_probability_error']=np.mean([v[3] for v in subset])
            row['nominal_interpretation']=('bank_residual' if m in RESIDUAL else 'original_tree' if m in NATIVE else 'no_fitted_tree')
            rows.append(row)
    return rows,errors


def margin(losses,name):
    left,right=MARGINS[name]
    return losses[left]-losses[right] if left in losses and right in losses else None


def local_prices(roles,y,held,truth):
    output={name:{} for name in FRAMES}
    for role,a in roles.items():
        lo=-np.log1p(-a);hi=-np.log(a)
        obs=np.where(y,hi,lo)
        output['released'][role]=float(obs[~held].sum())
        output['held'][role]=float(obs[held].sum())
        output['expected'][role]=float(((1-truth)*lo+truth*hi)[held].sum())
    return output


def gate_history(key,src,get):
    y=get('labels')[...,0];held=get('assessment_mask');truth=get('true_a')
    states=get('residual_state_ids');roles=get('role_a_probabilities')
    history=get('history_block_ids');catalog=list(map(state,src['residual_states']))
    reviews=[];ranks=[];firsts=[];candidate_rows=[];summaries=[];counter=Counter()
    for j,m in enumerate(RESIDUAL):
        events=src['policies'][m];opens=events['openings'];trial={v['origin']:v for v in events['reviews']}
        service={v['review_origin']:v for v in events['first_service']}
        rankmap={};revmap={}
        for rr in opens:
            t=rr['block_id'];hist=[int(a) for a in history[t] if a>=0]
            assert hist==rr['history_block_ids'];rstate=state(rr['incumbent_state'])
            nominee=state(rr['challenger_state'])
            choice=state(rr['selected_state'])
            row=dict(**key,policy=m,opening=t,history_ids=pjson(hist),history_rows=rr['history_rows'],
                     known_a=rr['known_a_count'],positive=rr['a_one_count'],negative=rr['a_zero_count'],
                     incumbent=pjson(rstate),refit=pjson(rr['refit_state']),selected=pjson(choice),nominee=pjson(nominee),
                     incumbent_features=len(rstate[0]),nominee_features=None if nominee is None else len(nominee[0]),
                     nominal_true_pair=int(nominee is not None and nominee[0]==(0,1)),attempted=rr['attempted_candidates'],
                     eligible=rr['eligible_candidates'],ineligible=rr['ineligible_candidates'])
            assert row['attempted']==len(rr['candidates']) and row['eligible']==sum(c['eligible'] for c in rr['candidates'])
            cells=[];best=None
            for c in rr['candidates']:
                cf=tuple(c['features']);eligible=bool(c['eligible']);ss=state(c['state'])
                cc=c['cell_counts'];assert sum(cc)==rr['known_a_count'] and eligible==(min(cc)>=8)
                selected=nominee is not None and ss==nominee
                if selected:cells=cc
                if eligible:
                    assert abs(c['objective']-c['data_loss']-c['penalty'])<1e-10
                    order=(c['objective'],len(cf),cf)
                    if best is None or order<best[0]:best=(order,ss)
                candidate_rows.append(dict(**key,policy=m,opening=t,features=pjson(cf),n_features=len(cf),
                   cell_counts=pjson(cc),min_child=min(cc),max_child=max(cc),eligible=int(eligible),
                   candidate=pjson(ss),historical_data_loss=c['data_loss'],offset_penalty=c['penalty'],
                   penalized_objective=c['objective'],selected=int(selected),true_axes=int(set(cf)==target_features(key['law'],t))))
            assert nominee==(best[1] if best else None)
            row.update(nominee_min_child=min(cells) if cells else None,nominee_cell_counts=pjson(cells),
                       refit_penalized_objective=(rr['refit'] or {}).get('objective'),
                       nominee_penalized_objective=best[0][0] if best else None)
            ranks.append(row);rankmap[t]=row
            if t in service:
                e=service[t];i=e['effective_issue'];ss=state(e['state']);assert catalog[states[j,i]]==ss
                firsts.append(dict(**key,policy=m,opening=t,effective_issue=i,source=e['source'],
                    decision_role=e.get('decision_role'),installed_role=e.get('installed_role'),state=pjson(ss),
                    features=pjson(ss[0]),offset_indices=pjson(ss[1]),n_features=len(ss[0]),
                    nominal_true_pair=int(ss[0]==(0,1)),wrong_feature=int(bool(set(ss[0])-target_features(key['law'],i))),
                    forecast_hash=e['forecast_hash']))
            if m not in GATED:continue
            r=trial[t];role_states={s:state(st) for s,st in r['role_states'].items()}
            issue_ids=r['issued_issue_ids'];idx=GATED.index(m)
            pp={s:roles[idx,ROLES.index(s),issue_ids] for s in role_states}
            vals=local_prices(pp,y[issue_ids],held[issue_ids],truth[issue_ids])
            for role,value in vals['released'].items():
                error=abs(value-r['role_losses'][role]);assert error<1e-9
                counter['max_forward_error']=max(counter['max_forward_error'],error)
            gains={k:margin(vals['released'],k) for k in MARGINS}
            for k,g in gains.items():
                if g is None:assert r['gains'][k] is None
                else:assert abs(g-r['gains'][k])<1e-9
            vetoes=[k for k in ('ti','tr','ts0','ts1') if gains[k] is not None and gains[k]<(math.log(20) if k=='ti' else math.log(10))]
            full=len(issue_ids)==4
            role='censored' if not full else 'T' if 'T' in pp and not vetoes else 'R' if gains['ri']>=math.log(20) else 'I'
            assert r['decision_role']==role and (not full or tuple(vetoes)==tuple(r['vetoes']))
            service_index=r['effective_issue'];post=state(r['post_state']);new=role_states.get(role)
            if service_index is not None:
                assert service_index==t+3+key['delay'] and service[t]['effective_issue']==service_index
                assert state(service[t]['state'])==new==post
            else:assert t not in service and not r['installed']
            record=dict(**key,policy=m,opening=t,last_release_origin=r['block_id'],effective_issue=service_index,
                origin_proposal=pjson(nominee),post_state=pjson(post),n_nominee_features=row['nominee_features'],
                nominee_axes=None if nominee is None else pjson(nominee[0]),nominee_min_child=row['nominee_min_child'],
                consumed_blocks=r['panels_used'],known_a=r['cumulative_known_a'],held_n=int(held[issue_ids].sum()),
                issued_n=len(issue_ids)*y.shape[1],reason=r['reason'],terminal=int(r['terminal']),
                decision_role=role,installed_role=r['installed_role'],vetoes=pjson(r['vetoes']),
                nested_only_veto=int(full and gains['ti'] is not None and gains['ti']>=math.log(20) and bool(vetoes)),
                components_only_veto=int(full and gains['ts0'] is not None and gains['ti']>=math.log(20)
                         and gains['tr']>=math.log(10) and bool(vetoes)),structural_proposal=int(nominee is not None),
                direct_global_pair=int(nominee is not None and len(nominee[0])==2 and len(rstate[0])==0),
                true_pair_proposal=int(nominee is not None and nominee[0]==(0,1)),
                installed_wrong_feature=int(service_index is not None and r['installed_role']=='T'
                     and bool(set(post[0])-target_features(key['law'],service_index))))
            for k in ('ti','tr','ts0','ts1','ri'):
                record['veto_'+k]=int(k in r['vetoes']) if k!='ri' else int(full and gains['ri']<math.log(20))
                for fr in FRAMES: record[fr+'_'+k]=margin(vals[fr],k)
            for k in ROLES:
                record['state_'+k]=pjson(role_states.get(k))
                for fr in FRAMES:record[fr+'_loss_'+k]=vals[fr].get(k)
            reviews.append(record);revmap[t]=record
        for w,(lo,hi) in WINDOWS.items():
            ranked=[v for t,v in rankmap.items() if lo<=t<hi];reviewed=[v for t,v in revmap.items() if lo<=t<hi]
            fs=[v for v in service.values() if lo<=v['effective_issue']<hi]
            s=dict(**key,policy=m,window=w,lo=lo,hi=hi,issues=hi-lo,openings=len(ranked),
                   eligible_candidates=sum(v['eligible'] for v in ranked),ineligible_candidates=sum(v['ineligible'] for v in ranked),
                   attempted_candidates=sum(v['attempted'] for v in ranked),reviews=len(reviewed),
                   terminal=sum(r['terminal'] for r in reviewed),ordinary=sum(not r['terminal'] for r in reviewed),first_services=len(fs),
                   immediate_services=sum(f['source']=='immediate' for f in fs))
            for name in ('structural_proposal','direct_global_pair','true_pair_proposal','nested_only_veto','components_only_veto','installed_wrong_feature'):
                s[name]=sum(v[name] for v in reviewed)
            for name in ('T','R','I','censored'):
                s['decided_'+name]=sum(r['decision_role']==name for r in reviewed)
                s['installed_'+name]=sum(r['installed_role']==name for r in reviewed)
            for k in MARGINS:s['veto_'+k]=sum(r['veto_'+k] for r in reviewed)
            summaries.append(s)
    return dict(reviews=reviews,openings=ranks,first_service=firsts,candidates=candidate_rows,actions=summaries),counter


def table(header,rows):
    return ['| '+' | '.join(header)+' |','| '+' | '.join(['---']*len(header))+' |',
            *['| '+' | '.join(map(str,row))+' |' for row in rows],'']


def report(actions,services,reviews):
    A=defaultdict(Counter);V=defaultdict(list);R=defaultdict(list)
    for row in actions:
        if row['window']=='full':
            c=A[row['law'],row['delay'],row['policy']]
            for k,v in row.items():
                if isinstance(v,int) and k not in ('delay','seed','lo','hi'):c[k]+=v
    for row in services:
        V[row['law'],row['delay'],row['policy'],row['window']].append(row)
    for row in reviews:
        R[row['law'],row['delay'],row['policy']].append(row)
    lines=['# Which interactions reached service?','',
           'A growth decision is counted at the opening that produced its four frozen forward issues. Service starts only after the final due release. The 24 seeds in each row all contribute to the counts. A learner that never reaches a topology contributes zero served issues and a censored acquisition time.','',
           '## Prospective decisions','']
    rows=[]
    for law,d in STRATA:
        for m in ('staged','direct'):
            c=A[law,d,m]
            rows.append((law,d,m,c['reviews'],c['structural_proposal'],c['direct_global_pair'],c['installed_T'],c['installed_R'],
                         c['decided_I'],c['terminal'],c['installed_wrong_feature']))
    lines+=table(['Law','Delay','Policy','Reviews','Growth proposed','Direct pair proposed','Growth served','Refit served','Chose incumbent','Terminal reviews','Wrong-feature growth served'],rows)
    lines+=['Wrong-feature growth counts an installed expansion containing a feature outside the generating law at its first service. All features are extraneous before issue 56 and under stationarity. Terminal choices have no next service.','',
            '## Which comparisons vetoed direct proposals?','']
    rows=[]
    for law,d in STRATA:
        source=[r for r in R[law,d,'direct'] if r['reason']=='four_releases' and r['direct_global_pair']]
        rows.append((law,d,len(source),*(sum(r['veto_'+k] for r in source) for k in ('ti','tr','ts0','ts1')),
                     sum(r['nested_only_veto'] for r in source),sum(r['components_only_veto'] for r in source)))
    lines+=table(['Law','Delay','Completed direct pair trials','Failed served incumbent','Failed current refit','Failed first stump','Failed second stump','Veto after passing incumbent','Veto confined to component stumps'],rows)
    lines+=['Threshold failures can overlap. The complete review table contains every subset of failures, signed same-panel gains on released readings, withheld readings and probability-weighted withheld risk.','',
            '## Time to the nominal and functional interaction','']
    rows=[]
    for law,d in STRATA:
        for m in ('staged','direct','fixed_pair'):
            src=V[law,d,m,'changed'];n=sum(v['issues'] for v in src)
            flags=('nominal_only_xz','function_only_xz','nonadditive_xz','wrong_pair','whole_probability_exact')
            attempts=[v['first_nonadditive_xz_delay'] for v in src if v['first_nonadditive_xz_delay'] is not None]
            rows.append((law,d,m,n,*(sum(v[k+'_issues'] for v in src) for k in flags),str(len(attempts))+'/24',
                         f'{np.mean(attempts):.2f}' if attempts else '—'))
    lines+=table(['Law','Delay','Policy','Post-change issues','Nominal {0,1}','Function uses exactly {0,1}','Nonzero X×Z offset','Wrong pair','Entire probability correct','Ever served X×Z','Mean delay if served'],rows)
    lines+=['The nominal pair lists the selected feature IDs. Functional dependence requires different fitted offsets when each feature is flipped, holding all other bits fixed. The mixed offset contrast is d00−d01−d10+d11. For the crossed residual this is nonzero precisely when its offsets are nonadditive on X and Z. Delay zero includes a state already served at issue 56. Conditional mean delay uses only acquiring seeds; the previous column gives its denominator.','',
            '## Whole-function error on the delayed interaction','',
            'Each scored issue is evaluated at all 4,096 possible binary feature vectors, keeping that issue’s actually updated bank weights. The full-cube equality tolerance is 10⁻¹² in A probability; the error columns average first over each original issue and then its 24 seeds.','']
    rows=[]
    for m in ('truth','base','rolling','pooled','root','immediate','guarded','unguarded','bank','global','staged','direct','fixed_stump','fixed_pair'):
        src=V['interaction',2,m,'changed']
        rows.append((m,sum(v['whole_probability_exact_issues'] for v in src),
                     f"{np.mean([v['mean_full_cube_absolute_probability_error'] for v in src]):.5f}",
                     f"{np.mean([v['mean_full_cube_max_abs_probability_error'] for v in src]):.5f}"))
    lines+=table(['Policy','Correct entire probability / 3,840 issues','Mean absolute error','Mean worst-cell error'],rows)
    lines+=['The full-cube calculation integrates the original bank weights into an intercept and twelve one-feature differences in probability space. The served residual tilt is then applied on each binary vector. The bank can retain probability differences on distractor features even when the residual selects exactly the planted pair.','',
            '## Released-history search and support','']
    rows=[]
    for m in RESIDUAL:
        c=A['interaction',2,m];rec=R['interaction',2,m]
        support=[v['nominee_min_child'] for v in rec if v['nominee_min_child'] is not None]
        rows.append((m,c['openings'],c['attempted_candidates'],c['eligible_candidates'],c['ineligible_candidates'],
                     min(support) if support else '—',c['first_services']))
    lines+=table(['Policy','Openings','Candidate topologies examined','Eligible','Unsupported','Smallest proposed child in gated trials','Actual next or immediate services'],rows)
    lines+=['A fixed-capacity policy selects on each opening. Each gated ordinary closure supplies the next actually served state, including a keep decision. The candidate archive contains every attempted child support and penalized score.','',
            '[Cohort and phase occupancy](structure_service.csv) · [Decision denominators](structure_actions.csv) · [All openings](structure_openings.csv.gz) · [All candidate fits](structure_candidates.csv.gz) · [All prospective hurdles](structure_reviews.csv.gz) · [Actual first services](structure_first_service.csv.gz)']
    (OUT/'structure.md').write_text('\n'.join(lines)+'\n')


def stream_reports(args):
    law,delay,seed,filename,ev_text,directory=args
    src=json.loads(ev_text);key=dict(law=law,delay=delay,seed=seed)
    assert (src['law'],src['delay'],src['seed'])==(law,delay,seed)
    with np.load(filename) as z:
        get=lambda k:z[f'seed_{seed}_{k}']
        rows,errs=gate_history(key,src,get)
        rows['service'],cube_errors=output_service(key,src,get)
    path=Path(directory)/f'{law}_d{delay}_{seed}.jsonl.gz'
    with gzip.open(path,'wt') as f:
        for name,records in rows.items():
            for r in records:f.write(json.dumps([name,r],separators=(',',':'))+'\n')
    return path,errs,cube_errors


FILES={k:'structure_'+k+('.csv' if k in ('actions','service') else '.csv.gz') for k in
       ('actions','service','reviews','openings','first_service','candidates')}


def main():
    if not (OUT/'controlled.json').is_file():
        raise RuntimeError('An archived controlled manifest is required')
    total=Counter();cube_errors=Counter();price_error=0.
    collect=defaultdict(list)
    with tempfile.TemporaryDirectory(dir=OUT) as temp, ProcessPoolExecutor(max_workers=4) as pool, ExitStack() as stack:
        sinks={}
        for name,f in FILES.items():
            if f.endswith('.gz'):
                handle=stack.enter_context((OUT/f).open('wb'))
                raw=stack.enter_context(gzip.GzipFile(fileobj=handle,filename='',mode='wb',mtime=0,compresslevel=4))
                import io
                sinks[name]=stack.enter_context(io.TextIOWrapper(raw,encoding='utf-8',newline=''))
            else:sinks[name]=stack.enter_context((OUT/f).open('w',newline=''))
        writers={}
        for l,d in STRATA:
            stem=f'{l}_d{d}'
            with gzip.open(OUT/(stem+'.jsonl.gz'),'rt') as e:
                it=((l,d,s,str(OUT/(stem+'.npz')),line,temp) for s,line in zip(SEEDS,e,strict=True))
                for path,errs,errors in pool.map(stream_reports,it):
                    for k,v in errors.items():cube_errors[k]=max(v,cube_errors[k])
                    price_error=max(price_error,errs['max_forward_error'])
                    with gzip.open(path,'rt') as source:
                        for line in source:
                            k,r=json.loads(line)
                            if k not in writers:
                                writers[k]=csv.DictWriter(sinks[k],fieldnames=list(r));writers[k].writeheader()
                            writers[k].writerow(r);total[k]+=1
                            if k in ('reviews','service','actions'):collect[k].append(r)
                    path.unlink()
    report(collect['actions'],collect['service'],collect['reviews'])
    return dict(rows=dict(total),cube_errors=dict(cube_errors),prospective_reprice_error=price_error)


if __name__=='__main__':
    print(main(),flush=True)
