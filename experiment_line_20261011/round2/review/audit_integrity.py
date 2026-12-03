"""Read-only verification of inherited manifest and new data-provenance manifest."""
import hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[2];HERE=pathlib.Path(__file__).resolve().parent
results=[]
for folder in [ROOT, HERE.parent/'data_provenance']:
    manifest=folder/'SHA256SUMS.json'
    if manifest.exists():rows=json.loads(manifest.read_text())
    else:
        manifest=folder/'SHA256SUMS';rows={line.split(maxsplit=1)[1]:line.split(maxsplit=1)[0] for line in manifest.read_text().splitlines()}
    mismatch=[]
    for name,expected in rows.items():
        actual=hashlib.sha256((folder/name).read_bytes()).hexdigest()
        if actual!=expected:mismatch.append(name)
    results.append(dict(manifest=str(manifest.relative_to(ROOT)),manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest(),checked=len(rows),mismatches=mismatch))
(HERE/'integrity_audit.json').write_text(json.dumps(results,indent=2))
assert all(not r['mismatches'] for r in results)
print(json.dumps(results,indent=2))
