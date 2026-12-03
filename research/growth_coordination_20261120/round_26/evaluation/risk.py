"""Independent same-set pricing of issued binary probabilities. No learner imports."""
import hashlib
import math

import numpy as np

EPSILON=math.log1p(1/20)
ALLOWANCE=1/21


def excess(q,p):
    """Return loss(p)-loss(q) for y=0,1. Use the original difference near equality."""
    d=p-q
    zero=np.log1p(-q)-np.log1p(-p);one=np.log(q)-np.log(p)
    small=np.abs(d)<=.5*(1-p)
    zero[small]=np.log1p(d[small]/(1-p[small]))
    small=np.abs(d)<=.5*p
    one[small]=np.log1p(-d[small]/p[small])
    return np.column_stack((zero,one))


def check_arm(arm,q,g,p,u,c):
    for v in (q,g,p):
        if not np.all(np.isfinite(v)&(v>0)&(v<1)):raise ValueError("Non-interior binary probability")
    if not np.all((u>=0)&(u<=1)&np.isfinite(c)):raise ValueError("Invalid issued weights or prices")
    if not np.all((np.minimum(q,g)<=p)&(p<=np.maximum(q,g))):raise ValueError("Out-of-segment emission")
    costs=excess(q,p);worst=costs.max(axis=1)
    if not np.allclose(worst,c,atol=1.2e-13,rtol=2e-11):raise ValueError("Stored worst excess differs from issued marginals")
    # A last representable inward step can change the nominal interpolation by an ulp.
    if not np.allclose(p,q+u*(g-q),atol=3e-15,rtol=3e-15):raise ValueError("Nominal and realized movement disagree")
    if not np.array_equal(q[q==g],p[q==g]):raise ValueError("Changed neutral bank output")
    if arm=="uniform" and not np.allclose(u,ALLOWANCE,atol=1e-15,rtol=0):raise ValueError("Incorrect uniform weight")
    if arm=="casewise":
        projected=np.clip(g,q*(1-ALLOWANCE),q+(1-q)*ALLOWANCE)
        if not np.allclose(projected,p,atol=3e-15,rtol=3e-15):raise ValueError("Incorrect casewise projection")
    if arm in ("hourly_common","subset_common") and not np.all(u==u[0]):raise ValueError("Non-common issued weight")
    k=max(1,len(p)//10);top=math.fsum(np.sort(worst)[-k:])
    if arm=="subset_common":
        if top>k*EPSILON+2e-12:raise ValueError("Exceeded subset cap")
    elif np.max(worst)>EPSILON+2e-12:raise ValueError("Exceeded hourly cap")
    return costs


def subset_metrics(mask,y,delta,worst,sorted_worst,k,arm):
    qty=int(mask.sum());known=mask&(y>=0);unknown=mask&~known
    take=np.flatnonzero(known);valid=len(take)
    realized=math.fsum(delta[take,y[known]])
    lo=realized+math.fsum(delta[unknown].min(axis=1));hi=realized+math.fsum(worst[unknown])
    worst_total=math.fsum(worst[mask]);size_only=math.fsum(sorted_worst[:qty])
    eps=qty*EPSILON;theorem=bool(qty) and (arm!="subset_common" or qty>=k)
    if theorem and size_only>eps+max(1.,qty)*2e-13:raise ValueError("Advertised same-set guarantee failed")
    return dict(n=qty,valid=valid,missing=qty-valid,busy=int((mask&(y==1)).sum()),quiet=int((mask&(y==0)).sum()),
                realized_excess_nats=realized if valid else None,observed_additive_excess_nats=realized,
                compatible_min_excess_nats=lo,compatible_max_excess_nats=hi,
                all_labels_worst_nats=worst_total,all_labels_worst_nats_per_member=worst_total/qty if qty else None,
                size_only_max_nats=size_only,e_times_n_nats=eps,nonempty_below_K=bool(0<qty<k),point_or_size_theorem_applies=theorem,
                exact_bound_within_e_times_n=bool(worst_total<=eps+2e-12) if qty else None)


def exposure(mask,y,q,g,p,d,growth,prices,u):
    known=mask&(y>=0);idx=np.flatnonzero(known);n=int(mask.sum())
    same=(q==g);full=(p==g)&~same;none=(p==q)&~same;part=~(full|none|same);changed=mask&~same
    pull=np.divide(p-q,g-q,out=np.zeros_like(p),where=~same)
    gd=math.fsum(growth[idx,y[known]]);pd=math.fsum(d[idx,y[known]])
    return dict(n=n,known=len(idx),q_equals_g=int((mask&same).sum()),growth_disagrees=int(changed.sum()),fully_retained=int((mask&full).sum()),
                partially_retained=int((mask&part).sum()),no_retained_move=int((mask&none).sum()),realized_fraction_sum=math.fsum(pull[changed]),
                nominal_weight_sum=math.fsum(u[mask]),absolute_candidate_movement=math.fsum(abs(g[mask]-q[mask])),
                absolute_issued_movement=math.fsum(abs(p[mask]-q[mask])),all_label_max_raw_growth_harm=math.fsum(np.max(growth[mask],axis=1)),
                all_label_max_issued_harm=math.fsum(prices[mask]),all_label_max_raw_growth_gain=-math.fsum(np.min(growth[mask],axis=1)),
                growth_gain_over_bank_nats=-gd if len(idx) else None,issued_gain_over_bank_nats=-pd if len(idx) else None,
                issued_gain_over_growth_nats=gd-pd if len(idx) else None)


def issue_budget(site,c,block,month,stamps,y,audit,q,g,predictions,weights,archive_costs,plans,field):
    n=len(y);kp=max(1,n//10);ks=n//10;rows=[];exp=[];review=[];raw=excess(q,g)
    ids=[hashlib.sha256(f"BGT-R15-allocation-v1|{t}|{field}".encode()).digest() for t in stamps]
    base_masks={"all_intended":np.ones(n,bool),"all_known":y>=0,"audit_intended":audit,"audit_valid":audit&(y>=0),"audit_busy":audit&(y==1),
                "audit_quiet":audit&(y==0),"all_busy":y==1,"all_quiet":y==0,"non_audit_valid":~audit&(y>=0)}
    sets=dict(base_masks)
    for (arm,design),sl in plans.items():
        mask=np.zeros(n,bool)
        for i,_,_ in sl:mask[i]=True
        if int(mask.sum())!=ks:raise ValueError("Bad physical selection budget")
        sets[f"schedule/{design}/{arm}"]=mask
    comparisons=[("casewise","uniform"),("subset_common","hourly_common"),*((arm,"bank") for arm in predictions)]
    for a,b in comparisons:
        for design in ("a","exclusive"):
            x=sets[f"schedule/{design}/{a}"];z=sets[f"schedule/{design}/{b}"]
            for label,subset in (("union",x|z),("shared",x&z),("first_only",x&~z),("second_only",z&~x)):
                sets[f"{label}/{design}/{a}_vs_{b}"]=subset
    for arm,p in predictions.items():
        delta=check_arm(arm,q,g,p,weights[arm],archive_costs[arm]);prices=np.max(delta,axis=1)
        order=sorted(range(n),key=lambda j:(-prices[j],ids[j],stamps[j],field))
        ordered=prices[order];top=order[:kp];top_mask=np.zeros(n,bool);top_mask[top]=True
        head=dict(site=site,clock=c,block=block,month=month,arm=arm,intended_hours=n,K_protection=kp,K_shifts=ks)
        review.append(dict(**head,max_case_nats=float(ordered[0]),top_K_nats=math.fsum(ordered[:kp]),K_times_e_nats=kp*EPSILON,
                     top_K_rows_sha256=hashlib.sha256(np.asarray(top,dtype=">u4").tobytes()).hexdigest(),
                     max_reported_cost_discrepancy=float(np.max(abs(prices-archive_costs[arm])))))
        for kind,mask in {**sets,"top_K_worst_emitted":top_mask}.items():
            rows.append(dict(**head,subset=kind,**subset_metrics(mask,y,delta,prices,ordered,kp,arm)))
        for kind,mask in base_masks.items():
            exp.append(dict(**head,subset=kind,**exposure(mask,y,q,g,p,delta,raw,prices,weights[arm])))
        for kind,mask in (("all_disagreement",(q!=g)),("audit_disagreement",audit&(q!=g)),("audit_valid_disagreement",audit&(y>=0)&(q!=g))):
            exp.append(dict(**head,subset=kind,**exposure(mask,y,q,g,p,delta,raw,prices,weights[arm])))
    return rows,exp,review
