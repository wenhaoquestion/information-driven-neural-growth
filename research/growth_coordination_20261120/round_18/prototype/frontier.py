"""Exposure and worst-completion accounts, including every release and terminal prefix."""
import csv
import gzip
import json
import math

import numpy as np

from scores import BUDGETS, LAWS, MODES, OUT, WINDOWS, WRAPS, write


def first(flags,offset=0):
    idx=np.flatnonzero(flags)
    return int(idx[0]+offset) if idx.size else None


def main():
    exposure=[];front=[];lanes=[];checked=0;max_error=0
    with gzip.open(OUT/'capital_prefixes.csv.gz','wt',newline='') as f:
        writer=None
        for law in LAWS:
            with np.load(OUT/f'{law}.npz') as data,gzip.open(OUT/f'{law}.jsonl.gz','rt') as events:
                for line in events:
                    evt=json.loads(line);seed=evt['seed']
                    def get(k):return data[f'seed_{seed}_{k}']
                    prob=get('probabilities');exp=get('exposures');valid=get('valid');lab=get('labels')
                    lo=get('residual_tuple_ids');coef=get('residual_coefficients');anchors=get('anchor_ids')
                    for ci,d in enumerate((2,1)):
                        r,p=prob[ci,4:6];div=np.max(abs(p-r),axis=-1)>1e-10;eq=np.all(r==p,axis=-1)
                        state=(lo[ci,4]==lo[ci,5])&(coef[ci,4]==coef[ci,5])&(anchors[ci,4]==anchors[ci,5])
                        like=lambda a:np.where(lab==1,np.log(a),np.log1p(-a))
                        for wi,m in enumerate(WRAPS):
                            arr=exp[ci,wi];out=prob[ci,MODES.index(m)]
                            raw=np.where(valid,like(out)-like(r),0.).sum(axis=1)
                            for w,(a,b) in WINDOWS.items():
                                x=arr[a:b];select=div[a:b];s=x[select];moved=np.max(abs(out[a:b]-r[a:b]),axis=-1)>1e-10
                                exposure.append(dict(law=law,seed=seed,delay=d,policy=m,window=w,issues=b-a,
                                    bit_equal=int(eq[a:b].sum()),equal_full_function=int(state[a:b].sum()),divergent=int(select.sum()),
                                    materially_moved=int(moved.sum()),lambda_mean=float(x.mean()),lambda_sum_divergent=float(s.sum()),
                                    lambda_mean_divergent=float(s.mean()) if s.size else None,lambda_min=float(x.min()),lambda_max=float(x.max()),
                                    zero=int((x==0).sum()),near_zero=int(((x>0)&(x<=1e-6)).sum()),interior=int(((x>1e-6)&(x<1-1e-6)).sum()),
                                    near_one=int(((x>=1-1e-6)&(x<1)).sum()),one=int((x==1).sum()),
                                    first_divergent_issue=first(select,a),first_material_output_change=first(moved,a),
                                    first_material_above_zero_on_difference=first(select&(x>1e-6),a),
                                    first_material_below_one_on_difference=first(select&(x<1-1e-6),a),
                                    first_near_zero_on_difference=first(select&(x<=1e-6),a)))
                            pol=evt['clocks'][str(d)]['policies'][m]
                            if m=='bayes':
                                # Each lane is a fixed-prior, exp(-loss/M) two-expert game.
                                for lane in range(d):
                                    where=np.arange(lane,len(r),d)
                                    losses=np.stack([-np.where(valid,like(z),0.).sum(axis=1)[where] for z in (r,p,out)]).cumsum(axis=1)
                                    regrets=losses[2]-np.minimum(losses[0],losses[1])
                                    assert regrets.max()<=64*math.log(2)+1e-8
                                    lanes.append(dict(law=law,seed=seed,delay=d,lane=lane,issues=len(where),max_prefix_excess=float(regrets.max()),
                                        terminal_excess=float(regrets[-1]),bound=64*math.log(2),terminal_proposal_log_odds=(losses[0,-1]-losses[1,-1])/64))
                            if m not in BUDGETS:continue
                            budget=BUDGETS[m];iss=pol['issues'];rel=pol['releases'];pending={};earned=missing=discarded=0.
                            best_margin=budget;worst_observed=0.;minfree=budget;reservations=0.;max_open=0.;first_gain=None;first_loss=None;min_info=None
                            chronology=[]
                            for i in range(len(r)):
                                if i>=d:chronology.append((rel[i-d],False))
                                chronology.append((iss[i],True))
                            chronology.extend((z,False) for z in rel[-d:])
                            # Compute worst loss from actual emitted odds, separately from native formula W.
                            rowworst=np.maximum(np.log(r)-np.log(out),np.log1p(-r)-np.log1p(-out))
                            for idx,(rec,is_issue) in enumerate(chronology):
                                t=rec['block_id'];cost=rec['reservation']
                                if is_issue:
                                    pending[t]=rowworst[t].sum();reservations+=cost
                                else:
                                    pending.pop(t)
                                    missing+=rowworst[t,~valid[t]].sum()
                                    earned+=raw[t]
                                    if raw[t]>1e-12 and first_gain is None:first_gain=t
                                    if raw[t]<-1e-12 and first_loss is None:first_loss=t
                                    discarded+=(max(0.,rec['pessimistic_gain']) if m=='no_reinvest' else 0.)
                                open_cost=sum(pending.values());margin=budget+earned-missing-open_cost
                                observed_loss=-earned;worst_observed=max(worst_observed,observed_loss)
                                if min_info is None or margin<best_margin:
                                    best_margin=margin;min_info=(idx,t,rec['stage'])
                                minfree=min(minfree,rec['free_after']);max_open=max(max_open,rec['outstanding_after'])
                                error=max(abs(rec['cumulative_realized_gain']-earned),abs(rec['free_after']-(margin-discarded)))
                                max_error=max(max_error,error);assert margin>=-1e-8 and error<1e-8,(law,seed,d,m,rec,error)
                                row=dict(law=law,seed=seed,delay=d,policy=m,event=idx,stage=rec['stage'],origin=t,terminal=int(rec.get('terminal',False)),
                                    exposure=rec['exposure'],maximum_full_charge=rec['worst_full_charge'],original_charge=cost,
                                    capacity=rec['capacity'],released_valid_gain=rec['realized_gain'],released_missing_charge=rec['missing_charge'],
                                    cumulative_valid_gain=earned,cumulative_missing_charge=missing,cumulative_discarded_gain=discarded,open_issues=len(pending),
                                    emitted_open_liability=open_cost,capital_after=rec['capital_after'],outstanding_after=rec['outstanding_after'],
                                    free_after=rec['free_after'],all_completion_margin=margin)
                                if writer is None:writer=csv.DictWriter(f,fieldnames=list(row));writer.writeheader()
                                writer.writerow(row);checked+=1
                            assert not pending and min_info is not None
                            front.append(dict(law=law,seed=seed,delay=d,policy=m,budget=budget,minimum_guarantee_margin=best_margin,
                                minimum_margin_event=min_info[0],minimum_margin_origin=min_info[1],minimum_margin_stage=min_info[2],
                                maximum_prefix_observed_loss=worst_observed,minimum_free_capital=minfree,maximum_outstanding=max_open,
                                total_charged=reservations,cumulative_valid_gain=earned,cumulative_pessimistic_gain=earned-missing,
                                terminal_capital=rec['capital_after'],discarded_gains=discarded,first_profitable_origin=first_gain,first_adverse_origin=first_loss))
    write('exposure.csv',exposure);write('seed_frontier.csv',front);write('bayesian_lanes.csv',lanes)
    (OUT/'prefix_verification.json').write_text(json.dumps(dict(status='PASS',prefixes=checked,max_abs_reconciliation_nats=max_error,
        source='Original sent m and r. Worst adverse binary result on every pending or permanently unavailable row.'),indent=2)+'\n')


if __name__=='__main__':main()
