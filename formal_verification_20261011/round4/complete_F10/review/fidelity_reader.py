#!/usr/bin/env python3
import time
START=time.monotonic()
import datetime, hashlib, json, sys
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
LEDGER=OUT/'FIDELITY_COMMAND_LEDGER.jsonl'
prior=[json.loads(line) for line in LEDGER.read_text().splitlines()] if LEDGER.exists() else []
assert sum(row['elapsed_monotonic_seconds'] for row in prior)<50
result='passed'
try:
    c=ROOT/'research/continuous_20261012'
    control=json.loads((c/'CONTROL.json').read_text())
    assert control['mode']=='active' and not any((c/n).exists() for n in ('STOP','STOP.json','STOP.md'))
    print('CONTROL',json.dumps({k:control.get(k) for k in ('mode','updated_at_utc')}))
    if sys.argv[1]=='anchors':
        import subprocess
        for name in sys.argv[2:]:
            p=ROOT/name
            print('FILE',name,'SHA256',hashlib.sha256(p.read_bytes()).hexdigest())
            subprocess.run(['rg','-n','^(noncomputable def|def|theorem|lemma)|^  \\(h|^    \\(h',str(p)],check=True)
    if sys.argv[1]=='accepted_types':
        data=json.loads((ROOT/'formal_verification_20261011/technical/verified_declarations.json').read_text())
        if isinstance(data,dict): data=data.get('declarations',data.get('theorems',[]))
        for row in data:
            if row.get('declaration') in sys.argv[2:]:
                print(json.dumps(row,ensure_ascii=False))
    if sys.argv[1]=='actual_types':
        W=OUT.parent
        actual=json.loads((W/'ACTUAL_DECLARATIONS.json').read_text())
        decls={d['declaration']:d for d in json.loads((W/'DECLARATIONS.json').read_text())}
        for row in actual:
            d=decls[row['declaration']]
            print(json.dumps({'declaration':row['declaration'],'kind':d['kind'],'type':row['actual_type'],**({'body':row['value']} if d['kind']=='def' else {})},ensure_ascii=False))
        registry=json.loads((ROOT/'formal_verification_20261011/audit/claim_registry.json').read_text())
        for claim in registry['claims']:
            if claim['id'] in ('F09-round4-B3','F09-round4-O1','F09-round4-O2'):
                lean=claim.get('lean',{})
                print('ACCEPTED_CLAIM',json.dumps({'id':claim['id'],'status':claim.get('status'),'lean_keys':list(lean),'module':lean.get('module'),'declaration':lean.get('declaration'),'compilation_status':lean.get('compilation_status'),'fidelity_status':claim.get('fidelity',{}).get('status')},ensure_ascii=False))
    for spec in ([] if sys.argv[1] in ('actual_types','anchors','accepted_types') else (sys.argv[2:] if sys.argv[1]=='json' else sys.argv[1:])):
        bits=spec.split('::'); p=ROOT/bits[0]
        if p.is_dir():
            print('DIRECTORY',bits[0], '\n'.join(x.name for x in sorted(p.iterdir())));continue
        raw=p.read_bytes();print('FILE',bits[0],'SHA256',hashlib.sha256(raw).hexdigest(),'BYTES',len(raw))
        if sys.argv[1]=='json':
            obj=json.loads(raw)
            if isinstance(obj,dict):
                for k,v in obj.items():
                    print(k,json.dumps({'count':len(v),'sample':v[:1] if isinstance(v,list) else list(v)[:10]})[:1600] if isinstance(v,(dict,list)) else json.dumps(v))
            else:print('LIST',len(obj),json.dumps(obj[:1])[:1800])
        else:
            lines=raw.decode().splitlines();a=int(bits[1]) if len(bits)>1 else 1;b=int(bits[2]) if len(bits)>2 else len(lines)
            print('\n'.join(f'{i}: {s}' for i,s in enumerate(lines,1) if a<=i<=b))
except BaseException:
    result='failed';raise
finally:
    elapsed=time.monotonic()-START
    row={'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'command':['python3',str(Path(__file__).resolve())]+sys.argv[1:],'elapsed_monotonic_seconds':elapsed,'cumulative_monotonic_seconds':sum(x['elapsed_monotonic_seconds'] for x in prior)+elapsed,'result':result,'compiler_checker_build_training_experiment_commands':0}
    with LEDGER.open('a') as stream:stream.write(json.dumps(row)+'\n')
    print('COMMAND_LEDGER',json.dumps(row))
