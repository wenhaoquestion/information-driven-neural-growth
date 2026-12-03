"""Score issued forecasts and recover functions and phase transitions from original-ID case ledgers."""
import csv
from itertools import combinations
import json
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
CLOCKS=(2,1)
MODES=('base','warm_anchor','warm_two','immediate','mixture','mutable_one','protected_two','joint','strict_joint','separate_no_fallback','separate')
GATED=('mutable_one','protected_two','joint','strict_joint','separate_no_fallback','separate')
LAWS={'add_retire_old':'Retire original','add_retire_new':'Retire newer','persistent_add':'Both persist','replace':'Replace immediately','stationary':'Keep original'}
PERIODS={'full':(24,216),'stable':(24,56),'middle':(56,120),'final':(120,216)}
PAIRS=list(combinations(range(12),2))
OFF=np.array([-1.,-.5,.5,1.])


def cube_gram():
    # Every 12-sign combination once. Each pair monomial is one Walsh basis column.
    z=2*((np.arange(2**12)[:,None]>>np.arange(12))&1)-1
    phi=z[:,[i for i,j in PAIRS]]*z[:,[j for i,j in PAIRS]]
    gram=phi.T@phi
    assert np.array_equal(gram, len(z)*np.eye(len(PAIRS),dtype=int))
    return gram


