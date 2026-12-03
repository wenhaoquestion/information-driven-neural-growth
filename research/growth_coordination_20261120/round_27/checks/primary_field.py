"""Check frozen R27 field panels, with an independent tangent certificate; no optimization or model fits."""
from collections import Counter, defaultdict
from decimal import Decimal as D, localcontext, ROUND_CEILING, ROUND_FLOOR
from fractions import Fraction
from functools import lru_cache
import gzip
from hashlib import sha256
import importlib.util
from itertools import groupby
import json
from math import fsum, prod
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent/"evaluation"
BASE = HERE.parents[1]
spec = importlib.util.spec_from_file_location("r26_field_check", BASE/"round_26/checks/primary_field.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
old = prior.old
ARMS = ("allocator","menu")+prior.ARMS
KEYS = ("scenario","clock","phase","block","month","issue_time","timestamp","cell")


def read(p):
    return json.loads(p.read_bytes())


@lru_cache(maxsize=32768)
def log_bracket(ratio):
    if ratio==1: return Fraction(0),Fraction(0)
    with localcontext() as ctx:
        ctx.prec=60
        ctx.rounding=ROUND_FLOOR
        lo=(D(ratio.numerator)/D(ratio.denominator)).ln().next_minus()
        ctx.rounding=ROUND_CEILING
        hi=(D(ratio.numerator)/D(ratio.denominator)).ln().next_plus()
        return Fraction(lo),Fraction(hi)


@lru_cache(maxsize=32768)
def point(q,g,p):
    q,g,p=map(Fraction,(q,g,p))
    assert 0<min(q,g,p)<=max(q,g,p)<1 and min(q,g)<=p<=max(q,g)
    a,b,z=(1-q,1-g,1-p) if g>=q else (q,g,p)
    return a/z,(z-b)/(1-z)


def issue_bound(q,g,p,reported_cost):
    # Supporting tangent over c>=0, dropping individual upper caps. Algebra outside logarithms is exact.
    k=max(1,len(q)//10)
    rvs=[point(float(x),float(y),float(z)) for x,y,z in zip(q,g,p)]
    ratios,vs=zip(*rvs);ordered=sorted(ratios,reverse=True)[:k]
    assert prod(ordered)<=Fraction(21,20)**k
    assert np.max(abs(np.asarray([float(log_bracket(r)[0]) for r in ratios])-reported_cost))<2e-12
    reduced=Counter(rvs)
    linear=sum(n*v*log_bracket(r)[0] for (r,v),n in reduced.items())
    sumv=sum(n*v for (_,v),n in reduced.items())
    el,eh=log_bracket(Fraction(21,20));gap=eh*max(sumv,k*max(vs))-linear
    assert gap>=0
    top=sum(log_bracket(r)[0] for r in ordered)
    return dict(tangent_gap_upper_nats=float(np.nextafter(float(gap),np.inf)) if gap else 0.,exact_topK_product_feasible=True,topK_cost=float(top),
                topK_slack=float(el*k-top),largest_cost=float(log_bracket(ordered[0])[0]),
                total_cost=float(sum(n*log_bracket(r)[0] for (r,_),n in reduced.items())))


@lru_cache(maxsize=65536)
def pair_terms(a,b):
    """Candidate a vs comparator b signed gains for realized states 0 and 1."""
    if a==b:return D(0),D(0)
    with localcontext() as ctx:
        ctx.prec=60
        x,y=D.from_float(a),D.from_float(b)
        return ((1-x)/(1-y)).ln(),(x/y).ln()


def expected_gain(a,b,g):
    with localcontext() as ctx:
        ctx.prec=60
        terms=[]
        for (x,y,t),n in Counter(zip(a,b,g)).items():
            z,o=pair_terms(float(x),float(y));t=D.from_float(float(t))
            terms.append(n*((1-t)*z+t*o))
        return sum(terms,D(0))


def menu_valuation(casewise,subset,g):
    lo=hi=Fraction(0)
    for (p,b,t),n in Counter(zip(casewise,subset,g)).items():
        if p==b:continue
        p,b,t=map(Fraction,(float(p),float(b),float(t)))
        for ratio,weight in (((1-p)/(1-b),1-t),(p/b,t)):
            a,z=log_bracket(ratio)
            lo+=n*weight*a;hi+=n*weight*z
    assert lo>0 or hi<0 or lo==hi==0, (float(lo),float(hi))
    return ("subset_common" if hi<0 else "casewise"), float((lo+hi)/2)


def gain(p,b):
    vals=[pair_terms(float(x),float(z)) for x,z in zip(p,b)]
    return np.asarray(vals,float)


def contrasts(y,held,V):
    """For each missing hour all policies share the same physical outcome."""
    selected=held&(y>=0);miss=held&(y<0)
    ordinary=[held&(y==j) for j in (0,1)]
    sums=[fsum(V[sel,j]) for j,sel in enumerate(ordinary)]
    total=fsum(sums)
    return dict(valid=int(selected.sum()),unknown=int(miss.sum()),quiet=int(ordinary[0].sum()),busy=int(ordinary[1].sum()),
                gain=total if selected.any() else None,quiet_gain=sums[0] if ordinary[0].any() else None,
                busy_gain=sums[1] if ordinary[1].any() else None,bounds=[total+fsum(V[miss].min(axis=1)),total+fsum(V[miss].max(axis=1))],
                class_bounds={s:[sums[j]+fsum(np.minimum(0,V[miss,j])),sums[j]+fsum(np.maximum(0,V[miss,j]))] for j,s in enumerate(("quiet","busy"))})


def tipping(stamps,y,held,allocator,menu,old_affected):
    missing=held&(y<0)
    with localcontext() as ctx:
        ctx.prec=60
        base=D(0);change={}
        for i in np.flatnonzero(held):
            z,o=pair_terms(float(allocator[i]),float(menu[i]))
            base+=o if y[i]==1 else z
            if missing[i]:change[i]=o-z
        assert all(not change[i] for i in np.flatnonzero(missing&~old_affected))
        subsets={"all_missing":missing,"R26_affected_other_missing_fixed_quiet":missing&old_affected,
                 "complement_other_missing_fixed_quiet":missing&~old_affected}
        out={}
        for name,sel in subsets.items():
            order=sorted(np.flatnonzero(sel),key=change.__getitem__)
            low=[base];high=[base]
            for i,j in zip(order,reversed(order)):
                low.append(low[-1]+change[i]);high.append(high[-1]+change[j])
            def first(cond):
                return next((i for i,x in enumerate(cond) if x),None)
            nlo=first(x<0 for x in low);nhi=first(x>0 for x in high)
            out[name]=dict(n=len(order),nonconstant_directional_increments=sum(change[i]!=0 for i in order),all_quiet_full_gain=float(base),
                minimum_allows_negative=nlo,minimum_allows_positive=nhi,minimum_forces_negative=first(x<0 for x in high),
                minimum_forces_positive=first(x>0 for x in low),first_zero_endpoint=first(x==0 or y==0 for x,y in zip(low,high)),
                negative_witness=None if nlo is None else [stamps[i] for i in order[:nlo]],
                positive_witness=None if nhi is None else [stamps[i] for i in order[::-1][:nhi]],
                exact_busy_count_bounds=[[float(x),float(y)] for x,y in zip(low,high)])
        return out


def schedule(stamps,y,held,forecasts,a_field):
    months=np.array([s[:7] for s in stamps]);offset=np.arange(len(y))
    keys=[sha256(f"BGT-R15-allocation-v1|{s}|{a_field}".encode()).digest() for s in stamps]
    chosen={};assignment={}
    for i,a in enumerate(ARMS):
        S=np.zeros(len(y),bool)
        for month in sorted(set(months)):
            idx=offset[months==month]
            uu=sorted(idx,key=lambda j:(-forecasts[j,i],keys[j],stamps[j],a_field))[:len(idx)//10]
            assignment[a,month]=[stamps[j] for j in uu];S[uu]=True
        chosen[a]=S
    scores={}
    for a,S in chosen.items():
        diff=chosen["allocator"].astype(int)-S;missing=y<0
        measured=int(diff[y==1].sum())
        scores[a]=dict(quota=int(S.sum()),valid=int((S&(y>=0)).sum()),known_hits=int((S&(y==1)).sum()),
                   absolute_bounds=[int((S&(y==1)).sum()),int((S&(y!=0)).sum())],expected_hits=fsum(forecasts[S,ARMS.index(a)]),
                   overlap_with_allocator=int((S&chosen["allocator"]).sum()),allocator_minus_arm_known_hits=measured,
                   paired_bounds=[measured+int(np.minimum(0,diff[missing]).sum()),measured+int(np.maximum(0,diff[missing]).sum())])
    return scores,assignment


def primary_read(name,data):
    folder=EVAL/name;short=name.split('_')[0]
    prev=prior.EVAL/name
    native=prev/"native" if name=="broadway_2019" else old.R25/short
    original=read(native/"execution_receipt.json");transform=read(prev/"transform_receipt.json");release=read(folder/"allocation_receipt.json")
    assert original["status"]==transform["status"]==release["status"]=="passed"
    pin={k:old.sha(root/f) for k,root,f in [
        ("native_panel_sha256",native,"panels.csv.gz"),("native_commitments_sha256",native,"commitments.jsonl.gz"),
        ("prior_transform_issues_sha256",prev,"transform_issues.jsonl.gz"),("transformed_sha256",prev,"transformed.csv.gz"),
        ("native_receipt_sha256",native,"execution_receipt.json"),("prior_transform_receipt_sha256",prev,"transform_receipt.json")]}
    assert all(release[k]==v for k,v in pin.items())
    assert pin["native_panel_sha256"]==original["sha256"]["panels.csv.gz"]==transform["native_panel_sha256"]
    assert pin["transformed_sha256"]==transform["sha256"]["transformed.csv.gz"] and pin["prior_transform_issues_sha256"]==transform["sha256"]["transform_issues.jsonl.gz"]
    for k,v in release["sha256"].items():assert old.sha(folder/k)==v
    pub={(r["clock"],r["block"],r["arm"]):r for r in old.jrows(folder/"allocation_issues.jsonl.gz")}
    protected={(r["clock"],r["block"],r["arm"]):r for r in old.jrows(prev/"transform_issues.jsonl.gz")}
    native_pub={(r["kind"],r["clock"],r["block"]):r for r in old.jrows(native/"commitments.jsonl.gz")}
    assert len(pub)==192 and len(protected)==384 and len(native_pub)==192
    stamps,labels,holds,feedback,_=data
    totals=Counter();panels=defaultdict(list);issues=defaultdict(list)
    streams=[prior.groups(x) for x in (native/"panels.csv.gz",prev/"transformed.csv.gz",folder/"allocated.csv.gz")]
    for triple in zip(*streams,strict=True):
        idx=triple[0][0];assert all(r[0]==idx for r in triple)
        c,block=idx;batch=[list(r[1]) for r in triple];rows=batch[0];n=len(rows);start=totals[c];totals[c]+=n
        assert [r["timestamp"] for r in rows]==stamps[start:start+n]
        for x,y,z in zip(*batch,strict=True):
            assert all(x[k]==y[k]==z[k] for k in KEYS)
            assert x["issue_time"]==rows[0]["timestamp"] and x["phase"]==("warm" if block<24 else "scored")
        assert native_pub["release",c,block]["feedback_sha256"]==sha256(feedback[start:start+n].tobytes()).hexdigest()
        P={};joint={}
        for arm in ARMS:
            if arm in ARMS[:2]:part,commit=batch[2],pub[c,block,arm]["sha256"]
            elif arm in prior.WRAP:part,commit=batch[1],protected[c,block,arm]["sha256"]
            else:part,commit=batch[0],native_pub["issue",c,block]["sha256"][arm]
            P[arm]=prior.column(part,"m_"+arm)
            joint[arm]=np.column_stack([prior.column(part,f"p_{arm}_{s}") for s in old.STATES])
            assert prior.digest_joint(joint[arm],P[arm])==commit
        q,g=P["bank"],P["domain_direct"]
        winner,dmenu=menu_valuation(P["casewise"],P["subset_common"],g)
        a,m=(pub[c,block,k] for k in ARMS[:2]);assert a["menu_choice"]==m["menu_choice"]
        assert winner==a["menu_choice"],(name,c,block,winner,a["menu_choice"],float(dmenu))
        assert np.array_equal(P["menu"],P[winner]) and np.array_equal(joint["menu"],joint[winner])
        for arm,r in (("allocator",a),("menu",m)):
            assert r["N"]==n and r["K"]==max(1,n//10)
            p=P[arm];J=joint[arm];original_j=joint["bank"];eq=p==q
            assert np.array_equal(p[q==g],q[q==g]) and np.array_equal(J[eq],original_j[eq])
            assert np.max(abs(J.sum(axis=1)-1))<2e-12 and np.max(abs(J[:,1]+J[:,3]-p))<2e-12 and np.all(J>0)
            for state in range(4):
                expect=original_j[:,state]*(p/q if state%2 else (1-p)/(1-q))
                assert np.max(abs(J[:,state]-expect))<2e-12
        cert={arm:issue_bound(q,g,P[arm],prior.column(batch[2],"c_"+arm)) for arm in ARMS[:2]}
        for arm,r in (("allocator",a),("menu",m)):
            assert abs(cert[arm]["topK_cost"]-r["top_k_sum_c"])<3e-11
        obj=float(expected_gain(P["allocator"],P["menu"],g))
        assert abs(obj-(m["objective"]-a["objective"]))<1e-9 and obj>=-cert["allocator"]["tangent_gap_upper_nats"]-1e-16
        # Verified self-valued objective; independent of the bidirectional signed target gains.
        for arm,r in (("allocator",a),("menu",m)):
            price=fsum(-(g*np.log(P[arm])+(1-g)*np.log1p(-P[arm])))
            assert abs(price-r["objective"])<1e-9
        issues[c].append(dict(block=block,month=rows[0]["month"],warm=block<24,rows=n,K=a["K"],menu=winner,path=a["path"],
            casewise_vs_subset_valued_gain=float(dmenu),menu_minus_allocator_valued_gain=obj,gap=cert["allocator"]["tangent_gap_upper_nats"],
            native_gap=a["gap_bound"],target=a["certificate"]["gap_target"],native_tolerance_met=a["certificate"]["tolerance_met"],
            independent_bound_within_target=cert["allocator"]["tangent_gap_upper_nats"]<=a["certificate"]["gap_target"],
            fallback=a["certificate"].get("fallback_reason"),native_repair_nats=a["certificate"].get("repair_objective_cost"),
            changed=int(np.count_nonzero(P["allocator"]!=P["menu"])),materially_changed=int(np.count_nonzero(abs(P["allocator"]-P["menu"])>1e-12)), 
            exact_full_growth=int(np.count_nonzero((g!=q)&(g==P["allocator"]))),absolute_returned_p_err_max=float(np.max(abs(P["allocator"]-P["menu"]))),
            risk=cert))
        if block>=24:panels[c].append(np.column_stack([P[arm] for arm in ARMS]))
    assert totals==dict.fromkeys(old.C,len(stamps))
    return {c:np.concatenate(v) for c,v in panels.items()},issues,pin


def price(name,data,p,c,issues):
    n=len(p);stamps,ys,held=data[:3];stamps=stamps[-n:];y=ys[-n:,0];held=held[-n:]
    D0,D1=-np.log1p(-p),-np.log(p);models={};withheld=held&(y>=0);missing=held&(y<0)
    for i,arm in enumerate(ARMS):
        z=fsum(D0[held&(y==0),i]);o=fsum(D1[held&(y==1),i])
        models[arm]=dict(loss=fsum((z,o)),quiet_loss=z,busy_loss=o,absolute_bounds=[z+o+fsum(np.minimum(D0[missing,i],D1[missing,i])),z+o+fsum(np.maximum(D0[missing,i],D1[missing,i]))])
    for arm,m in models.items():m["rank"]=1+sum(other["loss"]<m["loss"] for other in models.values())
    scored={arm:contrasts(y,held,gain(p[:,0],p[:,j])) for j,arm in enumerate(ARMS)}
    B=gain(p[:,0],p[:,1]);months=np.array([s[:7] for s in stamps]);monthly={}
    old_affected=p[:,ARMS.index("uniform")]!=p[:,ARMS.index("casewise")]
    for month in sorted(set(months)):
        use=months==month
        monthly[month]=contrasts(y,held&use,B)
    effects={}
    for k,use in (("intended",np.ones(n,bool)),("audit",held),("audit_known",withheld),("audit_unknown",missing),
                  ("R26_sensitive_audit_unknown",missing&old_affected),("R26_tied_audit_unknown",missing&~old_affected)):
        delta=(p[:,0]-p[:,1])[use]
        effects[k]=dict(n=int(use.sum()),exact_changed=int(np.count_nonzero(delta)),material_changed=int(np.count_nonzero(abs(delta)>1e-12)))
    mini=tipping(stamps,y,held,p[:,0],p[:,1],old_affected) if name=="broadway_2019" else None
    sched,index=schedule(stamps,y,held,p,old.SITES[name.split('_')[0]][4])
    active=[i for i in issues if not i["warm"]]
    summary=dict(menu=Counter(s["menu"] for s in active),path=Counter(s["path"] for s in active), 
        all_intended_self_valued_menu_minus_allocator=fsum(r["menu_minus_allocator_valued_gain"] for r in active),
        max_independent_gap=max(r["gap"] for r in active),sum_independent_gaps=fsum(r["gap"] for r in active),
        max_native_gap=max(r["native_gap"] for r in active),
        independent_gap_target_passes=sum(r["independent_bound_within_target"] for r in active),
        native_gap_target_passes=sum(r["native_tolerance_met"] for r in active),fallback_reasons=Counter(r["fallback"] or "none" for r in active),
        changed_issues=sum(r["changed"]>0 for r in active))
    return dict(primary=scored["menu"],all_allocator_vs=scored,absolute=models,monthly=monthly,exposure=effects,
                tipping=mini,a_schedules=sched,original_issues=issues,issue_summary=summary),index


def official(site,doc,ranks):
    f=EVAL/site;meta=read(f/"results.json");src=f/"score_groups.json.gz"
    assert old.sha(src)==meta['artifacts'][src.name]['sha256']
    with gzip.open(src,'rt') as h:pub=json.load(h)['scenarios']['permanent']['clocks']
    def near(a,b):
        return a==b if a is None or b is None else abs(a-b)<1e-8
    for c,ours in doc.items():
        whole=pub[c]['all']
        for arm,m in ours['absolute'].items():
            their=whole['arms'][arm]['a']['withheld']
            assert near(m['loss'],their['observed_nats']) and m['rank']==their['rank'],(site,c,arm,m['rank'],their['rank'])
            for i,k in enumerate(('lower_nats','upper_nats')):assert near(m['absolute_bounds'][i],their[k])
            for role in ('quiet','busy'):assert near(m[role+'_loss'],their['by_class'][role]['nats'])
            s=ours['a_schedules'][arm];r=whole['arms'][arm]['schedules']['a']['all']
            assert (s['quota'],s['valid'],s['known_hits'],*s['absolute_bounds'])==(r['shifts'],r['valid_shifts'],r['additive_observed_hits'],r['identified_hits'],r['possible_hits'])
            if arm=='allocator':continue
            r=whole['comparisons']['allocator_vs_'+arm];a=r['a']['withheld'];o=ours['all_allocator_vs'][arm]
            assert near(o['gain'],a['observed_nats']) and near(o['bounds'][0],a['lower_nats']) and near(o['bounds'][1],a['upper_nats'])
            for role in ('quiet','busy'):
                assert near(o[role+'_gain'],a['by_class'][role]['nats'])
                for i,k in enumerate(('class_gain_lower_nats','class_gain_upper_nats')):assert near(o['class_bounds'][role][i],a['by_class'][role][k])
            rs=r['schedules']['a']
            assert (s['allocator_minus_arm_known_hits'],*s['paired_bounds'])==(rs['additive_observed_hit_gain'],rs['lower'],rs['upper'])
    counters=Counter()
    path=f/'schedules.csv.gz';assert old.sha(path)==meta['artifacts'][path.name]['sha256']
    for row in old.csvrows(path):
        if row["design"]!="a":continue
        c,a,m=row["clock"],row["arm"],row["month"];ix=counters[c,a,m]
        assert row["direction"]==old.SITES[site.split('_')[0]][4] and ranks[c][a,m][ix]==row["timestamp"] and int(row["rank"])==ix+1
        counters[c,a,m]+=1
    assert all(counters[c,a,m]==len(z) for c,v in ranks.items() for (a,m),z in v.items())
    return dict(sha256=old.sha(f/'results.json'),scores_and_ranks=48,direct_contrasts=46,A_assignments=sum(counters.values()))


def main():
    sources=prior.sources(); output={}
    for name in prior.SITES:
        folder=EVAL/name
        if not (folder/'allocation_receipt.json').exists():continue
        p,issues,inputs=primary_read(name,sources[name])
        clocks={};assign={}
        for c in old.C:
            clocks[c],assign[c]=price(name,sources[name],p[c],c,issues[c]);print(name,c,clocks[c]['primary'],clocks[c]['issue_summary'],flush=True)
        source=sources[name][-1]
        output[name]=dict(clocks=clocks,committed_inputs=inputs,allocation_receipt_sha256=old.sha(folder/'allocation_receipt.json'),
            raw_source_sha256=source['raw_sha256'],masked_local_days=source['masked_local_days'],source_score=source['score'])
        if (folder/'results.json').exists():output[name]['official']=official(name,clocks,assign)
    if not output: raise SystemExit('Waiting for original round-27 field allocation receipts')
    output['code_sha256']=old.sha(Path(__file__))
    (HERE/'primary_field.json').write_text(json.dumps(output,separators=(',',':'),allow_nan=False)+'\n')


if __name__=='__main__':main()
