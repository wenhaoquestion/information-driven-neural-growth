"""Package the proposed pre-test resource amendment without adopting live code."""
from pathlib import Path
import datetime, hashlib, json, shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROJECT = ROOT.parents[1]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    control = PROJECT / 'research/continuous_20261012'
    assert not (control / 'STOP.json').exists()
    assert json.loads((control / 'CONTROL.json').read_text())['mode'] == 'active'
    assert not (ROOT / 'results/evaluation').exists()
    old = json.loads((HERE / 'original_v3/REVIEW_CLEARANCE.json').read_text())
    assert sha(ROOT / 'code/study.py') == old['signature']['sources'][str((ROOT / 'code/study.py').relative_to(PROJECT))]
    assert sha(ROOT / 'PROTOCOL.md') == old['signature']['protocol_sha256']
    signature = json.loads(json.dumps(old['signature']))
    signature['sources'][str((ROOT / 'code/study.py').relative_to(PROJECT))] = sha(HERE / 'study.py')
    signature['protocol_sha256'] = sha(HERE / 'PROTOCOL.md')
    signature['pretest_lineage_sha256'] = sha(ROOT / 'PRETEST_LINEAGE_v4.json')
    actual = {name: PROJECT / name for name in signature['sources']}
    actual[str((ROOT / 'code/study.py').relative_to(PROJECT))] = HERE / 'study.py'
    actual[str((ROOT / 'PROTOCOL.md').relative_to(PROJECT))] = HERE / 'PROTOCOL.md'
    paths = [ROOT / 'configs/satellite_split.json', ROOT / 'PRETEST_LINEAGE_v4.json',
             control / 'reviews/HB02_STORAGE_DECISION.json', HERE / 'original_v3/REVIEW_CLEARANCE.json',
             ROOT / 'pretest_snapshot_v3/MANIFEST.json']
    paths += [p for p in HERE.iterdir() if p.is_file() and p.suffix in ['.py', '.json', '.md']]
    paths += [p for p in (ROOT / 'review').iterdir() if p.is_file() and
              ('RESOURCE' in p.name or 'resource' in p.name or 'ledger' in p.name or p.name.startswith('audit_tune_'))]
    for p in paths:
        actual[str(p.relative_to(PROJECT))] = p
    snapshot = ROOT / 'pretest_snapshot_v4'
    assert not snapshot.exists()
    files = {}
    for name, source in sorted(actual.items()):
        target = snapshot / 'files' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        files[name] = sha(target)
        assert files[name] == sha(source)
    manifest = {'created_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'scope': 'Proposed resource and ledger-I/O amendment; live v3 not yet adopted/replaced; no official test decoding.',
        'signature': signature, 'files': files,
        'proposed_source_locations': {name: str(source.relative_to(PROJECT)) for name, source in actual.items() if PROJECT / name != source},
        'legacy_signature': old['signature'],
        'legacy_completed_stages': json.loads((ROOT / 'PRETEST_LINEAGE_v4.json').read_text())['completed_stages'],
        'new_task_training_trials_completed_before_amendment': 96,
        'test_previously_decoded': False,
        'changes_from_v3': 'Artifact capacity/preflight, exact legacy lineage, and full-byte-hash-invalidated compact receipt metadata cache. Numerical kernel, analyzer, cohorts, HPO decisions, work formulas, limits, primary criteria and test policy unchanged.'}
    out = snapshot / 'MANIFEST.json'
    out.write_text(json.dumps(manifest, indent=2))
    print(json.dumps({'manifest': str(out), 'sha256': sha(out), 'files': len(files), 'signature': signature}, indent=2))

if __name__ == '__main__':
    main()
