"""Find exact breakpoints of the original Thomas Street monthly allocations."""
from collections import defaultdict
import csv
from fractions import Fraction
from hashlib import file_digest, sha256
import gzip
from itertools import combinations, groupby, product
import json
import math
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
R17=HERE.parent.parent/'round_17'
OLD=R17/'evaluation'
PROTECTED=R17/'checks/protected_mix.json'
CLOCKS=('delayed','prompt')
DIRECTIONS=('northbound','southbound')
ZERO,ONE=Fraction(0),Fraction(1)


def digest(path):
    with path.open('rb') as f:return file_digest(f,'sha256').hexdigest()


def encoded(f):
    if f is None:return None
    return {'numerator':f.numerator,'denominator':f.denominator,'approximate':float(f)}


def ordered(scores,keys,k,slopes=None):
    # Taking the first occurrence of each hour in a global ordering reproduces
    # the one-direction-per-hour maximum, including all deterministic ties.
    if not k:return ()
    assert 0<k<=len(scores)//2 and len(scores)==len(keys)
    if slopes is None:
        order=sorted(range(len(keys)),key=lambda i:(-scores[i],keys[i]))
    else:
        order=sorted(range(len(keys)),key=lambda i:(-scores[i],-slopes[i],keys[i]))
    seen=set();selected=[]
    for i in order:
        if i//2 not in seen:
            selected.append(i);seen.add(i//2)
            if len(selected)==k:break
    return tuple(selected)


class Lines:
    def __init__(self,r,p,keys,k):
        self.keys=keys;self.k=k
        # All archived floats are dyadic. This common scale makes every crossing exact.
        all_f=[float(x).as_integer_ratio() for x in (*r,*p)]
        denom=max(b for _,b in all_f)
        nums=[a*(denom//b) for a,b in all_f]
        self.r=nums[:len(r)];self.p=nums[len(r):]
        self.v=[b-a for a,b in zip(self.r,self.p,strict=True)]
        self.fixed=self.plan(ZERO)

    def at(self,x):
        return [a*x.denominator+b*x.numerator for a,b in zip(self.r,self.v,strict=True)]

    def plan(self,x,right=False):
        return ordered(self.at(x),self.keys,self.k,self.v if right else None)

    def crossing(self):
        chosen=self.fixed;hours={i//2 for i in chosen}
        unchosen=tuple(j for j in range(len(self.r)) if j//2 not in hours)
        limit=None;binding=[];persistent=0;count=0
        for i in chosen:
            # The opposite direction of another selected hour cannot replace i feasibly.
            for j in (*unchosen,i^1):
                count+=1
                dr=self.r[i]-self.r[j];dv=self.v[j]-self.v[i]
                assert dr>=0
                if dv<=0:
                    persistent+=int(dr==0 and dv==0)
                    continue
                if limit is None or dr*limit.denominator<limit.numerator*dv:
                    limit=Fraction(dr,dv);binding=[(i,j)]
                elif dr*limit.denominator==limit.numerator*dv:binding.append((i,j))
        return limit,binding,persistent,count


def feasible(n,k):
    return [tuple(2*h+d for h,d in zip(hours,dirs)) for hours in combinations(range(n),k) for dirs in product(range(2),repeat=k)]


def fixture():
    # Cases cover a crossing at zero, positive ties going either way at the
    # boundary, an exactly identical pair of lines, and a crossing after one.
    designs=[
      ([.5,.25,.5,.125,.125,.25],[.5,.25,.75,.125,.125,.25]),
      ([.75,.125,.5,.25,.25,.125],[.25,.125,.5,.25,.25,.125]),
      ([.75,.125,.5,.25,.25,.125],[.625,.125,.5,.25,.3125,.125]),
      ([.5,.5,.5,.5,.25,.25],[.5,.5,.5,.5,.25,.25]),
      ([.75,.5,.625,.25,.5,.375],[.25,.875,.375,.5,.625,.125])]
    totals=dict(grids=0,feasible_schedules=0,test_parameters=0)
    boundary_cases=set()
    for r,p in designs:
        for keys in (list(range(6)),list(reversed(range(6)))):
            for k in range(4):
                lines=Lines(r,p,keys,k);limit,bind,_,_=lines.crossing()
                plans=feasible(3,k)
                line=lambda z:(sum(lines.r[i] for i in z),sum(lines.v[i] for i in z))
                a,b=line(lines.fixed)
                crossings=[Fraction(a-c,d-b) for c,d in map(line,plans) if d>b]
                assert limit==min(crossings,default=None)
                totals['grids']+=1;totals['feasible_schedules']+=len(plans)
                points={ZERO,ONE,Fraction(3,10),Fraction(1,2)}
                if limit is not None and limit<=1:
                    points.add(limit);points.add(limit/2)
                    if limit<1:points.add((1+limit)/2)
                    boundary_cases.add(('zero' if limit==0 else 'positive',set(lines.plan(limit))==set(lines.fixed)))
                    assert bind
                for x in points:
                    a=lines.at(x);f=sum(a[i] for i in lines.fixed)
                    best=max(sum(a[i] for i in plan) for plan in plans)
                    assert sum(a[i] for i in lines.plan(x))==best
                    assert (f==best)==(limit is None or x<=limit)
                    totals['test_parameters']+=1
    assert ('zero',True) in boundary_cases and ('positive',False) in boundary_cases and ('positive',True) in boundary_cases
    # The same missing label must cancel when both schedules selected that row.
    y=[None,0,None,None,None,None];a=(0,2,4);b=(1,2,5)
    c=compare(a,b,y,[.5]*6);possible=[]
    for tail in product((0,1),repeat=5):
        zz=iter(tail);yy=[next(zz) if q is None else q for q in y]
        possible.append(sum(yy[i] for i in a)-sum(yy[i] for i in b))
    assert c['shared']['unknown']==1
    assert (c['lower_hits'],c['upper_hits'])==(min(possible),max(possible))
    return {**totals,'missing_label_completions':len(possible),'ties_at_boundary':sorted(boundary_cases)}


def compare(a,b,y,prob):
    a=set(a);b=set(b);shared=a&b;left=a-b;right=b-a
    def component(ix):
        return dict(shifts=len(ix),known=sum(y[i] is not None for i in ix),unknown=sum(y[i] is None for i in ix),
                    hits=sum(y[i]==1 for i in ix),forecast_hits=math.fsum(float(prob[i]) for i in ix))
    groups={g:component(ix) for g,ix in (('shared',shared),('first_only',left),('second_only',right))}
    gain=groups['first_only']['hits']-groups['second_only']['hits']
    return {**groups,'known_hit_gain':gain,'lower_hits':gain-groups['second_only']['unknown'],
            'upper_hits':gain+groups['first_only']['unknown'],
            'forecast_hit_gain':groups['first_only']['forecast_hits']-groups['second_only']['forecast_hits']}


def summary(a,probs,y):
    return dict(shifts=len(a),known=sum(y[i] is not None for i in a),unknown=sum(y[i] is None for i in a),
                known_hits=sum(y[i]==1 for i in a),northbound=sum(i%2==0 for i in a),southbound=sum(i%2==1 for i in a),
                lower_hits=sum(y[i]==1 for i in a),upper_hits=sum(y[i]!=0 for i in a),
                **{'expected_under_'+key:math.fsum(float(p[i]) for i in a) for key,p in probs.items()})


def split_comparison(a,b,y,prob):
    return {'overall':compare(a,b,y,prob),**{name:compare([i for i in a if i%2==j],[i for i in b if i%2==j],y,prob)
                                            for j,name in enumerate(DIRECTIONS)}}


def original_schedules():
    schedules=defaultdict(list)
    with gzip.open(OLD/'schedule.csv.gz','rt',newline='') as f:
        for r in csv.DictReader(f):
            if r['arm'] in ('fixed_fit','fit8'):
                a=schedules[r['clock'],r['month'],r['arm']]
                assert int(r['rank'])==len(a)+1
                a.append((r['timestamp'],r['direction'],r['tie_sha256']))
    return schedules


def issue(rows,clock,month,original,protected):
    coords=[(x['timestamp'],x['direction']) for x in rows]
    assert len(rows)%2==0 and [d for _,d in coords]==list(DIRECTIONS)*(len(rows)//2)
    assert [s for s,d in coords[::2]]==[s for s,d in coords[1::2]] and len(set(coords))==len(rows)
    keys=[(sha256(('BGT-R15-allocation-v1|'+s+'|'+d.removesuffix('bound')).encode()).digest(),s,d) for s,d in coords]
    r=np.array([float(x['p_fixed_fit']) for x in rows]);p=np.array([float(x['p_fit8']) for x in rows])
    assert np.all((r>0)&(r<1)&(p>0)&(p<1))
    budget=len(coords)//20;lines=Lines(r,p,keys,budget);s=lines.fixed;t=lines.plan(ONE)
    for arm,sel in (('fixed_fit',s),('fit8',t)):
        assert [(*coords[i],keys[i][0].hex()) for i in sel]==original[clock,month,arm],(clock,month,arm)
    limit,bind,persistent,comparisons=lines.crossing()
    at_boundary=None
    if limit is not None and limit<=1:
        at_boundary=len(set(s)&set(lines.plan(limit)))
        z=lines.at(limit)
        assert sum(z[i] for i in s)==sum(z[i] for i in lines.plan(limit))
    right=lines.plan(limit,right=True) if limit is not None and limit<1 else None
    if right is not None:assert set(right)!=set(s)
    prob={'reference':r,'proposal':p};plans={'reference':s,'proposal':t}
    state=None
    if protected is not None:
        assert protected['month']==month and all(int(x['block'])==protected['block'] for x in rows)
        lam=float.fromhex(protected['lambda_hex']);assert lam==protected['lambda'] and 0<=lam<=1
        x=Fraction.from_float(lam);ideal=lines.plan(x)
        mix=np.add(r,np.multiply(np.float64(lam),np.subtract(p,r)))
        assert sha256(mix.astype('>f8').tobytes()).hexdigest()==protected['probability_digest']
        actual=ordered(mix,keys,budget);prob['protected']=mix;plans['protected']=actual
        val=lines.at(x)
        fixed_opt=sum(val[i] for i in s)==sum(val[i] for i in ideal)
        assert fixed_opt==(limit is None or x<=limit)
        state=dict(lambda_hex=lam.hex(),exposure=lam,fixed_is_exactly_optimal=fixed_opt,
                   at_first_binding=limit==x,shared_with_reference_exact=len(set(ideal)&set(s)),
                   shared_with_reference_issued=len(set(actual)&set(s)),shared_between_exact_and_issued=len(set(actual)&set(ideal)),
                   rounding_changed_ranked_schedule=actual!=ideal,rounding_changed_selection=set(actual)!=set(ideal),
                   exact_plan_optimal_under_issued=sum(Fraction.from_float(mix[i]) for i in ideal)==sum(Fraction.from_float(mix[i]) for i in actual))
    y=[int(row['y']) if row['y']!='' else None for row in rows]
    assert all(n in (0,1,None) for n in y)
    # Keep every binding pair using panel row indices; labels were unavailable to all ranking functions.
    all_bind=defaultdict(list)
    for i,j in bind:all_bind[i].append(j)
    index_to_coordinate={i:coords[i] for i in set(all_bind).union(j for _,j in bind)}
    changes={name:split_comparison(sel,s,y,prob[name]) for name,sel in plans.items() if name!='reference'}
    if protected is not None:changes['protected_vs_proposal']=split_comparison(actual,t,y,mix)
    return dict(clock=clock,month=month,hours=len(coords)//2,budget=budget,
                comparisons= comparisons,limiting_lambda=encoded(limit),fixed_optimal_through=encoded(min(limit,ONE) if limit is not None else ONE),
                persistent_tie_comparisons=persistent,first_binding_pairs=len(bind),shared_at_breakpoint=at_boundary,
                shared_just_right_of_breakpoint=len(set(s)&set(right)) if right is not None else None,
                first_binding_by_selected_row=all_bind,binding_row_coordinates=index_to_coordinate,
                protected=state,plans={name:summary(sel,prob,y) for name,sel in plans.items()},
                differences=changes,
                selected={name:list(sel) for name,sel in plans.items()})


def combine(items):
    # Every leaf in the plan / comparison summaries is additive over disjoint monthly rows.
    first=items[0]
    if isinstance(first,dict):return {k:combine([a[k] for a in items]) for k in first}
    return sum(items) if isinstance(first,int) else math.fsum(items)


def main():
    fx=fixture();orig=original_schedules()
    official=json.loads((OLD/'results.json').read_text())
    hashes={s:digest(OLD/s) for s in ('panels.csv.gz','schedule.csv.gz','results.json')}
    assert official['source_panel_sha256']==hashes['panels.csv.gz']
    assert official['schedule.csv.gz']['sha256']==hashes['schedule.csv.gz']
    protected=None
    if PROTECTED.is_file():
        protected=json.loads(PROTECTED.read_text());hashes['protected_mix.json']=digest(PROTECTED)
        assert protected['inputs']['panels.csv.gz']==hashes['panels.csv.gz'] and protected['budget']==74.4
    with gzip.open(OLD/'panels.csv.gz','rt',newline='') as f:
        rr=(r for r in csv.DictReader(f) if r['phase']=='scored')
        months=[]
        for (clock,month),group in groupby(rr,key=lambda r:(r['clock'],r['month'])):
            spec=None if protected is None else next(x for x in protected['clocks'][clock]['months'] if x['month']==month)
            months.append(issue(list(group),clock,month,orig,spec))
    assert len(months)==len({(r['clock'],r['month']) for r in months})==48
    totals={}
    for clock in CLOCKS:
        mm=[m for m in months if m['clock']==clock]
        totals[clock]=dict(plans=combine([m['plans'] for m in mm]),differences=combine([m['differences'] for m in mm]),
            break_at_zero=sum(m['limiting_lambda'] is not None and m['limiting_lambda']['numerator']==0 for m in mm),
            full_interval=sum(m['fixed_optimal_through']['approximate']==1 for m in mm),
            positive_interior=sum(0<m['fixed_optimal_through']['approximate']<1 for m in mm),
            endpoints_ranked_and_matched=2*len(mm))
        if protected is not None:
            totals[clock]['protected_months_with_optimal_reference']=sum(m['protected']['fixed_is_exactly_optimal'] for m in mm)
            totals[clock]['protected_months_changing_selected_set']=sum(m['protected']['shared_with_reference_issued']<m['budget'] for m in mm)
            totals[clock]['rounding_changed_selected_set_months']=sum(m['protected']['rounding_changed_selection'] for m in mm)
    out=dict(stage='protected' if protected is not None else 'endpoints',protocol_sha256=digest(HERE/'shift_breakpoints.md'),checker_sha256=digest(Path(__file__)),inputs=hashes,fixture=fx,clocks=totals,months=months)
    path=HERE/'shift_breakpoint_replay.json'
    path.write_text(json.dumps(out,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
    print(out['stage'],digest(path),fx)
    for c,d in totals.items():
        print(c,{k:v for k,v in d.items() if k not in ('plans','differences')},d['differences'])


if __name__=='__main__':main()