def coefficients(ids):
    weights=np.zeros((len(ids),len(PAIRS)))
    for j in range(ids.shape[1]):
        e=ids[:,j]; t=np.flatnonzero(e>0)
        weights[t,(e[t]-1)//4]+=OFF[(e[t]-1)%4]
    return weights


def state(row):
    return tuple(sorted(int(a) for a in row if a>0))


def format_state(s):
    return ','.join(str(i) for i in s)


def paired(v):
    v=np.array(v); mu=float(v.mean()); radius=float(1.96*v.std(ddof=1)/np.sqrt(len(v)))
    return dict(mean=mu,lower=mu-radius,upper=mu+radius,better=int((v< -1e-8).sum()),
                tied=int((abs(v)<=1e-8).sum()),worse=int((v>1e-8).sum()))


def hit_info(ok,lo,hi):
    indices=np.flatnonzero(ok[lo:hi])
    return dict(blocks=hi-lo,exact_blocks=len(indices),lag=int(indices[0]) if len(indices) else None,
                censored=not len(indices),exact_at_start=bool(ok[lo]),exact_at_end=bool(ok[hi-1]))


def write_csv(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def table(cols,rows):
    return '\n'.join('| '+' | '.join(map(str,r))+' |' for r in [cols,['---']*len(cols),*rows])


def format_ci(b):
    return f"{b['mean']:+.2f} [{b['lower']:+.2f}, {b['upper']:+.2f}]"


def main():
    gram=cube_gram()
    assert np.all(np.diag(gram)==4096)
    scores=[]; contrasts=[]; recoveries=[]; actions=[]; reviews=[]; transitions=[]
    result={}
    for law in LAWS:
        folded={str(d):{key:[] for key in PERIODS} for d in CLOCKS}
        with np.load(OUT/(law+'.npz'),allow_pickle=False) as ar:
            for seed in range(91500,91524):
                def get(key):return ar[f'seed_{seed}_{key}']
                y,valid,theta,p=get('labels'),get('valid').astype(bool),get('true_probabilities'),get('probabilities')
                terms,ids=get('true_entry_ids'),get('active_ids')
                truth_weights=coefficients(terms)
                nominee,shadow=get('nominee_ids'),get('shadow_probabilities')
                cuts,cprob=get('cut_ids'),get('cut_probabilities')
                assert np.array_equal(p[:,:,0:24],np.broadcast_to(get('bases')[:24],p[:,:,0:24].shape))
                obs=np.where(valid,-np.where(y==1,np.log(p),np.log1p(-p)),0)
                exp=np.where(valid,-theta*np.log(p)-(1-theta)*np.log1p(-p),0)
                np.testing.assert_allclose(exp,get('expected_losses'),rtol=0,atol=2e-14)
                U=state(terms[0])[0]
                middle_truth,final_truth=state(terms[56]),state(terms[120])
                for k,delay in enumerate(CLOCKS):
                    actual=p[k]
                    mix=MODES.index('mixture')
                    components=[MODES.index(name) for name in ('protected_two','mutable_one')]
                    np.testing.assert_allclose(actual[mix],actual[components].mean(axis=0),atol=2e-14,rtol=0)
                    for label,(lo,hi) in PERIODS.items():
                        observed=obs[k,:,lo:hi].sum(axis=(1,2)); expected=exp[k,:,lo:hi].sum(axis=(1,2))
                        folded[str(delay)][label].append(np.stack([observed,expected],axis=-1))
                        for m,arm in enumerate(MODES):
                            scores.append(dict(law=law,seed=seed,delay=delay,arm=arm,window=label,blocks=hi-lo,
                                valid_cases=int(valid[lo:hi].sum()),observed=observed[m],expected=expected[m]))
                            if arm!='separate':
                                contrasts.append(dict(law=law,seed=seed,delay=delay,window=label,comparator=arm,
                                    separate_minus_observed=observed[-1]-observed[m],separate_minus_expected=expected[-1]-expected[m]))
                    exact={}; identities={}; anyterm={}; termcounts={}
                    for m,arm in enumerate(MODES):
                        if arm=='mixture':continue
                        delta=coefficients(ids[k,m])-truth_weights
                        # Orthogonality on the entire signed cube makes this squared error exact.
                        exact[arm]=np.sum(delta*delta,axis=1)==0
                        pred_states=list(map(state,ids[k,m]))
                        identities[arm]=np.array([s==state(t) for s,t in zip(pred_states,terms,strict=True)])
                        anyterm[arm]=np.array([bool(set(s)&set(t)) for s,t in zip(pred_states,terms,strict=True)])
                        termcounts[arm]=np.count_nonzero(ids[k,m]>0,axis=1)
                        assert np.array_equal(identities[arm],exact[arm])
                    exact['mixture']=exact['protected_two']&exact['mutable_one']
                    issued_whole=get('function_match')[k]
                    for m,arm in enumerate(MODES):
                        assert np.array_equal(exact[arm][24:],issued_whole[m,24:])
                        true_panel=np.max(abs(actual[m]-theta),axis=-1)<=1e-12
                        assert np.all(true_panel[exact[arm]])
                        for label,(lo,hi) in list(PERIODS.items())[1:]:
                            v=hit_info(exact[arm],lo,hi)
                            recoveries.append(dict(law=law,delay=delay,seed=seed,arm=arm,phase=label,
                                required= format_state(state(terms[lo])),**v,exact_fraction=v['exact_blocks']/v['blocks'],
                                observed_panel_equal=int(true_panel[lo:hi].sum()),valid_cases=int(valid[lo:hi].sum()),
                                cases_issued_exactly=int(valid[lo:hi][exact[arm][lo:hi]].sum()),
                                canonical_id_equal_blocks=int(identities[arm][lo:hi].sum()) if arm!='mixture' else None,
                                any_required_term_blocks=int(anyterm[arm][lo:hi].sum()) if arm!='mixture' else None,
                                active_term_blocks=int(termcounts[arm][lo:hi].sum()) if arm!='mixture' else None))
                        for th in (.2,.5,.8):
                            good=valid[24:];pos=y[24:]==1; action=actual[m,24:]>=th
                            actions.append(dict(law=law,seed=seed,delay=delay,arm=arm,threshold=th,valid=int(good.sum()),
                                event=int((good&pos).sum()),nonevent=int((good&~pos).sum()),hit=int((good&pos&action).sum()),
                                missed=int((good&pos&~action).sum()),false_alarm=int((good&~pos&action).sum()),
                                correct_rejection=int((good&~pos&~action).sum())))
                        middle=hit_info(exact[arm],56,120); final=hit_info(exact[arm],120,216)
                        successive=bool(middle['exact_blocks'] and final['exact_blocks'])
                        direct=[]
                        if arm!='mixture':
                            direct=[t for t in range(120,216) if state(ids[k,m,t-1])==middle_truth and state(ids[k,m,t])==final_truth and middle_truth!=final_truth]
                        transitions.append(dict(law=law,delay=delay,seed=seed,arm=arm,U=U,
                            middle_truth=format_state(middle_truth),final_truth=format_state(final_truth),middle_hit=not middle['censored'],
                            middle_lag=middle['lag'],final_hit=not final['censored'],final_lag=final['lag'],
                            exact_in_both_phases=successive,final_state_directly_from_middle=bool(direct) if arm!='mixture' else None,
                            first_direct_edit=direct[0] if direct else None))
                    for j,arm in enumerate(GATED):
                        m=MODES.index(arm);installed={}
                        for t in range(24,216):
                            if np.all(nominee[k,j,t]<0):continue
                            proposal=state(nominee[k,j,t]);inc=state(ids[k,m,t]);cut=state(cuts[k,j,t]);due=t+delay
                            assert cut==tuple(sorted(set(inc)&set(proposal)))
                            gone=set(inc)-set(cut);new=set(proposal)-set(cut)
                            assert max(len(gone),len(new))==1
                            action='replace' if gone and new else 'insert' if new else 'delete'
                            good=valid[t]; yy=y[t,good]
                            def trial_loss(pp):return float(-np.log(np.where(yy==1,pp[good],1.-pp[good])).sum())
                            ls,lk,lt=map(trial_loss,(actual[m,t],cprob[k,j,t],shadow[k,j,t]))
                            st,sk,kt=ls-lt,ls-lk,lk-lt
                            assert abs(st-sk-kt)<1e-11
                            split=arm in ('separate','separate_no_fallback')
                            threshold=np.log(20) if action=='replace' and (split or arm=='strict_joint') else np.log(10)
                            branch='S'
                            if good.any() and st>=threshold and (action!='replace' or not split or kt>=np.log(10)):
                                branch='T'
                            elif good.any() and arm=='separate' and action=='replace' and sk>=np.log(20):branch='K'
                            approved=branch!='S';live=approved and due<216
                            chosen={'S':inc,'K':cut,'T':proposal}[branch]
                            if live:installed[due]=chosen
                            reviews.append(dict(law=law,delay=delay,seed=seed,arm=arm,issue=t,due=due,
                                incumbent=format_state(inc),cut=format_state(cut),challenger=format_state(proposal),
                                proposed_action=action,same_pair=bool(gone and new and (next(iter(gone))-1)//4==(next(iter(new))-1)//4),
                                valid_cases=int(good.sum()),loss_S=ls,loss_K=lk,loss_T=lt,gain_ST=st,gain_SK=sk,gain_KT=kt,
                                removal_pass=sk>=np.log(20),addition_pass=kt>=np.log(10),joint20_pass=st>=np.log(20),
                                decision=branch,qualified=approved,installed=live,actual_state=format_state(chosen if live else inc),
                                actual_edit=('delete' if branch=='K' else action) if live else None,terminal=due>=216,
                                numerically_equal_ST=bool(np.max(abs(actual[m,t]-shadow[k,j,t]),initial=0)<=1e-12)))
                        observed={t:state(ids[k,m,t]) for t in range(25,216) if state(ids[k,m,t-1])!=state(ids[k,m,t])}
                        assert observed==installed,(seed,law,delay,arm)
        result[law]={}
        for d in CLOCKS:
            clock={}
            for label in PERIODS:
                v=np.array(folded[str(d)][label])
                clock[label]={typ:dict(absolute={a:float(v[:,m,j].mean()) for m,a in enumerate(MODES)},
                    contrasts={a:paired(v[:,-1,j]-v[:,m,j]) for m,a in enumerate(MODES[:-1])})
                    for j,typ in enumerate(('observed','expected'))}
            clock['attainment']={}
            for arm in MODES:
                ss=[r for r in transitions if (r['law'],r['delay'],r['arm'])==(law,d,arm)]
                clock['attainment'][arm]={phase:dict(hit=sum(r[phase+'_hit'] for r in ss),
                    median_lag=float(np.median([r[phase+'_lag'] for r in ss if r[phase+'_hit']])) if any(r[phase+'_hit'] for r in ss) else None)
                    for phase in ('middle','final')}
                clock['attainment'][arm].update(successive=sum(r['exact_in_both_phases'] for r in ss),
                    direct=sum(bool(r['final_state_directly_from_middle']) for r in ss) if arm!='mixture' else None)
            result[law][str(d)]=clock
    for name,rows in [('seed_scores',scores),('seed_contrasts',contrasts),('seed_recovery',recoveries),
                      ('seed_transitions',transitions),('seed_actions',actions),('reviews',reviews)]:
        write_csv(name+'.csv',rows)
    (OUT/'summary.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    parts=['# Paired scores for three-path replacement confirmation',
        'Each reported loss is cumulative nats per seed over 192 scored blocks, including all 12,288 cases. Each law uses 24 paired seeds. Intervals are the paired mean difference ± 1.96 seed standard errors. Conditional expected loss uses the issued probabilities and known current law on the observed inputs and training history.']
    for d in CLOCKS:
        parts.append('## '+('Two-block' if d==2 else 'One-block')+' delay')
        for typ in ('observed','expected'):
            parts.extend(['### '+('Observed' if typ=='observed' else 'Conditional expected')+' loss',
                table(['Policy',*LAWS.values()],[[a,*[f"{result[l][str(d)]['full'][typ]['absolute'][a]:.2f}" for l in LAWS]] for a in MODES]),
                table(['Separate minus',*LAWS.values()],[[a,*[format_ci(result[l][str(d)]['full'][typ]['contrasts'][a]) for l in LAWS]] for a in MODES[:-1]])])
        rows=[]
        for l in LAWS:
            for a,r in result[l][str(d)]['attainment'].items():
                rows.append([LAWS[l],a,r['middle']['hit'],r['middle']['median_lag'],r['final']['hit'],r['final']['median_lag'],r['successive'],r['direct']])
        parts.append(table(['Law','Arm','Exact middle / 24','Median lag if reached','Exact final / 24','Median lag if reached','Exact in sequence / 24','Direct middle-to-final edit / 24'],[['—' if v is None else v for v in row] for row in rows]))
    parts.append('Lag zero denotes exact service on the first issue of a phase. Exact service in sequence requires at least one exact middle-phase issue and at least one exact final-phase issue. A direct edit requires an actual discrete-state change directly from the middle target to the final target in the final phase. A mixture has no discrete edit of its own. Its whole-function recovery requires both member functions to equal truth under the two possible exogenous offsets for each signed input. The signed-pair Gram matrix on all 4,096 inputs is 4,096 times identity. This establishes whole-function equality from equality of coefficients for the discrete models.')
    (OUT/'tables.md').write_text('\n\n'.join(parts)+'\n')
    print('Verified the full signed cube and',len(scores),'phase scores,',len(recoveries),'recovery rows and',len(reviews),'reviews.')


if __name__=='__main__':
    main()
