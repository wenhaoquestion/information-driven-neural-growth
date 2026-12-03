"""Sharp loss bounds conditional on the number of missing busy hours on fresh Broadway."""
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
SITE=HERE.parent/'evaluation/broadway_2019'
SOURCE=HERE.parent/'evaluation/source/broadway/assessment.csv.gz'


def rows(path):
    with gzip.open(path,'rt') as f:
        yield from csv.DictReader(f)


def bounds(base,delta):
    ordered=sorted(delta)
    lo=[base]
    hi=[base]
    for a,b in zip(ordered,reversed(ordered)):
        lo.append(lo[-1]+a)
        hi.append(hi[-1]+b)
    return lo,hi


def first_negative(x):
    return next((k for k,v in enumerate(x) if v< -1e-10),None)


def checksum(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    delta_fixture=[.05,-.15,0.,-.09,.20,0.]
    low,high=bounds(.03,delta_fixture)
    for n in range(len(low)):
        actual=[.03+sum(x) for x in itertools.combinations(delta_fixture,n)]
        assert abs(min(actual)-low[n])<1e-12 and abs(max(actual)-high[n])<1e-12
    target={r['timestamp']:int(r['nb']) if r['nb'] else None for r in rows(SOURCE)
            if 2019<=int(r['timestamp'][:4])<=2020 and hashlib.sha256(('R26-A|j4vh-b42a|'+r['timestamp'][:10]).encode()).digest()[0]<64}
    scores={clock:{} for clock in ('delayed','prompt')}
    panel=SITE/'transformed.csv.gz'
    for r in rows(panel):
        t=r['timestamp']
        if r['phase']!='scored' or t not in target:
            continue
        u,c = (float(r[k]) for k in ('m_uniform','m_casewise'))
        v=scores[r['clock']]
        assert t not in v
        v[t]=(math.log1p(-c)-math.log1p(-u),math.log(c)-math.log(u))
    out={}
    all_changes={}
    for clock,v in scores.items():
        assert set(v)==set(target)
        measured=math.fsum(v[t][y] for t,y in target.items() if y is not None)
        missing={t:v[t] for t,y in target.items() if y is None}
        delta={t:d1-d0 for t,(d0,d1) in missing.items()}
        all_changes[clock]=delta
        baseline=measured+math.fsum(d0 for d0,d1 in missing.values())
        lo,hi=bounds(baseline,delta.values())
        assert len(lo)==1200 and all(a<=b+1e-10 for a,b in zip(lo,hi))
        k=first_negative(lo)
        assert k is not None and k>0
        keys=sorted(delta,key=lambda t:(delta[t],t))
        flips=keys[:k]
        v_lo=baseline+math.fsum(delta[t] for t in flips)
        assert abs(v_lo-lo[k])<1e-10 and v_lo< -1e-10 and lo[k-1]>=0.
        affected=[x for x in delta.values() if x!=0.]
        alo,ahi=bounds(baseline,affected)
        assert abs(min(lo)-min(alo))<1e-10 and abs(max(hi)-max(ahi))<1e-10
        out[clock]=dict(valid=sum(y is not None for y in target.values()),missing=len(delta),validation_gain=measured,
            missing_with_nonconstant_contrast=len(affected),positive_leverage=sum(x>0 for x in affected),
            exact_missing_busy_minimum=k,witness_busy_timestamps=flips,witness_gain=v_lo,
            all_missing_quiet_gain=baseline,full_bounds=[min(lo),max(hi)],
            exact_missing_busy_count_bounds=[[a,b] for a,b in zip(lo,hi)],
            affected_only_exact_busy_bounds=[[a,b] for a,b in zip(alo,ahi)],
            first_count_forced_negative=first_negative(hi),first_affected_count_forced_negative=first_negative(ahi))
    # A common witness establishes simultaneous reversal on both clocks; individual frontiers give a lower bound.
    cross=[]
    for ref,r in out.items():
        ts=r['witness_busy_timestamps']
        gains={c:z['all_missing_quiet_gain']+math.fsum(all_changes[c][t] for t in ts) for c,z in out.items()}
        cross.append(dict(ordered_by=ref,busy_timestamps=ts,gains=gains))
    lower=max(x['exact_missing_busy_minimum'] for x in out.values())
    upper=min((len(x['busy_timestamps']) for x in cross if max(x['gains'].values())<0),default=None)
    return dict(diagnostic='Retrospective, after the registered field primary; all unmeasured bits share timestamps across clocks.',
                inputs_sha256={str(p.name):checksum(p) for p in (SOURCE,panel)},clocks=out,
                joint_minimum_busy_lower_bound=lower,joint_minimum_busy_witness_upper_bound=upper,common_witnesses=cross)


if __name__=='__main__':
    result=main()
    (HERE/'missing_cardinality.json').write_text(json.dumps(result,separators=(',',':'),allow_nan=False)+'\n')
    for c,r in result['clocks'].items():
        print(c,{k:v for k,v in r.items() if k not in ('exact_missing_busy_count_bounds','affected_only_exact_busy_bounds','witness_busy_timestamps')})
    print(result['joint_minimum_busy_lower_bound'],result['joint_minimum_busy_witness_upper_bound'])
