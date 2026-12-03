"""Cross Elliott Bay growing/root schedules using original probabilities and direct outcomes."""
import argparse
from collections import Counter
from dataclasses import dataclass
import csv
import gzip
import hashlib
from itertools import groupby, product
import json
import math
from pathlib import Path

from decision_attribution import alternatives, sharp_bounds

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent/'evaluation'
CARDINAL = ('north','south')
NATIVE = ('northbound','southbound')
HOURS = ('root','grow')
HYBRIDS = tuple(i+'_'+j for i in HOURS for j in HOURS)
COMP = ('timing','direction','total')
KINDS = ('exclusive','ordinary')
CLOCKS = ('delayed','prompt')


def sha(p):
    with p.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def objectives(joints,kind):
    return [(p[1],p[2]) if kind=='exclusive' else (p[1]+p[3],p[2]+p[3]) for p in joints]


@dataclass
class Plan:
    preferred:list
    ranks:dict
    selected_ties:int
    direction_ties:int
    boundary_multiplicity:int
    boundary_selected:int


def plan(stamps,prob,k):
    dirs=[]
    hours=[]
    for i,(stamp,values) in enumerate(zip(stamps,prob,strict=True)):
        choices=[(-v,hashlib.sha256(f'BGT-R15-allocation-v1|{stamp}|{CARDINAL[d]}'.encode()).digest(),
                  stamp,NATIVE[d],d) for d,v in enumerate(values)]
        best=min(choices)
        dirs.append(best[-1])
        hours.append((*best[:4],i))
    ordered=sorted(hours)
    ranks={v[-1]:i+1 for i,v in enumerate(ordered[:k])}
    cutoff=ordered[k-1][0] if k else None
    return Plan(dirs,ranks,sum(prob[i][0]==prob[i][1] for i in ranks),
                sum(x[0]==x[1] for x in prob),sum(x[0]==cutoff for x in hours),
                sum(x[0]==cutoff for x in ordered[:k]))


def state_options(n,s):
    return product((0,1) if n is None else (n,), (0,1) if s is None else (s,))


def hit(outcome,d,exclusive):
    return outcome[d]*(1-outcome[1-d]) if exclusive else outcome[d]


def effect(h):
    timing=((h['grow_root']-h['root_root'])+(h['grow_grow']-h['root_grow']))/2.
    direction=((h['root_grow']-h['root_root'])+(h['grow_grow']-h['grow_root']))/2.
    return dict(timing=timing,direction=direction,total=h['grow_grow']-h['root_root'])


