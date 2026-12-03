"""Independently reconcile registered totals including zero, signed and class-specific gains."""
import csv
import gzip
import math
import json
from pathlib import Path
from collections import defaultdict
import numpy as np
from release import HERE,doc,dump,sha

OUT=HERE/'results'


def stream(name):
    path=OUT/name
    with (gzip.open if name.endswith('.gz') else open)(path,'rt',newline='') as f:
        yield from csv.DictReader(f)


def same(x,y,error,key,tol):
    d=abs(float(x)-float(y))
    error[key]=max(error[key],d)
    assert d<=tol,(key,x,y,d)


def main():
    tab=doc(OUT/'primary.json');v=doc(OUT/'valuation.json')['stems'];errors=defaultdict(float)
    records={(r['stem'],r['seed']):r for r in stream('valuation_seeds.csv')}
    deltas={(r['law']+'_d'+r['delay'],r['seed']):r for r in stream('primary_seeds.csv')}
    assert len(records)==len(deltas)==96 and set(records)==set(deltas)
    for k,x in deltas.items():
        actual=records[k]
        assert int(x['n'])==int(actual['n'])
        for m,field in [('a_loss','menu_minus_allocator_held_actual'),('expected_a_loss','menu_minus_allocator_held_expected'),
                        ('zero_loss','held_quiet_actual'),('one_loss','held_busy_actual')]:
            same(x[m],actual[field],errors,'direct_signed_vs_absolute_difference',5e-11)
        same(float(x['zero_loss'])+float(x['one_loss']),x['a_loss'],errors,'realized_class_sum',5e-11)
        same(float(x['expected_zero_loss'])+float(x['expected_one_loss']),x['expected_a_loss'],errors,'expected_class_sum',5e-11)
    comparisons=0
    for r in stream('paired_intervals.csv.gz'):
        if r['frame'] not in ('held','all'):continue
        stem=r['law']+'_d'+r['delay']
        vals=tab[stem]['phases'][r['window']+'_'+r['frame']]
        pair=r['reference']+'_minus_'+r['policy']
        if pair not in vals or r['metric'] not in vals[pair]:continue
        x=vals[pair][r['metric']]
        for k in ('mean','low','high','sd'):
            same(r[k],x[k],errors,'interval_summary',5e-11)
        for k in ('wins','ties','losses'):assert int(r[k])==x[k]
        comparisons+=1
    assert comparisons>=4*6*2*8*3
    for st,p in tab.items():
        n=sum(int(x['n']) for (k,_),x in records.items() if k==st)
        same(n,p['held'],errors,'denominator',0)
        ro=p['phases']['full_held']['menu_minus_allocator']
        init=v[st]['means']
        same(ro['expected_a_loss']['mean'],init['menu_minus_allocator_held_expected'],errors,'expected_held',2e-11)
        same(ro['a_loss']['mean'],init['menu_minus_allocator_held_actual'],errors,'measured_held',2e-11)
        hosted=p['phases']['full_all']['menu_minus_oracle']['expected_a_loss']['mean']
        same(hosted,init['menu_minus_oracle_all_expected'],errors,'oracle_expected',2e-10)
        same(p['summary']['realized_per_held'],v[st]['held']['observed']['mean'],errors,'target_rate',2e-13)
        assert init['menu_minus_oracle_all_expected_upper']>=init['menu_minus_oracle_all_expected']-5e-11
    dump(HERE/'reports_verification.json',dict(status='PASS',paired_seeds=len(records),matched_interval_rows=comparisons,errors=errors,
                 inputs={p.name:sha(p) for p in [OUT/n for n in ('controlled.json','valuation.json','primary.json','valuation_seeds.csv',
                 'primary_seeds.csv','paired_intervals.csv.gz','tables.md')]},checker=sha(Path(__file__))))


if __name__=='__main__':
    main()
