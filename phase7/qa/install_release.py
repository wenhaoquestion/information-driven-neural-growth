"""Install only the completed new Phase 7; preserve every protected source file."""
from pathlib import Path
import datetime, hashlib, json, shutil, subprocess, sys

stage = Path(__file__).resolve().parents[1]
project = Path('/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应')
dest = project / 'phase7'
stamp = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def write_new(path, obj):
    with path.open('x') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')

assert project.is_dir() and not project.is_symlink()
baseline = json.loads((stage/'qa/preexisting_manifest.json').read_text())['files']

def verify_original():
    return [s for s,v in baseline.items()
            if not (project/s).is_file() or (project/s).stat().st_size != v['bytes']
            or sha(project/s) != v['sha256']]

before = verify_original()
assert not before, 'Protected files changed; do not overwrite: '+repr(before)
if dest.exists():
    assert dest.is_dir() and not dest.is_symlink()
    if any(dest.iterdir()):
        dest = dest / ('theory_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d_%H%M%S'))
        dest.mkdir(exist_ok=False)
else:
    dest.mkdir(exist_ok=False)

files = {}
for p in sorted(stage.rglob('*')):
    assert not p.is_symlink(), 'No symlinks in release: '+str(p)
    if not p.is_file():
        continue
    rel = p.relative_to(stage).as_posix()
    if rel in ['qa/release_manifest.json', 'qa/source_install_receipt.json']:
        continue
    files[rel] = {'bytes':p.stat().st_size, 'sha256':sha(p)}
manifest = {
    'frozen_utc':stamp(), 'stage':str(stage), 'destination':str(dest),
    'files':files, 'file_count':len(files),
    'total_bytes':sum(v['bytes'] for v in files.values()),
    'excluded_from_manifest':['qa/release_manifest.json (self)',
                              'qa/source_install_receipt.json (post-copy verification)'],
    'statement':'All research writers stopped before snapshot. Existing content is never replaced.'}
write_new(stage/'qa/release_manifest.json', manifest)
copy_paths = list(files)+['qa/release_manifest.json']
for rel in copy_paths:
    src, dst = stage/rel, dest/rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    with src.open('rb') as source, dst.open('xb') as target:
        shutil.copyfileobj(source, target, 1024*1024)
    shutil.copystat(src, dst, follow_symlinks=False)

delivery = json.loads((stage/'qa/library_delivery.json').read_text())
helper = stage.parent/'tmp/phase7_library_helpers/library_file_transfer.py'
xattr_issues = []
for item in delivery['reports']+[delivery['bundle']]:
    rel = Path(item['local_path']).relative_to(stage)
    record = item['record']
    result = subprocess.run(
        [sys.executable,str(helper),'apply-xattrs',str(dest/rel),record['library_file_id']],
        input=json.dumps(record.get('xattrs',[])),text=True,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if result.returncode:
        xattr_issues.append({'path':str(rel),'error':result.stderr})

for rel in copy_paths:
    expected = sha(stage/rel) if rel == 'qa/release_manifest.json' else files[rel]['sha256']
    assert sha(dest/rel) == expected and sha(stage/rel) == expected, 'Byte mismatch: '+rel
after = verify_original()
assert not after, 'Protected source drift during copy: '+repr(after)
receipt = {
    'verified_utc':stamp(), 'stage':str(stage), 'installed_directory':str(dest),
    'copied_files_with_hash_verification':len(copy_paths),
    'release_manifest_sha256':sha(stage/'qa/release_manifest.json'),
    'release_manifest_file_count':manifest['file_count'],
    'release_manifest_bytes':manifest['total_bytes'],
    'all_copied_file_hashes_match':True, 'source_stage_files_unchanged':True,
    'preexisting_files_checked':len(baseline), 'preexisting_files_changed':after,
    'non_replacing_copy':True, 'original_staging_preserved':True,
    'xattr_copy_issues':xattr_issues,
    'receipt_note':'Identical receipt added after byte verification; excluded from its own inventory.'}
write_new(stage/'qa/source_install_receipt.json',receipt)
write_new(dest/'qa/source_install_receipt.json',receipt)
assert sha(stage/'qa/source_install_receipt.json') == sha(dest/'qa/source_install_receipt.json')
print(json.dumps(receipt,ensure_ascii=False))