def summarize(stamps, probs, labels, kind, budget, slots=None):
    # No target labels enter the construction of any of the four decisions.
    plans={arm:plan(stamps,probs[arm],budget) for arm in HOURS}
    assert all(len(p.ranks)==budget for p in plans.values()) and len(stamps)==len(set(stamps))
    excl=kind=='exclusive'
    meta=Counter({k:0 for k in ('complete_pairs','neither_available','north_only','south_only',
                 'both_hours_reversed','both_hours_same_direction','grow_hours_only','root_hours_only')})
    meta.update(physical_hours=len(stamps),budget=budget)
    hit_fields=('complete_hits','complete_selected','resolved_incomplete_hits','resolved_incomplete_misses',
                'unresolved_selected','lower_hits','upper_hits','shifts',*NATIVE,
                'complete_hits_northbound','complete_hits_southbound')
    complete={x:Counter(dict.fromkeys(hit_fields,0)) for x in HYBRIDS}
    expected={m:{x:[] for x in HYBRIDS} for m in HOURS}
    coords=[]
    interval_fields=('observed_complete','identified_incomplete_contribution','unresolved_incomplete_hours','lower','upper')
    intervals={c:Counter(dict.fromkeys(interval_fields,0)) for c in COMP}
    orientation={native:{c:Counter(dict.fromkeys(('observed_complete','lower','upper'),0)) for c in COMP} for native in NATIVE}
    incompatible=Counter({f'{u}_time_{v}_direction':0 for u in ('lower','upper') for v in ('lower','upper')})
    partials=[]
    for i,(stamp,(n,s)) in enumerate(zip(stamps,labels,strict=True)):
        rh,gh=(i in plans[x].ranks for x in HOURS)
        rd,gd=(plans[x].preferred[i] for x in HOURS)
        meta['complete_pairs' if n is not None and s is not None else
             'neither_available' if n is None and s is None else 'north_only' if s is None else 'south_only']+=1
        meta['preferred_direction_changes_all_hours']+=rd!=gd
        if gh and rh:meta['both_hours_reversed' if rd!=gd else 'both_hours_same_direction']+=1
        elif gh:meta['grow_hours_only']+=1
        elif rh:meta['root_hours_only']+=1
        coords.append((gh,rh,gd,rd,n,s))
        outcomes=tuple(state_options(n,s))
        choices={'root_root':(rh,rd),'root_grow':(rh,gd),'grow_root':(gh,rd),'grow_grow':(gh,gd)}
        possible=[]
        for y in outcomes:
            possible.append({tag:int(selected)*hit(y,d,excl) for tag,(selected,d) in choices.items()})
        attainable=[effect(v) for v in possible]
        aux=alternatives(gh,rh,gd,rd,n,s,excl)
        assert all(tuple(2*a[k] for k in COMP)==b for a,b in zip(attainable,aux,strict=True))
        for c in COMP:
            vals=[a[c] for a in attainable]
            w=intervals[c]
            w['lower']+=min(vals);w['upper']+=max(vals)
            if len(outcomes)==1:w['observed_complete']+=vals[0]
            elif len(set(vals))==1:w['identified_incomplete_contribution']+=vals[0]
            else:w['unresolved_incomplete_hours']+=1
        for d,native in enumerate(NATIVE):
            masked=[effect({tag:v*int(choices[tag][1]==d) for tag,v in b.items()}) for b in possible]
            for comp in COMP:
                values=[b[comp] for b in masked]
                orientation[native][comp]['lower']+=min(values)
                orientation[native][comp]['upper']+=max(values)
                if len(outcomes)==1:orientation[native][comp]['observed_complete']+=values[0]
        for name,(selected,d) in choices.items():
            if not selected:continue
            counts=complete[name]
            counts[NATIVE[d]]+=1
            counts['shifts']+=1
            vals=[a[name] for a in possible]
            counts['complete_selected']+=(len(outcomes)==1)
            counts['complete_hits']+=(int(len(outcomes)==1)*vals[0])
            counts['complete_hits_'+NATIVE[d]]+=(int(len(outcomes)==1)*vals[0])
            counts['lower_hits']+=min(vals);counts['upper_hits']+=max(vals)
            if min(vals)!=max(vals):counts['unresolved_selected']+=1
            elif len(outcomes)>1:counts['resolved_incomplete_hits' if vals[0] else 'resolved_incomplete_misses']+=1
            for m in HOURS:expected[m][name].append(probs[m][i][d])
        if len(outcomes)>1 and (gh or rh):
            for u,first in [('lower',min),('upper',max)]:
                for v,second in [('lower',min),('upper',max)]:
                    tv=first(x['timing'] for x in attainable)
                    dv=second(x['direction'] for x in attainable)
                    if not any(x['timing']==tv and x['direction']==dv for x in attainable):
                        incompatible[f'{u}_time_{v}_direction']+=1
            partials.append(dict(stamp=stamp,north=n,south=s,
                                 possibilities=[dict(n=y[0],s=y[1],**q) for y,q in zip(outcomes,attainable,strict=True)]))
        if slots is not None:
            slots.append((stamp,plans['root'].ranks.get(i,''),plans['grow'].ranks.get(i,''),
                          NATIVE[rd],NATIVE[gd],n,s))
    expected={m:{tag:math.fsum(values) for tag,values in x.items()} for m,x in expected.items()}
    for model,utilities in expected.items():
        best=utilities[model+'_'+model]
        assert all(v<=best+1e-11 for v in utilities.values())
        e=effect(utilities)
        assert abs(e['timing']+e['direction']-e['total'])<1e-11
    helper=sharp_bounds(coords,excl)
    for c in COMP:
        for tag,a in [('observed_complete','complete_pairs'),('lower','lower'),('upper','upper')]:
            assert helper[a][c]==intervals[c][tag]
    four={k:v['complete_hits'] for k,v in complete.items()}
    observed=effect(four)
    for c in COMP:
        assert observed[c]==intervals[c]['observed_complete']
        assert observed[c]==sum(orientation[d][c]['observed_complete'] for d in NATIVE)
    result=dict(period=meta,hybrids=complete,expected_hits=expected,effects=intervals,by_direction=orientation,
                hours_preventing_simultaneous_extrema=incompatible,
                expected_effects={m:effect(v) for m,v in expected.items()},partial_hours=partials,
                ties={m:dict(direction_ties=v.direction_ties,selected_direction_ties=v.selected_ties,
                             cutoff_equal_hours=v.boundary_multiplicity,cutoff_selected=v.boundary_selected,
                             cutoff_splits_tie=int(0<v.boundary_selected<v.boundary_multiplicity)) for m,v in plans.items()})
    return plans,result


