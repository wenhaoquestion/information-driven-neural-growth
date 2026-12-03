"""One bounded source/metadata audit. Never import or run inspected software.

No dataset, checkpoint, NPZ, NPY, archive member or model payload is read.
Only selected text, manifest metadata and prior theory text are accessed.
"""
import ast
from collections import Counter
from datetime import datetime, timezone
import difflib
import hashlib
import json
from pathlib import Path
import time

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
OWNER = PROJECT / 'experiment_line_20261011/round4/adapter'
PRIOR = HERE.parent / 'adapter_cost_review'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read_text(path):
    assert path.suffix in ('.py', '.md', '.json', '.patch', '.log'), path
    return path.read_bytes()


def main():
    start = time.perf_counter()
    control_dir = PROJECT / 'research/continuous_20261012'
    control_raw = read_text(control_dir / 'CONTROL.json')
    assert json.loads(control_raw)['mode'] == 'active'
    assert not list(control_dir.glob('STOP*'))
    output = HERE / 'SOURCE_METADATA_AUDIT.json'
    assert not output.exists(), 'Do not replace a saved review run'
    identities = {
        'MANIFEST_E03_v1.json': 'ba0785c0623b6fba844c1dcf49d018104d4140e11c668fc2034779f2224d12aa',
        'MANIFEST_HB08_ADDENDUM.json': 'b547d30c2faa53fb08d23ba3b7b3f65d79cf4d7b50199433bc1b29856b8c7865',
    }
    manifests = {}
    for name, expected in identities.items():
        raw = read_text(OWNER / name)
        assert sha(raw) == expected
        assert raw == read_text(HERE / 'source' / name)
        manifests[name] = json.loads(raw)
    base = manifests['MANIFEST_E03_v1.json']
    assert len(base['files']) == base['file_count'] == 10580
    selected = []
    for path in sorted((HERE / 'source').rglob('*')):
        if not path.is_file():
            continue
        rel = str(path.relative_to(HERE / 'source'))
        raw = read_text(path)
        assert raw == read_text(OWNER / rel), rel
        memberships = [name for name, m in manifests.items() if m['files'].get(rel) == sha(raw)]
        assert memberships or identities.get(rel) == sha(raw), rel
        selected.append({'path': rel, 'sha256': sha(raw), 'bytes': len(raw), 'manifest_memberships': memberships})
    supplements = []
    for rel in ('freeze_package.py', 'check_runs/attempt_1791877080748174000/source_snapshot/README.md'):
        raw = read_text(OWNER / rel)
        assert base['files'][rel] == sha(raw)
        dest = HERE / 'evidence' / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        assert not dest.exists()
        dest.write_bytes(raw)
        supplements.append({'path': str(dest.relative_to(HERE)), 'owner_path': rel, 'sha256': sha(raw), 'bytes': len(raw)})
    old_readme = (HERE / 'evidence/check_runs/attempt_1791877080748174000/source_snapshot/README.md').read_text()
    new_readme = (HERE / 'source/README.md').read_text()
    (HERE / 'evidence/README_AFTER_FOCUSED.patch').write_text(''.join(difflib.unified_diff(old_readme.splitlines(True), new_readme.splitlines(True), fromfile='focused_admission/README.md', tofile='frozen_final/README.md')))
    deltas = {}
    for stem in ('engine', 'durability'):
        old = (PRIOR / 'delta_01' / (stem + '.py')).read_text()
        new = (HERE / 'source' / (stem + '.py')).read_text()
        actual = list(difflib.unified_diff(old.splitlines(True), new.splitlines(True)))
        patch = (HERE / 'source' / ('HB08_' + stem.upper() + '_DELTA.patch')).read_text().splitlines(True)
        assert actual[2:] == patch[2:], stem
        deltas[stem] = {'baseline_sha256': sha(old.encode()), 'final_sha256': sha(new.encode()), 'exact_patch_body_matches': True}
    unchanged = {}
    for name in ('costs.py', 'numerics.py'):
        raw = read_text(HERE / 'source' / name)
        assert raw == read_text(PRIOR / 'delta_01' / name)
        unchanged[name] = sha(raw)
    def numerical_calls(path):
        tree = ast.parse(path.read_text())
        return Counter(ast.dump(n, include_attributes=False) for n in ast.walk(tree)
                       if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                       and isinstance(n.func.value, ast.Name) and n.func.value.id == 'num')
    old_calls = numerical_calls(PRIOR / 'delta_01/engine.py')
    new_calls = numerical_calls(HERE / 'source/engine.py')
    assert old_calls == new_calls
    bindings = json.loads((HERE / 'FOCUSED_SOURCE_BINDINGS.json').read_text())['source_files']
    py = [x for x in bindings if x['source'].endswith('.py')]
    assert len(py) == 10 and all(x['same_as_focused_admission'] for x in py)
    mismatches = [x for x in bindings if not x['same_as_focused_admission']]
    assert len(mismatches) == 1 and mismatches[0]['source'].endswith('/README.md')
    attempt = HERE / 'source/check_runs/attempt_1791877080748174000'
    result = json.loads((attempt / 'test_result.json').read_text())
    assert result == {'tests_run': 71, 'success': True, 'failures': 0, 'errors': 0, 'skipped': 0}
    console = (attempt / 'console.log').read_text()
    assert 'Ran 71 tests' in console and '\nOK\n' in console
    ledger = json.loads((HERE / 'source/RESOURCE_LEDGER.json').read_text())
    seconds = sum(a['elapsed_seconds'] for a in ledger['attempts'])
    combined = seconds + ledger['retained_candidate_byte_audit_seconds']
    assert abs(seconds - ledger['measured_numerical_batch_seconds']) < 1e-10
    assert abs(combined - ledger['conservative_diagnostic_seconds_including_byte_audit']) < 1e-10
    assert combined < ledger['limit_seconds'] == 600
    prior_raw = read_text(PRIOR / 'MANIFEST_v1.json')
    assert sha(prior_raw) == '0be2d6df5575fe8c9ee73690ca67ab45ce00979558e0bc0fe7ea2e4372c40908'
    prior_manifest = json.loads(prior_raw)
    prior_files = prior_manifest['files']
    for rel, expected in prior_files.items():
        assert sha(read_text(PRIOR / rel)) == expected, rel
    report = {
        'review_id': 'R04-E03-COST-T01-FINAL-DELTA-01', 'at_utc': datetime.now(timezone.utc).isoformat(),
        'status': 'pass', 'control_sha256': sha(control_raw), 'root_STOP_absent': True,
        'manifest_identities': identities, 'base_member_count_metadata': 10580,
        'base_bound_bytes_owner_manifest_metadata': base['bound_bytes'], 'all_base_payloads_rehashed': False,
        'selected_text_files': selected, 'selected_text_file_count': len(selected), 'supplements': supplements,
        'exact_deltas': deltas, 'byte_identical_to_prior_delta': unchanged,
        'num_call_AST_multiset_identical': True, 'num_call_AST_occurrences': sum(new_calls.values()),
        'AST_limit': 'Equal expressions/multiplicity only; control flow and invariants manually reviewed separately.',
        'focused_executable_bindings_match': 10, 'focused_total_source_bindings': len(bindings),
        'focused_prose_exception': 'README.md changed after the focused run; exact diff retained.',
        'owner_focused_receipt_tests': 71, 'owner_measured_numerical_batch_seconds': seconds,
        'owner_diagnostics_plus_byte_audit_seconds': combined,
        'owner_measurements_are_new_reviewer_execution': False,
        'prior_theory_bound_files_reverified': len(prior_files), 'prior_theory_manifest_sha256': sha(prior_raw),
        'new_owner_tests_or_scalar_history_runs': 0, 'new_learner_imports': 0,
        'new_model_archive_array_data_prediction_reads': 0, 'new_training_or_optimizer_calls': 0,
        'wall_seconds': time.perf_counter() - start,
    }
    assert json.loads(read_text(control_dir / 'CONTROL.json'))['mode'] == 'active'
    assert not list(control_dir.glob('STOP*'))
    output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status','selected_text_file_count','num_call_AST_occurrences','prior_theory_bound_files_reverified','wall_seconds')}, indent=2))


if __name__ == '__main__':
    main()
