"""Rebuild every structural event table for one full original seed using the corrected reader."""
import csv
from collections import Counter
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import tempfile
import structure as s


def main():
    law,delay,seed='band',2,92501
    with gzip.open(s.OUT/'band_d2.jsonl.gz','rt') as event:
        source=next(text for text in event if json.loads(text)['seed']==seed)
    with tempfile.TemporaryDirectory() as tmp:
        f,maximum,price=s.cohort_row((law,delay,seed,source,str(s.OUT/'band_d2.npz'),tmp))
        expected={name:[] for name in s.NAMES}
        with gzip.open(f,'rt') as out:
            for line in out:
                name,row=json.loads(line)
                expected[name].append({key:'' if value is None else str(value) for key,value in row.items()})
        n={}
        for name,rows in expected.items():
            def take(row):
                return row['law']==law and row['delay']==str(delay) and row['seed']==str(seed)
            actual=(q for q in s.records(name) if take(q))
            for i,(a,b) in enumerate(zip(actual,rows,strict=True)):assert a==b,(name,i,{k:(a[k],b[k]) for k in a if a[k]!=b[k]})
            n[name]=len(rows)
    record=dict(status='PASS',law=law,delay=delay,seed=seed,rows=n,maximum_repricing_error=price,maximum_cube_error=maximum,
                structure_sha256=hashlib.sha256(Path(s.__file__).read_bytes()).hexdigest())
    (s.OUT/'structure_rebuild_verification.json').write_text(json.dumps(record,indent=2)+'\n')
    print(record)


if __name__=='__main__':main()
