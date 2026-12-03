"""Hash source/protocol files only; never import/execute them or read trial data."""
from pathlib import Path
import hashlib
import json
import time
from datetime import datetime, timezone

started = time.perf_counter()
root = Path(__file__).resolve().parents[3]
out = Path(__file__).resolve().parent
e07 = root/'experiment_line_20261011/round4/adapter_witness_bridge_v1'
sha = lambda raw: hashlib.sha256(raw).hexdigest()
expected_top = {
 'MANIFEST.json':'4b4d8df8812857123f66f746e8fbb48ff3d2c44f74b3fe14fc86c1130d3f47c2',
 'SOURCE_FREEZE.json':'efa11b743e3649babff035b99f1bb40a7a37a3964dbea397fd7a62de492cc466'}
checks = []
for name, expected in expected_top.items():
    raw = (e07/name).read_bytes()
    checks.append(dict(path=str((e07/name).relative_to(root)), bytes=len(raw), sha256=sha(raw), expected_sha256=expected, match=sha(raw)==expected))
freeze = json.loads((e07/'SOURCE_FREEZE.json').read_text())
for path, expected in freeze['source_sha256'].items():
    p = Path(path)
    if p.suffix != '.py' or not p.is_relative_to(root):
        raise ValueError('Only project Python source may be hashed')
    raw = p.read_bytes()
    checks.append(dict(path=str(p.relative_to(root)),bytes=len(raw),sha256=sha(raw),expected_sha256=expected,
                       expected_bytes=freeze['source_bytes'][path],match=sha(raw)==expected and len(raw)==freeze['source_bytes'][path]))
manifest = json.loads((e07/'MANIFEST.json').read_text())
for name in ('NEXT_BATCH_PLAN.md','NEXT_BATCH_PLAN.json','SOURCE_DELTA.md','SOURCE_DELTA_COUNTS.json'):
    raw = (e07/name).read_bytes(); expected=manifest['files'][name]
    checks.append(dict(path=str((e07/name).relative_to(root)),bytes=len(raw),sha256=sha(raw),expected_sha256=expected['sha256'],match=sha(raw)==expected['sha256'] and len(raw)==expected['bytes']))
protocols = []
for path in ('experiment_line_20261011/round4/cost_contract/DEVELOPMENT_PROTOCOL_v1.md',
 'experiment_line_20261011/round4/cost_contract/revisions/r1/DEVELOPMENT_PROTOCOL_ADDENDUM_R1.md'):
    raw=(root/path).read_bytes(); protocols.append(dict(path=path,bytes=len(raw),sha256=sha(raw)))
control_root=root/'research/continuous_20261012'
control=json.loads((control_root/'CONTROL.json').read_text())
result=dict(schema='E07-feasibility-source-pins-v1',at_utc=datetime.now(timezone.utc).isoformat(),checks=checks,
            all_expected_pins_match=all(c['match'] for c in checks),protocol_sources=protocols,
            control=dict(mode=control['mode'],updated_at_utc=control['updated_at_utc'],stop_present=(control_root/'STOP.json').exists()),
            raw_source_bytes_hashed=sum(c['bytes'] for c in checks)+sum(c['bytes'] for c in protocols),
            helper_elapsed_seconds=time.perf_counter()-started,
            target_imports=0,target_execution=False,payload_reads=0)
(out/'SOURCE_PINS.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:result[k] for k in ('all_expected_pins_match','control','raw_source_bytes_hashed','helper_elapsed_seconds')}))
if not result['all_expected_pins_match'] or control['mode']!='active' or result['control']['stop_present']:
    raise SystemExit(2)
