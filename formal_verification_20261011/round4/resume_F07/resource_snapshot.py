"""Charge each F07 command once and conservatively account for new artifact files."""
import json, hashlib
from pathlib import Path
from datetime import datetime, timezone

B = Path(__file__).resolve().parents[2]
O = Path(__file__).resolve().parent
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
admission = read(O/'ADMISSION.json')
charges = []
for folder, pattern in [('geometry','attempt_*/receipt.json'), ('model_bounds','attempt_*/RECEIPT.json')]:
    for p in sorted((O/folder).glob(pattern)):
        d = read(p)
        charges.append({'receipt': str(p.relative_to(B)), 'receipt_sha256': sha(p), 'command': d.get('command', d.get('argv')), 'elapsed_seconds': d['elapsed_seconds'], 'exit_code': d['exit_code'], 'source_unchanged': d.get('source_unchanged', d.get('source_unchanged_during_check')), 'module': d.get('module')})
for p in sorted((O/'unified').glob('build*/build_commands.json')):
    for i, d in enumerate(read(p)):
        charges.append({'receipt': str(p.relative_to(B)), 'command_index': i, 'command': d['command'], 'elapsed_seconds': d['elapsed_seconds'], 'exit_code': d['exit_code']})
for p in sorted((O/'unified').glob('replay_delta/commands.json')):
    for i,d in enumerate(read(p)):
        if 'leanchecker' not in d['command']:
            charges.append({'receipt':str(p.relative_to(B)),'command_index':i,'command':d['command'],'elapsed_seconds':d['elapsed_seconds'],'exit_code':d['exit_code']})
replay_path = B/'technical/kernel_replay.json'
replay = read(replay_path)
replay_receipts=list((O/'unified').glob('replay*/kernel_replay_receipt.json'))+[replay_path]
seen_replays=set()
for p in replay_receipts:
    d=read(p)
    identity=(d['started_utc'],d['cwd'],tuple(d['command']))
    if d['started_utc']>=admission['started_utc'] and identity not in seen_replays:
        seen_replays.add(identity)
        charges.append({'receipt':str(p.relative_to(B)),'receipt_sha256':sha(p),'command':d['command'],'elapsed_seconds':d['elapsed_seconds'],'exit_code':d['exit_code']})
used = sum(c['elapsed_seconds'] for c in charges)
started_ns = int(datetime.fromisoformat(admission['started_utc']).timestamp()*1e9)
baseline = read(O/'STORAGE_BASELINE.json')
paths = set(p for p in O.rglob('*') if p.is_file())
for relative in ['lean/.lake/build','lean/Project','technical','audit','proof_notes','scripts']:
    paths.update(p for p in (B/relative).rglob('*') if p.is_file() and p.stat().st_mtime_ns >= started_ns)
paths.update(p for p in (B/'round4').glob('*') if p.is_file() and p.stat().st_mtime_ns >= started_ns)
paths.update(p for p in (B/'lean').glob('*.lean') if p.is_file() and p.stat().st_mtime_ns >= started_ns)
prior_manifest=read(B/'round4/checkpoints/integrated_229_1025_R04_F06_20261013/MANIFEST.json')
prior_files={f['path']:f['sha256'] for f in prior_manifest['files']}
for folder in ['source_inputs','provenance']:
    for p in (B/folder).rglob('*'):
        if p.is_file() and (str(p.relative_to(B)) not in prior_files or sha(p)!=prior_files[str(p.relative_to(B))] or p.stat().st_mtime_ns>=started_ns):
            paths.add(p)
for directory in (B/'round4/checkpoints').glob('*F07*'):
    paths.update(p for p in directory.rglob('*') if p.is_file())
files = [{'path':str(p.relative_to(B)), 'logical_bytes':p.stat().st_size, 'allocated_bytes':p.stat().st_blocks*512} for p in sorted(paths)]
report = {
    'updated_utc': datetime.now(timezone.utc).isoformat(), 'task_id': admission['task_id'],
    'prior_command_wall_seconds': admission['prior_command_wall_seconds'],
    'current_command_wall_seconds': used, 'limit_seconds': admission['max_new_command_wall_seconds'],
    'remaining_seconds': admission['max_new_command_wall_seconds']-used,
    'commands':len(charges), 'successful_commands':sum(c['exit_code']==0 for c in charges),
    'failed_commands_retained':sum(c['exit_code']!=0 for c in charges), 'charges':charges,
    'storage':{'accounting':'All F07 work and checkpoint files, plus whole touched cache/source/technical/audit/mapping files since admission. st_blocks is the file allocation report; APFS clone sharing, compression, filesystem metadata and other overhead remain unknown. Logical bytes are charged conservatively as well. No negative netting against prior artifact sizes.',
      'files':len(files), 'logical_bytes':sum(f['logical_bytes'] for f in files), 'allocated_file_bytes':sum(f['allocated_bytes'] for f in files), 'new_artifact_limit_bytes':admission['new_artifact_physical_byte_limit'], 'metadata_and_final_closure_reserved_margin_bytes':16*1024**2, 'margin_scope':'Reserve for this snapshot serialization, external role-status/message/final receipts and unmeasured filesystem metadata; this is a reservation, not an asserted physical measurement.', 'unknown_overhead_is_zero':False, 'entries':files},
    'scope':'Recorded completed commands only; any currently running command must be reserved separately.',
    'procedural_incident':{'receipt':'round4/resume_F07/geometry/INCIDENT.json','scope':'First Geometry command reported success but overlapped the enriched check while its source changed; it supplies no final-source assurance. Both commands are fully charged. Later stable strict checks and the unified build supply partial source assurance. Both fresh F07 replay attempts timed out; no new source is promoted and the accepted baseline remains historical F06. Global worker count remained at most2 because Model had not started; local slot sequencing was violated and then locked.'},
    'max_compiler_workers':2, 'training_commands':0, 'paid_compute':False,
}
(O/'RESOURCE_SNAPSHOT.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['charges','storage']}))
print(json.dumps({k:v for k,v in report['storage'].items() if k!='entries'}))
assert used <= admission['max_new_command_wall_seconds']
assert max(report['storage']['logical_bytes'],report['storage']['allocated_file_bytes'])+report['storage']['metadata_and_final_closure_reserved_margin_bytes'] < admission['new_artifact_physical_byte_limit']
