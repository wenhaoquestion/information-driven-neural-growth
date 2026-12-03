"""Prospective valuation, same-timestamp budgets and attainable missing-label completions."""
from collections import Counter
from decimal import Decimal, localcontext
from functools import lru_cache
import hashlib
import math
import numpy as np

NEW=("allocator","menu")
EPS=math.log1p(.05)


def excess(q,p):
    """Actual loss(p)-loss(q) for each binary label, with stable differences."""
    d=p-q
    z=np.log1p(-q)-np.log1p(-p);o=np.log(q)-np.log(p)
    ix=np.abs(d)<=.5*(1-p);z[ix]=np.log1p(d[ix]/(1-p[ix]))
    ix=np.abs(d)<=.5*p;o[ix]=np.log1p(-d[ix]/p[ix])
    return np.column_stack((z,o))


def prices(q,p):
    d=excess(q,p);return d,np.max(d,axis=1)


def prefix(values):
    acc=0.;comp=0.;out=[0.]
    for value in values:
        x=float(value);s=acc+x
        comp+=(acc-s)+x if abs(acc)>=abs(x) else (x-s)+acc
        acc=s;out.append(acc+comp)
    return np.array(out)


def expected(d,g,mask=None):
    row=(1-g)*d[:,0]+g*d[:,1]
    return math.fsum(row if mask is None else row[mask])


@lru_cache(maxsize=8192)
def precise_term(g,first,second):
    if first==second:return Decimal(0)
    with localcontext() as ctx:
        ctx.prec=75
        z,x,y=map(Decimal.from_float,(float(g),float(first),float(second)))
        return (1-z)*(((1-x)/(1-y)).ln())+z*((x/y).ln())


def precise_gain(g,first,second):
    with localcontext() as ctx:
        ctx.prec=75
        counts=Counter(zip(g,first,second))
        return sum((count*precise_term(*k) for k,count in counts.items()),Decimal(0))


def valuation(head,q,g,m):
    alloc=m["allocator"];out=[]
    for name,p in m.items():
        d=excess(alloc,p);raw=-np.log1p(-p)*(1-g)-np.log(p)*g
        out.append(dict(**head,arm=name,n=len(g),candidate_valued_nats=math.fsum(raw),
                    candidate_valued_gain_of_allocator_nats=expected(d,g),candidate_valued_gain_vs_bank_nats=-expected(excess(q,p),g),
                    exact_allocator_disagreements=int((alloc!=p).sum()),material_allocator_disagreements=int((abs(alloc-p)>1e-12).sum())))
    return out


def classifications(arm):
    return {"common_subset":"subset_common","casewise":"casewise","subset_common":"subset_common"}[arm]


def action_sets(plans,n):
    masks={}
    for (arm,design),selection in plans.items():
        x=np.zeros(n,bool);x[[j for j,_,_ in selection]]=True
        if x.sum()!=n//10:raise ValueError("Incorrect decision quota")
        masks[f"schedule/{design}/{arm}"]=x
    for a,b in (("allocator","menu"),("allocator","bank"),("menu","bank")):
        for design in ("a","exclusive"):
            x=masks[f"schedule/{design}/{a}"];v=masks[f"schedule/{design}/{b}"]
            for tag,sub in (("union",x|v),("intersection",x&v),("first_only",x&~v),("second_only",v&~x)):
                masks[f"{tag}/{design}/{a}_vs_{b}"]=sub
    return masks


def cohorts(q,g,y,audit):
    known=y>=0;mov=q!=g;all_=np.ones(len(y),bool)
    return {"all_intended":all_,"all_known":known,"all_missing":~known,"all_busy":y==1,"all_quiet":y==0,
            "audit_intended":audit,"audit_valid":audit&known,"audit_missing":audit&~known,"audit_busy":audit&(y==1),"audit_quiet":audit&(y==0),
            "non_audit_valid":~audit&known,"all_moved":mov,"all_unchanged":~mov,"audit_moved":audit&mov,"audit_moved_known":audit&mov&known,
            "audit_moved_missing":audit&mov&~known,"audit_unchanged_known":audit&~mov&known,"audit_unchanged_missing":audit&~mov&~known}


