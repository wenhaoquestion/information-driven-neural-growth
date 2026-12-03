"""Recheck immutable existing project and staging files; write a new receipt."""
from pathlib import Path
import hashlib,json,datetime
r=Path(__file__).resolve().parents[1]
b=json.loads((r/'qa/BASELINE.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def differences(root,rows):
    return [x['path'] for x in rows if not (root/x['path']).is_file() or sha(root/x['path'])!=x['sha256']]
source=differences(Path(b['source_project']),b['source_files'])
stage=differences(Path(b['workspace']),b['staging_files'])
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'source_files_checked':b['source_count'],'source_changes':source,
        'staging_files_checked':b['staging_count'],'staging_changes':stage,
        'all_unchanged':not source and not stage}
assert result['all_unchanged'],result
(r/'qa/FINAL_INTEGRITY.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
