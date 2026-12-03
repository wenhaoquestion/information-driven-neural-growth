"""Score original masked-feedback north marginals against a separately held assessment."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import hashlib
from itertools import combinations,groupby
import json
import math
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
EVAL=HERE.parent/'evaluation'
SOURCE=EVAL/'source'
ARMS=('obs','complete','base','bank_obs','bank_complete')
STATES=('00','10','01','11')
CLOCKS=('delayed','prompt')
MONTHS=tuple('2026-'+str(m).zfill(2) for m in range(1,9))


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def getjson(p):return json.loads(p.read_text())


def readcsv(path):
    with gzip.open(path,'rt',newline='') as f:yield from csv.DictReader(f)


def hidden_day(stamp):
    return hashlib.sha256(('R20-public-outage|'+stamp[:10]).encode()).digest()[0]>=160


def read_assessment():
    covered=getjson(SOURCE/'coverage.json');verified=getjson(SOURCE/'source_verification.json')
    assert verified['status']=='passed' and verified['coverage_sha256']==sha(SOURCE/'coverage.json')
    names=('assessment.csv.gz','feedback_masked.csv.gz')
    pins={k:sha(SOURCE/k) for k in names}
    for k,v in pins.items():assert v==covered['artifacts'][k]['sha256']==verified['assessed_tables'][k]['sha256']
    rows={};denom=Counter();order=[]
    for a,f in zip(readcsv(SOURCE/names[0]),readcsv(SOURCE/names[1]),strict=True):
        t=a['timestamp'];assert f['timestamp']==t
        if t[:7] not in MONTHS:continue
        assert t not in rows and a['south']==f['south']=='' and a['north'] in ('0','1','')
        hide=hidden_day(t);assert f['north']==('' if hide else a['north'])
        y=int(a['north']) if a['north'] else None
        rows[t]=(y,hide);order.append(t);denom['intended_hours']+=1
        denom['known_north']+=int(y is not None);denom['withheld_known_north']+=int(hide and y is not None)
        denom['visible_north']+=int(f['north']!='');denom['naturally_complete']+=int(bool(a['north'] and a['south']))
    assert dict(denom)==getjson(HERE/'target_identification.json')==dict(intended_hours=5831,known_north=5590,
                withheld_known_north=2351,visible_north=3239,naturally_complete=0)
    pins.update({k:sha(SOURCE/k) for k in ('coverage.json','source_verification.json')})
    return rows,order,dict(denom),pins


def north_probability(q):
    assert len(q)==4 and all(math.isfinite(z) and 0<=z<=1 for z in q) and abs(math.fsum(q)-1)<2e-12
    p=q[1]+q[3];assert 0<p<1
    return p


def loss(p,y):return -math.log(p) if y==1 else -math.log1p(-p)


def score(rows):
    n=len(rows);by_arm={a:[loss(v[a],y) for y,v in rows] for a in ARMS}
    result=dict(readings=n,busy=sum(y for y,_ in rows),arms={},comparisons={})
    for a in ARMS:
        total=math.fsum(by_arm[a])
        result['arms'][a]=dict(total=total,per_reading=total/n if n else None)
    for a,b in combinations(ARMS,2):
        dif=[left-right for left,right in zip(by_arm[a],by_arm[b],strict=True)]
        delta=[v[a]-v[b] for _,v in rows];total=math.fsum(dif)
        assert abs(total-(result['arms'][a]['total']-result['arms'][b]['total']))<3e-12
        result['comparisons'][a+'_minus_'+b]=dict(total=total,per_reading=total/n if n else None,
                differing=sum(x!=0 for x in delta),differing_over_1e_12=sum(abs(x)>1e-12 for x in delta),
                max_absolute_probability_difference=max(map(abs,delta),default=None),
                busy_contribution=math.fsum(x for x,(y,_) in zip(dif,rows,strict=True) if y),
                quiet_contribution=math.fsum(x for x,(y,_) in zip(dif,rows,strict=True) if not y))
    return result


def fixture():
    # Two equal north marginals can conceal radically different south/exclusive forecasts.
    qg=(.125,.5,.125,.25);qr=(.25,.125,.25,.375);alt=(.125,.375,.125,.375)
    v=dict(zip(ARMS,map(north_probability,(qg,qr,alt,qr,alt)),strict=True))
    table=score([(1,v),(0,v),(1,v)]);edge=table['comparisons']['obs_minus_complete']
    expected=math.log(.5/.75)*2+math.log(.5/.25)
    assert abs(edge['total']-expected)<1e-15 and edge['differing']==3
    assert table['comparisons']['obs_minus_base']['differing']==0 and table['comparisons']['obs_minus_base']['total']==0
    assert qg[1]!=alt[1] and score([])['arms']['obs']['per_reading'] is None
    return dict(withheld_busy=2,withheld_quiet=1,paired_nats=edge['total'],direct_likelihood_ratio=expected,
                same_north_different_exclusive_verified=True,zero_reading_month_verified=True)


def issued(pins,assessment,order):
    ex=getjson(EVAL/'execution_receipt.json')
    for k in ('panels.csv.gz','commitments.jsonl.gz'):
        pins[k]=sha(EVAL/k);assert pins[k]==ex['sha256'][k]
    pins['execution_receipt.json']=sha(EVAL/'execution_receipt.json')
    assert ex['scenario_receipts']['masked']['feedback_sha256']==pins['feedback_masked.csv.gz']
    commits={}
    with gzip.open(EVAL/'commitments.jsonl.gz','rt') as f:
        for line in f:
            c=json.loads(line)
            if c['scenario']=='masked' and c['kind']=='issue' and 96<=c['origin']<104:
                key=c['clock'],c['origin'];assert key not in commits;commits[key]=c
    assert len(commits)==16
    pool={clock:defaultdict(list) for clock in CLOCKS};seen={c:[] for c in CLOCKS};checks=0
    # Skip warm and natural rows before decoding their unused columns.
    with gzip.open(EVAL/'panels.csv.gz','rt',newline='') as f:
        reader=csv.DictReader((line for j,line in enumerate(f) if j==0 or line.startswith(('masked,delayed,scored,','masked,prompt,scored,'))))
        for (clock,month,block),rr in groupby(reader,key=lambda row:(row['clock'],row['month'],int(row['block']))):
            assert month in MONTHS and block==96+MONTHS.index(month) and clock in CLOCKS
            commit=commits.pop((clock,block));hashes={a:hashlib.sha256() for a in ARMS};size=0
            for row in rr:
                t=row['timestamp'];assert month==t[:7] and row['scenario']=='masked' and row['phase']=='scored'
                seen[clock].append(t);size+=1;probs={}
                for a in ARMS:
                    joint=tuple(float(row['p_'+a+'_'+k]) for k in STATES)
                    hashes[a].update(struct.pack('>4d',*joint));probs[a]=north_probability(joint)
                y,hide=assessment[t]
                if y is not None:
                    pool[clock][month,'known'].append((y,probs))
                    pool[clock][month,'withheld' if hide else 'visible'].append((y,probs))
            assert commit['rows']==size
            for a,h in hashes.items():assert h.hexdigest()==commit['arm_sha256'][a],(a,month,clock)
            checks+=len(ARMS)
    assert not commits and checks==80 and all(seen[c]==order for c in CLOCKS)
    return pool,checks


def write_report(clocks):
    names={'obs':'Observed-reading growth','complete':'Complete-pair growth','base':'Fixed joint base',
           'bank_obs':'Fixed bank, observed-reading weights','bank_complete':'Fixed bank, complete-pair weights'}
    section=['# Northbound forecasts on administratively withheld measurements','',
      'The independent assessment stream supplies 2,351 northbound readings on dates when the registered mask suppressed that meter. There were 5,590 measured northbound hours across January–August 2026, including those 2,351. Both clocks scored the same hours. A lower loss means a more accurate probability for at least 25 northbound pedestrian passages. [Registered secondary comparison](target_identification.md) · [Source denominators and fixture](withheld_north.fixture.json)','',
      '| Masked feedback | Withheld growth difference, nats | Nats per withheld reading | Different north marginals | All measured growth difference, nats | Nats per measured reading | Different north marginals |',
      '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    for c in CLOCKS:
        w,k=[clocks[c][s]['total']['comparisons']['obs_minus_complete'] for s in ('withheld','known')]
        section.append(f"| {c.title()} | {w['total']:+.4f} | {w['per_reading']:+.7f} | {w['differing']:,} / 2,351 | {k['total']:+.4f} | {k['per_reading']:+.7f} | {k['differing']:,} / 5,590 |")
    section.extend(['','The difference is observed-reading growth minus complete-pair growth. The table below shows each arm’s own cumulative north marginal log loss. The two fixed banks use the same dictionary and reweight it under their respective observed-reading or complete-pair likelihood. [All paired controls, per-reading scores and direction of differences](withheld_north.json)','',
      '| Model | Delayed, withheld | Prompt, withheld | Delayed, all measured | Prompt, all measured |',
      '| --- | ---: | ---: | ---: | ---: |'])
    for a in ARMS:
        vs=[clocks[c][subset]['total']['arms'][a]['total'] for subset in ('withheld','known') for c in CLOCKS]
        section.append('| '+names[a]+' | '+' | '.join(f'{v:,.3f}' for v in vs)+' |')
    section.extend(['','## Monthly observed-reading minus complete-pair growth','',
      '| 2026 month | Withheld / known | Withheld busy | Delayed withheld nats | Prompt withheld nats | Delayed all-known nats | Prompt all-known nats |',
      '| --- | ---: | ---: | ---: | ---: | ---: | ---: |'])
    for month in MONTHS:
        w=clocks['delayed']['withheld']['months'][month];k=clocks['delayed']['known']['months'][month]
        vs=[clocks[c][subset]['months'][month]['comparisons']['obs_minus_complete']['total'] for subset in ('withheld','known') for c in CLOCKS]
        section.append(f"| {month} | {w['readings']:,} / {k['readings']:,} | {w['busy']} | "+' | '.join(f'{v:+.4f}' for v in vs)+' |')
    section.extend(['','The checker reconstructs each north marginal as P(10) + P(11), verifies the original joint-vector commitments for five arms on all 16 clock-months, then evaluates the north Bernoulli log loss against the separate assessment. It verifies the issue-grid match, the masked-feedback date hash, both source files and the execution receipt’s panel digests. Full paired results include the 3,239 visible readings separately, exact counts of different north probabilities, and contributions from busy and quiet readings. [Runnable audit](withheld_north.py) · [Original forecast panels](../evaluation/panels.csv.gz) · [Execution seal](../evaluation/execution_receipt.json)','',
      'Every southbound assessment reading is absent. The north marginal identifies predictive performance for that meter. Assigning the unmeasured south indicator equal to north wherever north is measured, and setting both quiet elsewhere, remains compatible with all observed data and gives every policy zero exclusive hits. [Identification result](target_identification.md)',''])
    (HERE/'withheld_north.md').write_text('\n'.join(section))


def run():
    assess,order,denom,pins=read_assessment();pool,checks=issued(pins,assess,order)
    clocks={}
    for c in CLOCKS:
        clocks[c]={}
        for subset,n in (('withheld',2351),('known',5590),('visible',3239)):
            ms={m:score(pool[c][m,subset]) for m in MONTHS}
            total=score([row for m in MONTHS for row in pool[c][m,subset]])
            assert total['readings']==n==sum(x['readings'] for x in ms.values())
            for ab,x in total['comparisons'].items():
                assert abs(x['total']-math.fsum(mm['comparisons'][ab]['total'] for mm in ms.values()))<1e-12
            clocks[c][subset]=dict(total=total,months=ms)
        for ab,v in clocks[c]['known']['total']['comparisons'].items():
            parts=[clocks[c][z]['total']['comparisons'][ab] for z in ('visible','withheld')]
            assert abs(v['total']-math.fsum(x['total'] for x in parts))<1e-12
            assert v['differing']==sum(x['differing'] for x in parts)
    rr=dict(scope='Frozen masked-feedback issues, assessed on naturally known north readings. Negative paired nats favor the first forecast.',
            independent_targets=denom,source_sha256=pins,issue_arm_hashes_verified=checks,clocks=clocks,
            subset_definitions=dict(withheld='Known north readings suppressed by registered date hash.',known='All naturally measured north bits.',
                                    visible='Remaining known north bits sent to the masked learner.'),
            checker_sha256=sha(Path(__file__)),protocol_sha256=sha(HERE/'target_identification.md'),fixture=fixture())
    (HERE/'withheld_north.json').write_text(json.dumps(rr,indent=1,allow_nan=False)+'\n')
    write_report(clocks)
    for c in CLOCKS:
        for sub in ('withheld','known'):
            t=clocks[c][sub]['total'];print(c,sub,t['readings'],{k:(round(v['total'],5),v['differing']) for k,v in t['comparisons'].items()})
    return rr


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__);args.add_argument('--source-fixture',action='store_true')
    if args.parse_args().source_fixture:
        _,_,d,h=read_assessment();out=dict(denominators=d,source_hashes=h,fixture=fixture())
        (HERE/'withheld_north.fixture.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
    else:run()
