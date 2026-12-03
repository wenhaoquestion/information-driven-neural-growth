"""Verify the registered schedule breakpoints on the original January–August 2026 issues."""
from collections import defaultdict
import csv
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import groupby
import json
import math
from pathlib import Path

from shift_breakpoint_replay import (CLOCKS,DIRECTIONS,ONE,ZERO,Lines,combine,digest,
                                    encoded,fixture,ordered,split_comparison,summary)

HERE=Path(__file__).resolve().parent
PUBLIC=HERE.parent/'evaluation'
ARMS=('reference','proposal','protect05')
MONTHS=tuple(f'2026-{i:02}' for i in range(1,9))


def official_plans():
    plans=defaultdict(list)
    with gzip.open(PUBLIC/'schedule.csv.gz','rt',newline='') as f:
        for r in csv.DictReader(f):
            if r['arm'] not in ARMS:continue
            k=(r['clock'],r['month'],r['arm'])
            assert int(r['rank'])==len(plans[k])+1
            plans[k].append((r['timestamp'],r['direction'],r['tie_sha256'],float(r['p'])))
    return plans


def audit_month(rows,spec,plans):
    clock,month=spec['clock'],spec['month']
    n=len(rows);budget=n//20
    wrapper=spec['wrappers']['protect05']
    assert all(r['clock']==clock and r['month']==month and r['block']==str(spec['block']) for r in rows)
    assert n==wrapper['row_count'] and wrapper['budget']==74.4 and wrapper['stage']=='issue' and spec['kind']=='issue'
    coords=[(r['timestamp'],r['direction']) for r in rows]
    assert n%2==0 and len(set(coords))==n and [c[0] for c in coords[::2]]==[c[0] for c in coords[1::2]]
    assert [c[1] for c in coords]==list(DIRECTIONS)*(n//2)
    keys=[(sha256(('BGT-R15-allocation-v1|'+stamp+'|'+direction.removesuffix('bound')).encode()).digest(),stamp,direction) for stamp,direction in coords]
    probs={a:[float(r['p_'+a]) for r in rows] for a in ARMS}
    assert all(0<x<1 for p in probs.values() for x in p)
    lam=Fraction.from_float(wrapper['exposure'])
    r,p,m=(probs[a] for a in ARMS);calc=Lines(r,p,keys,budget)
    first,bindings,permanent,comparisons=calc.crossing()
    full_at=ONE if first is None else min(first,ONE)
    ideal=calc.plan(lam)
    selections={'reference':calc.fixed,'proposal':calc.plan(ONE),'protect05':ordered(m,keys,budget)}
    for a,selection in selections.items():
        observed=[(*coords[i],keys[i][0].hex(),probs[a][i]) for i in selection]
        assert observed==plans[clock,month,a],(clock,month,a)
    fixed=set(calc.fixed)
    incl=lambda plan:len(fixed&set(plan))
    at=calc.at(lam)
    optimal=sum(at[i] for i in fixed)==sum(at[i] for i in ideal)
    assert optimal==(lam<=full_at)
    boundary=calc.plan(first) if first is not None and first<=ONE else None
    right=calc.plan(first,right=True) if first is not None and first<ONE else None
    if boundary is not None:
        z=calc.at(first)
        assert sum(z[i] for i in fixed)==sum(z[i] for i in boundary)
    if right is not None:assert incl(right)<budget
    exact=[Fraction.from_float(a)+lam*(Fraction.from_float(b)-Fraction.from_float(a)) for a,b in zip(r,p,strict=True)]
    max_error=max(abs(x-Fraction.from_float(q)) for x,q in zip(exact,m,strict=True))
    max_steps=max(abs(float(x)-q)/math.ulp(q) for x,q in zip(exact,m,strict=True))
    assert all(min(a,b)<=q<=max(a,b) for a,b,q in zip(r,p,m,strict=True))
    if r==p:assert m==r
    by_selected=defaultdict(list)
    for i,j in bindings:by_selected[i].append(j)
    coord={i:coords[i] for i in set(by_selected).union(j for _,j in bindings)}
    y=[int(row['y']) if row['y'] else None for row in rows]
    assert all(x in (0,1,None) for x in y)
    changes={}
    for a,b in (('protect05','reference'),('proposal','reference'),('protect05','proposal')):
        changes[a+'_minus_'+b]=split_comparison(selections[a],selections[b],y,probs[a])
    return dict(clock=clock,month=month,hours=n//2,intended=n,settled=sum(x is not None for x in y),budget=budget,
        identical_endpoint_rows=sum(a==b for a,b in zip(r,p,strict=True)),limiting_lambda=encoded(first),
        fixed_optimal_through=encoded(full_at),comparisons=comparisons,persistent_tie_comparisons=permanent,
        first_binding_pairs=len(bindings),first_binding_by_selected_row=by_selected,binding_row_coordinates=coord,
        shared_exactly_at_boundary=incl(boundary) if boundary is not None else None,
        shared_just_right_of_boundary=incl(right) if right is not None else None,
        actual_lambda=wrapper['exposure'],actual_lambda_hex=wrapper['exposure'].hex(),at_first_binding=lam==first,
        fixed_exactly_optimal_at_issue=optimal,protected_selection_equals_exact=set(ideal)==set(selections['protect05']),
        protected_rank_equals_exact=ideal==selections['protect05'],
        three_ranked_schedules_identical=selections['reference']==selections['proposal']==selections['protect05'],
        max_exact_probability_error=float(max_error),max_ulps_from_nearest_exact=max_steps,
        plans={a:summary(z,probs,y) for a,z in selections.items()},differences=changes,selected=selections)


def main():
    files=('panels.csv.gz','schedule.csv.gz','issues.jsonl.gz','results.json','execution_receipt.json','exposure.csv')
    hashes={k:digest(PUBLIC/k) for k in files}
    receipt=json.loads((PUBLIC/'execution_receipt.json').read_text());result=json.loads((PUBLIC/'results.json').read_text())
    for k in ('panels.csv.gz','issues.jsonl.gz'):assert receipt['sha256'][k]==hashes[k]
    assert result['source_panel_sha256']==hashes['panels.csv.gz'] and result['schedule.csv.gz']['sha256']==hashes['schedule.csv.gz']
    with gzip.open(PUBLIC/'issues.jsonl.gz','rt') as f:
        specs={(s['clock'],s['month']):s for line in f if (s:=json.loads(line))['kind']=='issue' and s['phase']=='scored'}
    with (PUBLIC/'exposure.csv').open(newline='') as f:
        quote={(r['clock'],r['month']):float(r['exposure']) for r in csv.DictReader(f) if r['policy']=='protect05'}
    assert set(specs)==set(quote)=={(c,m) for c in CLOCKS for m in MONTHS}
    assert all(s['wrappers']['protect05']['exposure']==quote[k] for k,s in specs.items())
    plans=official_plans();months=[]
    with gzip.open(PUBLIC/'panels.csv.gz','rt',newline='') as f:
        for k,g in groupby((r for r in csv.DictReader(f) if r['phase']=='scored'),key=lambda r:(r['clock'],r['month'])):
            months.append(audit_month(list(g),specs[k],plans))
    assert set((m['clock'],m['month']) for m in months)==set(specs) and len(months)==16
    totals={}
    for c in CLOCKS:
        ms=[m for m in months if m['clock']==c]
        a=combine([m['plans'] for m in ms]);changes=combine([m['differences'] for m in ms])
        for arm,x in a.items():
            official=result['clocks'][c]['all']['arms'][arm]['schedule']
            assert (x['known_hits'],x['shifts'],x['unknown'])==(official['known_hits'],official['shifts'],official['unknown'])
            assert abs(x['expected_under_'+arm]-official['forecast_expected_hits'])<1e-10
        totals[c]=dict(plans=a,comparisons=changes,intended=sum(m['intended'] for m in ms),
            settled=sum(m['settled'] for m in ms),full_interval=sum(m['fixed_optimal_through']['numerator']==m['fixed_optimal_through']['denominator'] for m in ms),
            threshold_zero=sum(m['limiting_lambda'] is not None and m['limiting_lambda']['numerator']==0 for m in ms),
            fixed_optimal_at_actual=sum(m['fixed_exactly_optimal_at_issue'] for m in ms),
            protected_same_selection_as_exact=sum(m['protected_selection_equals_exact'] for m in ms),
            protected_same_rank_as_exact=sum(m['protected_rank_equals_exact'] for m in ms),
            max_ulps_from_nearest_exact=max(m['max_ulps_from_nearest_exact'] for m in ms),official_ranked_plans_verified=3*len(ms))
    output=dict(scope='Original issued January–August 2026 R18 primary public forecasts',source_sha256=hashes,
        protocol_sha256=digest(HERE/'shift_breakpoints.md'),checker_sha256=digest(Path(__file__)),
        exchange_solver_sha256=digest(HERE/'shift_breakpoint_replay.py'),fixture=fixture(),clocks=totals,months=months)
    path=HERE/'shift_breakpoint_r18.json'
    path.write_text(json.dumps(output,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
    print(digest(path))
    for c,v in totals.items():print(c,{k:n for k,n in v.items() if k not in ('plans','comparisons')})
    for m in months:
        l=m['limiting_lambda'];print(m['clock'],m['month'],l['approximate'] if l else None,m['budget'],m['actual_lambda'],m['plans']['protect05']['known_hits'],m['differences']['protect05_minus_reference']['overall']['first_only']['shifts'])


if __name__=='__main__':main()
