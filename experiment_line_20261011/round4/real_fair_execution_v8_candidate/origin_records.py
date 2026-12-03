"""Retain complete checked import origins outside bounded summary reports."""
from pathlib import Path
import hashlib
import json
import re
from runtime_contract import canonical, need, read, pin
ORIGIN_BYTES = 2*1024**2
MAX_ROWS = 2048

def _path(aggregate, kind):
    need(kind in ('LEARNER','AUDIT'),'origin component')
    return Path(aggregate)/('NUMERIC_ORIGINS_'+kind+'.json')

def _rows(rows, manifest):
    need(type(rows) is list and len(rows)<=MAX_ROWS,'origin row count')
    seen=set()
    for row in rows:
        need(type(row) is dict and set(row)=={'module','path','sha256'},'origin row schema')
        name=row['module'];path=row['path'];sha=row['sha256']
        need(type(name) is str and len(name)<=256 and name.isascii() and
             re.fullmatch(r'numpy(?:\.[A-Za-z_][A-Za-z_0-9]*)*',name) is not None,'origin module name')
        need(name not in seen,'duplicate origin module');seen.add(name)
        need(type(path) is str and path in manifest['files'] and
             manifest['files'][path]['sha256']==sha,'origin manifest binding')
    return rows

def save_origins(budget, aggregate, kind, rows, manifest_pin):
    manifest=pin(manifest_pin)
    value={'schema':'E16-numeric-origins-v1','component':kind,'runtime_dependencies':manifest_pin,
           'rows':_rows(rows,manifest)}
    raw=canonical(value);need(len(raw)<=ORIGIN_BYTES,'full origins byte envelope')
    path=_path(aggregate,kind);budget.write_bytes(path,raw)
    need(read(path,ORIGIN_BYTES)==raw,'origins retained readback differs')
    return {'path':str(path),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'count':len(rows)}

def verify_origins(receipt, aggregate, kind, manifest_pin):
    need(type(receipt) is dict and set(receipt)=={'path','sha256','bytes','count'},'origin receipt schema')
    path=_path(aggregate,kind);need(receipt['path']==str(path),'origin retained path')
    raw=read(path,ORIGIN_BYTES)
    need(len(raw)==receipt['bytes'] and hashlib.sha256(raw).hexdigest()==receipt['sha256'],'origin receipt bytes')
    # The canonical byte readback prevents duplicate keys from being accepted.
    value=json.loads(raw);need(canonical(value)==raw,'origin canonical form')
    need(type(value) is dict and set(value)=={'schema','component','runtime_dependencies','rows'} and
         value['schema']=='E16-numeric-origins-v1' and value['component']==kind and
         value['runtime_dependencies']==manifest_pin,'origin artifact identity')
    rows=_rows(value['rows'],pin(manifest_pin));need(len(rows)==receipt['count'],'origin row receipt count')
    return dict(receipt)
