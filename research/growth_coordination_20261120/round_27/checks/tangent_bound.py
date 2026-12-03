"""Upper-bound unearned g-valued gain beyond casewise protection, without running a solver."""
import csv
import gzip
import json
from itertools import groupby
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
E=np.log1p(.05)


def price(q,g):
    k=max(1,len(q)//10)
    adverse=np.where(g>=q,1.-q,q)
    target=np.where(g>=q,1.-g,g)
    raw=np.maximum(0.,np.log(adverse/target))
    c0=np.minimum(E,raw)
    chosen=np.where(raw<=E,target,adverse*np.exp(-E))
    v=np.maximum(0.,(chosen-target)/(1.-chosen))
    primal_gap=np.sum(target*np.log(target/chosen)+(1.-target)*np.log((1.-target)/(1.-chosen)))
    max_raw=np.sort(raw)[-k:].sum()
    # Relax the individual upper bounds in the linearized improvement.
    tangent=E*max(0.,k*v.max()-v.sum())
    return dict(issues=1,zero_motion=int(np.array_equal(q,g)),raw_feasible=int(max_raw<=k*E),
                case_optimal=int(k*v.max()<=v.sum()),proxy_room_upper=float(max(0.,min(tangent,primal_gap))),
                raw_proxy_gap=float(max(0.,primal_gap)))


def summarize(rows):
    return {k:sum(r[k] for r in rows) for k in rows[0]}


def controlled():
    src=BASE/'round_25/prototype/results'
    meta=json.loads((src/'controlled.json').read_bytes())
    modes=meta['policies']
    results={}
    for stem,desc in meta['conditions'].items():
        rows=[]
        with np.load(src/desc['archive']) as archive:
            for seed in meta['seeds']:
                pp=archive[f'seed_{seed}_a_probabilities']
                rows.extend(price(q,g) for q,g in zip(pp[modes.index('bank'),24:],pp[modes.index('domain_direct'),24:]))
        results[stem]=summarize(rows)
    return results


def field():
    files={'broadway_2019':BASE/'round_26/evaluation/broadway_2019/native/panels.csv.gz',
           'broadway_2017':BASE/'round_25/evaluation/broadway/panels.csv.gz','fremont_2015':BASE/'round_25/evaluation/fremont/panels.csv.gz'}
    result={}
    for site,path in files.items():
        buckets={}
        with gzip.open(path,'rt') as fp:
            source=(r for r in csv.DictReader(fp) if r['phase']=='scored')
            for (clock,issue),group in groupby(source,lambda r:(r['clock'],r['block'])):
                rows=list(group);q,g=(np.array([float(r[k]) for r in rows]) for k in ('m_bank','m_domain_direct'))
                buckets.setdefault(clock,[]).append(price(q,g))
        for clock,rows in buckets.items():
            assert len(rows)==24
            result[site+'/'+clock]=summarize(rows)
    return result


if __name__=='__main__':
    r=dict(controlled=controlled(),field=field())
    (HERE/'tangent_bound.json').write_text(json.dumps(r,indent=2)+'\n')
    print(r)