def risk_rows(head,timestamps,field,q,g,m,archive_c,y,audit,plans,subset_metrics):
    n=len(q);k=max(1,n//10)
    masks=cohorts(q,g,y,audit);schedules=action_sets(plans,n);sets={**masks,**schedules}
    keys=[hashlib.sha256(f"BGT-R15-allocation-v1|{t}|{field}".encode()).digest() for t in timestamps]
    budgets=[];envelopes=[];exposures=[]
    dm=excess(m["allocator"],m["menu"]);ch=m["allocator"]!=m["menu"]
    for name,p in ((a,m[a]) for a in NEW):
        d,c=prices(q,p)
        if not np.allclose(c,archive_c[name],atol=1.2e-13,rtol=2e-11):raise ValueError("Archived and reconstructed charges differ")
        if not ((np.minimum(q,g)<=p)&(p<=np.maximum(q,g))).all():raise ValueError("Off correction segment")
        ix=sorted(range(n),key=lambda j:(-c[j],keys[j],timestamps[j],field));desc=c[ix];high=prefix(desc);low=prefix(desc[::-1])
        if high[k]>k*EPS+2e-12:raise ValueError("Top-K allowance exceeded")
        tag=dict(**head,arm=name,N=n,K_protection=k,K_shifts=n//10)
        for j in range(n+1):
            envelopes.append(dict(**tag,m=j,smallest_fixed_set_worst_nats=low[j],largest_fixed_set_worst_nats=high[j],
                worst_mean=high[j]/j if j else None,allowance_nats=j*EPS,guarantee_from_size=bool(j>=k)))
        top=np.zeros(n,bool);top[ix[:k]]=True
        for kind,sub in {**sets,"top_K_worst_emitted":top}.items():
            quantities=subset_metrics(sub,y,d,c,desc,k,"subset_common")
            budgets.append(dict(**tag,subset=kind,**quantities))
        raw=excess(q,g)
        for kind,sub in masks.items():
            known=sub&(y>=0);ix=np.flatnonzero(known);nvalid=len(ix);mov=sub&(q!=g)
            raw_gain=-math.fsum(raw[ix,y[known]]) if nvalid else None
            own_gain=-math.fsum(d[ix,y[known]]) if nvalid else None
            signed=math.fsum(dm[ix,y[known]]) if nvalid else None
            bad=sub&(y<0);source_amount=signed or 0.
            exposures.append(dict(**tag,subset=kind,n=int(sub.sum()),known=nvalid,busy=int((sub&(y==1)).sum()),quiet=int((sub&(y==0)).sum()),
                q_equals_g=int((sub&(q==g)).sum()),growth_up=int((sub&(g>q)).sum()),growth_down=int((sub&(g<q)).sum()),
                full_growth=int((mov&(g==p)).sum()),partial_growth=int((mov&(g!=p)&(q!=p)).sum()),zero_growth=int((mov&(p==q)).sum()),
                allocator_menu_changed=int((sub&ch).sum()),allocator_menu_materially_changed=int((sub&(abs(m["allocator"]-m["menu"])>1e-12)).sum()),
                raw_gain_vs_bank_nats=raw_gain,issued_gain_vs_bank_nats=own_gain,primary_measured_gain_nats=signed,
                primary_additive_gain_nats=source_amount,primary_full_lower_nats=source_amount+math.fsum(dm[bad].min(axis=1)),
                primary_full_upper_nats=source_amount+math.fsum(dm[bad].max(axis=1)),own_worst_excess_nats=math.fsum(c[sub]),
                raw_worst_excess_nats=math.fsum(raw[sub].max(axis=1)),candidate_valued_gain_vs_bank_nats=-expected(d,g,sub)))
    return budgets,envelopes,exposures


def cardinality_rows(clock,site,y,audit,q,g,allocator,menu):
    d=excess(allocator,menu);known=audit&(y>=0);unknown=audit&(y<0)
    measured=math.fsum(d[np.flatnonzero(known),y[known]])
    baseline=math.fsum([measured, *d[unknown,0]])
    kinds={"all_missing_audit":unknown}
    if site=="broadway_2019":kinds["original_moved_missing_audit"]=unknown&(q!=g)
    rows=[]
    for name,mask in kinds.items():
        increments=np.sort(d[mask,1]-d[mask,0]);base_count=int(unknown.sum()-mask.sum())
        lo=prefix(increments);hi=prefix(increments[::-1])
        for j in range(len(increments)+1):
            rows.append(dict(clock=clock,subset=name,unknown_in_stratum=len(increments),other_unknown_fixed_quiet=base_count,
                exactly_busy=j,full_audit_gain_lower_nats=math.fsum((baseline,lo[j])),full_audit_gain_upper_nats=math.fsum((baseline,hi[j])),
                measured_nats=measured if known.any() else None,all_unknown_quiet_gain_nats=baseline,
                delta_changed_unknown=int((mask&(allocator!=menu)).sum())))
    return rows
