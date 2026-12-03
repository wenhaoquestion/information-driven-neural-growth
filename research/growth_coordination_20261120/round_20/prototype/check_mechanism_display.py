"""Check every displayed factorial, availability and completion-bound cell from its paired seed inputs."""
import csv
import hashlib
import itertools
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
LAWS={'Heterogeneous direction':'hetero','Stationary':'stationary','Shared volume':'volume'}
MASKS={'Random outage':'random','Complete telemetry':'complete','Report depends on observed north':'observed_north','Report depends on hidden south':'hidden_south'}
SEEDS=tuple(range(92000,92024))
WEIGHTS={
    'observed rank complete gate':{'oc':1,'cc':-1},
    'observed rank observed gate':{'oo':1,'co':-1},
    'observed gate complete rank':{'co':1,'cc':-1},
    'observed gate observed rank':{'oo':1,'oc':-1},
    'interaction':{'oo':1,'oc':-1,'co':-1,'cc':1}}
HEADERS={
    'Ranking and confirmation on single readings':('Law','Change','Exclusive hits','Expected exclusive hits','Joint loss'),
    'Which hit differences can the feedback identify?':('Law','Feedback','Latent difference','From released readings','Also using mask rule'),
    'Losing a meter under two-block feedback':('Law','Outage','Complete tree','Observed tree','Complete bank','Observed bank')}


def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def load(name):
    with (OUT/name).open(newline='') as f:yield from csv.DictReader(f)


def rows():
    section=sub=None
    for line in (OUT/'tables.md').read_text().splitlines():
        if line.startswith('## '):section=line[3:];sub=None
        elif line.startswith('### '):sub=line[4:]
        elif line.startswith('|') and section in HEADERS:
            rr=tuple(v.strip() for v in line.strip('|').split('|'))
            assert len(rr)==len(HEADERS[section])
            if rr[0]=='Law':assert rr==HEADERS[section]
            elif set(rr)!={'---'}:yield section,sub,rr


def indexed(name,axes):
    ds={}
    for r in load(name):
        if r['window']!='full':continue
        k=tuple(r[a] for a in axes);assert k not in ds
        ds[k]=r
    return ds


def checked_interval(export,x):
    assert len(x)==24 and int(export['n'])==24
    mean=statistics.mean(x);half=1.96*statistics.stdev(x)/math.sqrt(24)
    for name,value in [('mean',mean),('lo',mean-half),('hi',mean+half)]:
        assert abs(float(export[name])-value)<1e-9,(name,export,value)
    assert int(export['lower'])==sum(v < -1e-8 for v in x)
    assert int(export['tied'])==sum(abs(v)<=1e-8 for v in x)
    assert int(export['higher'])==sum(v > 1e-8 for v in x)
    # Use the source's precise binary64 for the prescribed final two-place rendering.
    a,b,c=[format(float(export[name]),'+.2f') for name in ('mean','lo','hi')]
    return f'{a} [{b}, {c}]'


def main():
    names=('factorial_intervals.csv','availability_comparisons.csv','feedback_bounds.csv')
    signed=json.loads((OUT/'mechanism_verification.json').read_text())
    assert signed['status']=='PASS' and json.loads((OUT/'mechanism_audit.json').read_text())['status']=='PASS'
    for name in names:assert digest(OUT/name)==signed['sha256'][name]
    facts=indexed(names[0],('law','scenario','delay','contrast','metric'))
    avail=indexed(names[1],('law','scenario','delay','policy','metric'))
    bound=defaultdict(dict)
    for r in load(names[2]):
        if (r['window'],r['delay'],r['metric'])!=('full','2','exclusive_hits'):continue
        bag=bound[r['law'],r['scenario'],r['support']];s=int(r['seed']);assert s not in bag
        bag[s]=tuple(float(r[k]) for k in ('low','latent','high'))
    scores={}
    for fname in ('seed_scores.csv','seed_decisions.csv'):
        for r in load(fname):
            if r['window']!='full' or r.get('schedule','exclusive')!='exclusive':continue
            p=scores.setdefault((r['law'],r['scenario'],r['delay'],int(r['seed']),r['policy']),{})
            if fname=='seed_scores.csv':p['joint']=float(r['joint'])
            else:p.update(exclusive_hits=float(r['hits']),exclusive_expected_hits=float(r['expected_hits']))
    seen=set();counts=Counter();cells=Counter()
    for sec,sub,row in rows():
        label,comp,*shown=row;law=LAWS[label]
        if sec.startswith('Ranking'):
            d={'Random outages, 2-block feedback':'2','Random outages, 1-block feedback':'1'}[sub]
            k=('factorial',law,d,comp);expect=[]
            for metric in ('exclusive_hits','exclusive_expected_hits','joint'):
                v=[math.fsum(w*scores[law,'random',d,s,p][metric] for p,w in WEIGHTS[comp].items()) for s in SEEDS]
                source=facts[law,'random',d,comp.replace(' ','_'),metric]
                expect.append(checked_interval(source,v))
            cells['interval_numbers']+=9
        elif sec.startswith('Losing'):
            sc=MASKS[comp];assert sc!='complete' and sub is None
            k=('availability',law,sc);expect=[]
            for p in ('cc','oo','bank_cc','bank_oo'):
                v=[scores[law,sc,'2',s,p]['exclusive_hits']-scores[law,'complete','2',s,p]['exclusive_hits'] for s in SEEDS]
                expect.append(checked_interval(avail[law,sc,'2',p,'exclusive_hits'],v))
            cells['interval_numbers']+=12
        else:
            sc=MASKS[comp];assert sub is None
            k=('bounds',law,sc);rr=bound[law,sc,'released_bits'];mm=bound[law,sc,'known_mask_rule']
            assert set(rr)==set(mm)==set(SEEDS)
            for s in SEEDS:
                low,truth,high=rr[s];nl,nt,nh=mm[s]
                assert low<=nl<=truth==nt<=nh<=high
                assert truth==scores[law,sc,'2',s,'oo']['exclusive_hits']-scores[law,sc,'2',s,'cc']['exclusive_hits']
            mean=lambda data,i:statistics.mean(data[s][i] for s in SEEDS)
            expect=[f'{mean(rr,1):.2f}',f'[{mean(rr,0):.2f}, {mean(rr,2):.2f}]',f'[{mean(mm,0):.2f}, {mean(mm,2):.2f}]']
            cells['bound_numbers']+=5
        assert k not in seen and shown==expect,(k,shown,expect)
        seen.add(k);counts[k[0]]+=1
    expected=set(itertools.product(('factorial',),LAWS.values(),('2','1'),WEIGHTS))
    expected.update(itertools.product(('availability',),LAWS.values(),set(MASKS.values())-{'complete'}))
    expected.update(itertools.product(('bounds',),LAWS.values(),MASKS.values()))
    assert seen==expected and sum(counts.values())==51 and sum(cells.values())==438
    receipt=dict(status='PASS',verified_rows=dict(counts),rows=sum(counts.values()),numeric_values=dict(cells),rounded_numbers=sum(cells.values()),
        paired_seeds=len(SEEDS),source_sha256=digest(Path(__file__)),file_sha256={n:digest(OUT/n) for n in
            ('tables.md',*names,'seed_scores.csv','seed_decisions.csv','mechanism_verification.json','mechanism_audit.json')},
        method='Read the rendered report independently. Recompute each paired contrast, interval and seed sign count. Bind each sharp bound to the identical latent hit difference before taking the 24-seed means. Compare every displayed cell, sign and decimal exactly.')
    (OUT/'mechanism_display_verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(dict(counts),dict(cells))


if __name__=='__main__':main()
