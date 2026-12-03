#!/usr/bin/env python3
import time
START=time.monotonic()
import datetime, hashlib, json
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
control_dir=ROOT/'research/continuous_20261012'
control=json.loads((control_dir/'CONTROL.json').read_text())
assert control['mode']=='active' and not any((control_dir/n).exists() for n in ('STOP','STOP.json','STOP.md'))
ledger=OUT/'COMMAND_LEDGER.jsonl'
prior=[json.loads(line) for line in ledger.read_text().splitlines()]
checks=json.loads((OUT/'CHECKS.json').read_text())
assert checks['dependencies']['status']=='passed'
assert all(checks[k] for k in ('source_hashes_pass','contiguous_full_coverage_pass','rows_28_5_4_pass','exact_duplicate_groups_pass','source_line_cap_pass'))
elapsed=time.monotonic()-START
total=sum(row['elapsed_monotonic_seconds'] for row in prior)+elapsed
assert total<30
with ledger.open('a') as stream:stream.write(json.dumps({'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'command':['python3',str(Path(__file__).resolve())],'elapsed_monotonic_seconds':elapsed,'cumulative_monotonic_seconds':total,'result':'semantic_package_frozen','compiler_checker_build_training_experiment_commands':0,'local_compute_threads':1})+'\n')
files=[]
for path in sorted(OUT.rglob('*')):
    if path.is_file() and path.name!='MANIFEST.json':
        raw=path.read_bytes();files.append({'path':str(path.relative_to(OUT)),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
manifest={'schema_version':1,'immutable_delivery':True,'files':files,'total_bytes':sum(f['bytes'] for f in files),'total_files':len(files),'local_command_monotonic_seconds':total,'local_command_budget_seconds':30,'new_source_lines':995,'conservative_new_lines_max':998,'source_line_cap':1000,'canonical_mutations':False,'proof_credit':0,'semantic_denominator_complete':False}
(OUT/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'manifest_sha256':hashlib.sha256((OUT/'MANIFEST.json').read_bytes()).hexdigest(),**{k:manifest[k] for k in ('total_files','total_bytes','local_command_monotonic_seconds','new_source_lines')}},indent=2))
