"""Read-only byte comparisons of frozen predecessor files."""
from pathlib import Path
import hashlib,json,datetime
r=Path(__file__).resolve().parents[1];w=r.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=json.loads((r/'qa/preexisting_project_manifest.json').read_text())
stage=json.loads((r/'qa/frozen_staging_manifest.json').read_text())
def check(root,rows):
    return [x['path'] for x in rows if not (root/x['path']).is_file() or sha(root/x['path'])!=x['sha256']]
bad=check(Path(base['project']),base['files']);badstage=check(w,stage['files'])
protocol=json.loads((r/'qa/protocol_freeze.json').read_text())
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'source_project':base['project'],'preexisting_project_files_checked':len(base['files']),
        'changed_project_files':bad,'frozen_staging_files_checked':len(stage['files']),
        'changed_staging_files':badstage,
        'protocol_sha256':sha(r/'PROTOCOL.json'),
        'protocol_expected_sha256':'5aa63316adfbe992577bdac4c0aca428b452bb470b76a801c5a0b795ba00175b',
        'all_unchanged':not bad and not badstage}
assert result['protocol_sha256']==result['protocol_expected_sha256']
assert result['all_unchanged'],result
(r/'qa/FINAL_INTEGRITY.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False))
