"""Declared Seattle calendar feature domain, independent of sensor data and time windows."""
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path

def domain():
    return [tuple(int(hour>=k) for k in range(1,24))+tuple(int(d==day) for d in range(3))
            for day in range(3) for hour in range(24)]

def certificate():
    inputs=domain()
    ids={};rows=[]
    for j,k in combinations(range(26),2):
        labels=[2*row[j]+row[k] for row in inputs]
        # Canonical labels encode the exact partition in natural domain order.
        names={};canonical=tuple(names.setdefault(value,len(names)) for value in labels)
        winner=ids.setdefault(canonical,(j,k))
        rows.append(dict(pair=[j,k],reachable=sorted(set(labels)),partition_representative=list(winner),ordered_hour_band=k<23))
    count={n:sum(len(v['reachable'])==n for v in rows) for n in (2,3,4)}
    return dict(width=26,order='weekday,Saturday,Sunday; hours 0 through 23 in each day type',
                states=inputs,raw_pairs=len(rows),projection_counts=count,unique_pair_partitions=len(ids),
                band_pairs=sum(v['ordered_hour_band'] for v in rows),pairs=rows)

if __name__=='__main__':
    p=Path(__file__).with_name('domain_certificate.json')
    data=json.dumps(certificate(),separators=(',',':'))+'\n'
    if p.exists():assert p.read_text()==data
    else:
        with p.open('x') as f:f.write(data)