def fixture():
    stamps=[f'2023-01-01T{i:02d}:00:00-08:00' for i in range(6)]
    root=[(.2,.1),(.3,.3),(.8,.1),(.1,.7),(.2,.1),(.15,.15)]
    grow=[(.2,.8),(.3,.3),(.05,.9),(.10,.15),(.7,.09),(.15,.15)]
    y=[(None,1),(0,0),(0,None),(0,1),(1,0),(None,None)]
    p,r=summarize(stamps,{'root':root,'grow':grow},y,'exclusive',3)
    assert set(p['grow'].ranks)!=set(p['root'].ranks) and p['grow'].preferred[2]!=p['root'].preferred[2]
    grids=list(product(*(tuple(state_options(n,s)) for n,s in y)))
    outcomes={k:[] for k in COMP}
    for labels in grids:
        _,b=summarize(stamps,{'root':root,'grow':grow},labels,'exclusive',3)
        for k in COMP:outcomes[k].append(b['effects'][k]['observed_complete'])
    assert all((min(v),max(v))==(r['effects'][k]['lower'],r['effects'][k]['upper']) for k,v in outcomes.items())
    # Only grow selects an hour and chooses known-quiet south. North is missing.
    # Timing and orientation separately vary, but their total is always zero.
    e=alternatives(True,False,1,0,None,0,True)
    assert min(v[0] for v in e)+min(v[1] for v in e)<min(v[2] for v in e)
    assert max(v[0] for v in e)+max(v[1] for v in e)>max(v[2] for v in e)
    return dict(invented_hours=6,joint_completions=len(grids),shared_direction_reversal=True,
                month_effects=r['effects'],partial_hour_possibilities=r['partial_hours'],
                incompatible_endpoints_half_hits=e,
                direction_ties=r['ties'],different_original_hour_sets=True)


