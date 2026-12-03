"""One-shot exact allowlist cleanup authorized by RESUME04, with retained evidence."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import gzip
import hashlib
import json
import os
import time

started = time.monotonic()
root = Path(__file__).resolve().parents[4]
base = root / 'research/continuous_20261012'
out = Path(__file__).resolve().parent

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def stat_identity(path):
    s = path.stat()
    return s.st_size, s.st_mtime_ns, s.st_ino

def free_bytes():
    s = os.statvfs(root)
    return s.f_bavail * s.f_frsize

assert not (base / 'STOP.json').exists()
assert json.loads((base / 'CONTROL.json').read_text())['mode'] == 'active'
review = base / 'reviews/CLEANUP04_INDEPENDENT_AUDIT.json'
review_sha = '6469ac9a712826f103d9b621fd2dca067205719bc5dcf42015731186b91774ff'
assert digest(review) == review_sha
manifest = out / 'TOOL_CACHE_REMOVAL_MANIFEST.json.gz'
result_path = out / 'TOOL_CACHE_REMOVAL_RESULT.json'
assert not manifest.exists() and not result_path.exists(), 'No blind repeat allowed'
formal = root / 'formal_verification_20261011'
runtime = formal / 'round4/complete_F10/RUNTIME_BINDINGS.json'
assert digest(runtime) == 'c22a2b1b3fbbf1646c2a0f051bac3bb0fb2c3ac415fe49129ee3d73afe0bc15d'
protected = {Path(r['path']).resolve() for r in json.loads(runtime.read_text())['identities']}
protected_before = {p: stat_identity(p) for p in protected}
toolchain = formal / 'toolchain/lean-4.34.1-darwin_aarch64'
assert (toolchain / 'bin/lean').is_file() and (toolchain / 'bin/leanchecker').is_file()
archive = formal / 'toolchain/downloads/lean-4.34.1-darwin_aarch64.tar.zst'
cache = formal / 'toolchain/mathlib-cache'
ir = formal / 'lean/.lake/build/ir'
c_before = {p: stat_identity(p) for p in ir.rglob('*.c')}
selected = [('lean_release_download', archive)]
selected += [('mathlib_download_archives', p) for p in sorted(cache.glob('*.ltar'))]
selected += [('project_generated_setup', p) for p in sorted(ir.rglob('*.setup.json'))]
assert len(selected) == 3553
free_before = free_bytes()
rows = []
for category, path in selected:
    assert path.is_file() and not path.is_symlink()
    assert path.resolve().is_relative_to(root) and path.resolve() not in protected
    s = path.stat()
    sha = digest(path)
    if category == 'lean_release_download':
        assert sha == '65f22a4f047738ec742667b3247e836a86ebf06eabc12655c3dee00637e37866'
    rows.append(dict(category=category, path=str(path.relative_to(root)), bytes=s.st_size,
                     allocated_bytes=s.st_blocks * 512, sha256=sha,
                     mtime_ns=s.st_mtime_ns, inode=s.st_ino))
assert sum(r['bytes'] for r in rows) == 1015925745
payload = dict(created_at_utc=datetime.now(timezone.utc).isoformat(),
               authorization='RESUME04', independent_review_sha256=review_sha, files=rows,
               restore=dict(lean_archive_url='https://github.com/leanprover/lean4/releases/download/v4.34.1/lean-4.34.1-darwin_aarch64.tar.zst',
                            lean_archive_sha256='65f22a4f047738ec742667b3247e836a86ebf06eabc12655c3dee00637e37866',
                            mathlib='Redownload cache archives for the retained pinned dependency manifests if needed; extracted objects remain.',
                            setup='Lake compileLeanModule regenerates setup JSON from ModuleSetup before compiler invocation.'),
               historical_inventories='Retained unchanged as historical observations; this manifest records later cleanup.')
with manifest.open('xb') as raw:
    with gzip.GzipFile(fileobj=raw, mode='wb', mtime=0) as compressed:
        compressed.write(json.dumps(payload, ensure_ascii=False, separators=(',', ':')).encode())
removed = []
errors = []
for row in rows:
    if (base / 'STOP.json').exists():
        errors.append('STOP appeared; no further deletion')
        break
    path = root / row['path']
    try:
        assert not path.is_symlink()
        assert stat_identity(path) == (row['bytes'], row['mtime_ns'], row['inode'])
        path.unlink()
        removed.append(row)
    except Exception as exc:
        errors.append(dict(path=row['path'], error=str(exc)))
protected_changed = [str(p) for p, old in protected_before.items() if not p.exists() or stat_identity(p) != old]
c_changed = [str(p) for p, old in c_before.items() if not p.exists() or stat_identity(p) != old]
free_after = free_bytes()
result = dict(completed_at_utc=datetime.now(timezone.utc).isoformat(),
              removed_files=len(removed), counts_by_class=dict(Counter(r['category'] for r in removed)),
              nominal_removed_bytes=sum(r['bytes'] for r in removed),
              nominal_allocated_bytes_removed=sum(r['allocated_bytes'] for r in removed),
              free_space_before=free_before, free_space_after=free_after,
              observed_free_space_delta=free_after-free_before,
              free_space_delta_note='Filesystem-wide observation includes concurrent activity and APFS behavior; not exact per-file attribution.',
              protected_runtime_identities=len(protected_before), protected_changed=protected_changed,
              retained_c_files=len(c_before), retained_c_changed=c_changed,
              cache_directory_preserved=cache.is_dir(),
              remaining_selected_files=sum((root / r['path']).exists() for r in rows),
              manifest=str(manifest.relative_to(root)), manifest_sha256=digest(manifest), errors=errors,
              helper_seconds=time.monotonic()-started)
result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
print(json.dumps(result, ensure_ascii=False, indent=2))
assert not errors and not protected_changed and not c_changed