def write(path,data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')


def sum_dicts(series):
    union=set().union(*(v.keys() for v in series))
    result={}
    for k in sorted(union):
        vals=[v[k] for v in series if k in v]
        if isinstance(vals[0],dict):
            result[k]=sum_dicts(vals)
        else:
            result[k]=sum(vals)
    return result


def main():
    receipt_file=EVAL/'execution_receipt.json'
    results_file=EVAL/'results.json'
    if not receipt_file.is_file() or not results_file.is_file():
        raise SystemExit('Waiting for the completed original probability and schedule receipts.')
    orig=json.loads(receipt_file.read_bytes())
    assert orig['identical_passes']==3 and orig['status']=='passed'
    public=json.loads(results_file.read_bytes())
    panel_file=EVAL/'panels.csv.gz'
    schedule_file=EVAL/'schedule.csv.gz'
    tie_file=EVAL/'schedule_ties.csv.gz'
    digests={p.name:sha(p) for p in (receipt_file,results_file,panel_file,schedule_file,tie_file)}
    assert public['original_panel_sha256']==digests[panel_file.name]==orig['sha256'][panel_file.name]
    assert public[schedule_file.name]['sha256']==digests[schedule_file.name]
    assert public[tie_file.name]['sha256']==digests[tie_file.name]
    recorded_ties={}
    with gzip.open(tie_file,'rt',newline='') as f:
        for x in csv.DictReader(f):
            if x['arm'] in HOURS and x['design'] in ('exclusive','marginal'):
                recorded_ties[x['clock'],x['month'],x['design'],x['arm']]=x
    for n,p in [('decision_attribution.md',HERE/'decision_attribution.md'),('decision_attribution.py',HERE/'decision_attribution.py'),
                ('decision_public.py',Path(__file__)),('OUTCOMES_PROTOCOL.md',EVAL/'OUTCOMES_PROTOCOL.md')]:
        digests[n]=sha(p)
    assert public['protocol_sha256']==digests['OUTCOMES_PROTOCOL.md']
    chosen={}
    with gzip.open(schedule_file,'rt',newline='') as f:
        for x in csv.DictReader(f):
            if x['arm'] not in HOURS or x['design'] not in ('exclusive','marginal'):continue
            kind='ordinary' if x['design']=='marginal' else 'exclusive'
            target=chosen.setdefault((x['clock'],x['month'],kind,x['arm']),{})
            k=int(x['rank'])
            assert k not in target
            target[k]=x
    months={c:{} for c in CLOCKS}
    slots_path=HERE/'decision_public.slots.csv.gz'
    all_slots=[]
    coverage={c:hashlib.sha256() for c in CLOCKS}
    comparisons=0
    with gzip.open(panel_file,'rt',newline='') as f:
        for (c,m),rr in groupby((r for r in csv.DictReader(f) if r['phase']=='scored'),
                                 lambda r:(r['clock'],r['month'])):
            rows=list(rr)
            assert c in CLOCKS and m not in months[c]
            stamp=[x['timestamp'] for x in rows]
            labels=[tuple(None if v=='' else int(v) for v in (x['y_north'],x['y_south'])) for x in rows]
            for t,(n,s) in zip(stamp,labels,strict=True):coverage[c].update(f'{t}|{n}|{s}\n'.encode())
            joints={a:[tuple(float(x[f'p_{a}_{z}']) for z in ('00','10','01','11')) for x in rows] for a in HOURS}
            assert all(all(min(p)>=0. and abs(math.fsum(p)-1.)<1e-12 for p in a) for a in joints.values())
            budget=len(stamp)//10
            months[c][m]={}
            for kind in KINDS:
                probs={a:objectives(z,kind) for a,z in joints.items()}
                listing=[]
                plans,result=summarize(stamp,probs,labels,kind,budget,listing)
                all_slots.extend((c,m,kind,*row) for row in listing)
                primary=public['clocks'][c]['months'][m]
                policy_kind='marginal' if kind=='ordinary' else kind
                for a,plan_ in plans.items():
                    official=chosen[c,m,kind,a]
                    assert len(official)==budget
                    t=recorded_ties[c,m,policy_kind,a]
                    assert int(t['direction_ties'])==plan_.direction_ties and int(t['scanned_hours'])==len(stamp)
                    assert int(t['score_tie_selected_at_boundary'])==plan_.boundary_selected
                    assert int(t['score_tie_unselected_at_boundary'])==plan_.boundary_multiplicity-plan_.boundary_selected
                    for i,rank in plan_.ranks.items():
                        observed=official[rank]; direction=plan_.preferred[i]; n,s=labels[i]
                        assert (observed['timestamp'],observed['direction'],float(observed['objective_p']))==(
                            stamp[i],NATIVE[direction],probs[a][i][direction])
                        assert (observed['y_north'],observed['y_south'])==tuple('' if v is None else str(v) for v in (n,s))
                        assert observed['tie_sha256']==hashlib.sha256(f'BGT-R15-allocation-v1|{stamp[i]}|{CARDINAL[direction]}'.encode()).hexdigest()
                        comparisons+=1
                    orig_arm=primary['arms'][a]['schedules'][policy_kind]['all']
                    our=result['hybrids'][a+'_'+a]
                    for ours,theirs in [('complete_hits','complete_hits'),('lower_hits','identified_hits'),
                                        ('upper_hits','possible_hits_upper'),('complete_selected','complete_shifts')]:
                        assert our[ours]==orig_arm[theirs]
                ref=primary['comparisons']['grow_minus_root']['schedules'][policy_kind]
                turn=result['effects']['total']
                for ours,theirs in [('observed_complete','observed_complete_hit_difference'),('lower','lower'),('upper','upper')]:
                    assert turn[ours]==ref[theirs]
                months[c][m][kind]=result
    target=[f'{year}-{month:02d}' for year in (2023,2024,2025) for month in range(1,13)]
    assert all(list(months[c])==target for c in CLOCKS) and coverage['delayed'].digest()==coverage['prompt'].digest()
    from io import TextIOWrapper
    with slots_path.open('wb') as raw:
        with gzip.GzipFile(fileobj=raw,filename='',mode='wb',mtime=0) as binary:
            with TextIOWrapper(binary,encoding='utf-8',newline='') as f:
                w=csv.writer(f,lineterminator='\n');w.writerow(('clock','month','objective','timestamp','root_selected_rank',
                      'grow_selected_rank','root_all_hour_preference','grow_all_hour_preference','north','south'));w.writerows(all_slots)
    def agg(c,span):
        return {k:sum_dicts([{t:x for t,x in months[c][m][k].items() if t!='partial_hours'} for m in span]) for k in KINDS}
    totals={c:agg(c,target) for c in CLOCKS}
    years={c:{str(y):agg(c,[m for m in target if m.startswith(str(y))]) for y in (2023,2024,2025)} for c in CLOCKS}
    for c in CLOCKS:
        for k in KINDS:
            data=totals[c][k]
            assert data['period']['physical_hours']==26298
            for comp in COMP:
                obs=data['effects'][comp]['observed_complete']
                assert obs==sum(data['by_direction'][s][comp].get('observed_complete',0) for s in NATIVE)
            assert data['effects']['timing']['observed_complete']+data['effects']['direction']['observed_complete']==data['effects']['total']['observed_complete']
    write(HERE/'decision_public.json',dict(scope='Original Elliott Bay grow versus root schedules: crossed pre-label hour and direction choices.',
          source_hashes=digests,slots_sha256=sha(slots_path),shared_target_sha256=coverage['delayed'].hexdigest(),
          official_original_selected_rows_checked=comparisons,hybrid_key='hour-set policy, then direction-rule policy',
          totals=totals,years=years,months=months))
    for c in CLOCKS:
        print(c,{k:totals[c][k]['effects'] for k in KINDS})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixture',action='store_true')
    if parser.parse_args().fixture:
        v=fixture();write(HERE/'decision_public.fixture.json',v)
        print('Verified full rule crossings and physical-hour bounds across',v['joint_completions'],'binary completions.')
    else:
        main()
