"""Source/AST/receipt metadata only: never import or execute reviewed code."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import ast
import difflib
import hashlib
import json
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OWNER = ROOT / 'experiment_line_20261011/round4/adapter_io_v2'
OLD = HERE.parent / 'adapter_final_delta_review'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def guard():
    p = ROOT / 'research/continuous_20261012'
    c = json.loads((p / 'CONTROL.json').read_text())
    assert c['mode'] == 'active' and c['new_dispatch_allowed']
    assert not list(p.glob('STOP*'))
    return sha((p / 'CONTROL.json').read_bytes())


def main():
    start = time.perf_counter()
    control_hash = guard()
    output = HERE / 'SOURCE_METADATA_AUDIT.json'
    assert not output.exists()
    raw = (OWNER / 'MANIFEST_v1.json').read_bytes()
    assert sha(raw) == '231cd5b45deacd89d4638d28817a5dc566dd2a9106c282c869598731d4b4bd36'
    m = json.loads(raw)
    members = {r['path']: r for r in m['files']}
    assert len(members) == m['member_count'] == 3392
    intake = json.loads((HERE / 'INTAKE.json').read_text())
    for row in intake['selected_text_files']:
        n = row['path']
        saved = (HERE / 'source' / n).read_bytes()
        assert sha(saved) == row['sha256'] == members[n]['sha256']
        assert saved == (OWNER / n).read_bytes()
    assert sha((OLD / 'MANIFEST_v1.json').read_bytes()) == '88fb879ce6d0a82165ec8b0e1ab17ba9ba348ba2f29ece2a31a4abd442f0f9a9'
    comparisons = {}
    for n in ('engine.py', 'durability.py', 'costs.py', 'numerics.py', 'synthetic.py'):
        before = (OLD / 'source' / n).read_bytes()
        after = (HERE / 'source' / n).read_bytes()
        comparisons[n] = {'E03_sha256': sha(before), 'E04_sha256': sha(after), 'identical': before == after}
        if n in ('engine.py', 'durability.py'):
            diff = list(difflib.unified_diff(before.decode().splitlines(True), after.decode().splitlines(True)))
            supplied = (HERE / 'source/diffs' / (n + '.patch')).read_text().splitlines(True)
            comparisons[n]['supplied_diff_body_matches'] = diff[2:] == supplied[2:]
            assert comparisons[n]['supplied_diff_body_matches']
        else:
            assert before == after
    old = (OLD / 'source/engine.py').read_text()
    expected = old.replace("'durability.py', 'synthetic.py'", "'durability.py', 'synthetic.py', 'object_pool.py', 'io_bounds.py'")
    expected = expected.replace('R04-E03-synthetic-only', 'R04-E04-synthetic-only')
    expected = expected.replace('        while epoch < 120:\n            self.journal.guard()', '        while epoch < 120:\n            # Each branch below reaches Journal.call before its numerical callback.\n            # Strict fresh-byte validation remains at that public entry.')
    new = (HERE / 'source/engine.py').read_text()
    assert new == expected
    def calls(source, base):
        return Counter(ast.dump(n, include_attributes=False) for n in ast.walk(ast.parse(source))
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and ast.unparse(n.func.value) == base)
    ast_counts = {}
    for base in ('num', 'self.cost'):
        left, right = calls(old, base), calls(new, base)
        assert left == right
        ast_counts[base] = sum(right.values())
    attempt = 'check_runs/attempt_1791880376017530000'
    admission = json.loads((HERE / 'source' / attempt / 'admission.json').read_text())
    bindings, supplements = [], []
    for n, digest in admission['source_sha256'].items():
        actual = sha((HERE / 'source' / n).read_bytes())
        row = {'path': n, 'admission_sha256': digest, 'final_sha256': actual, 'match': actual == digest}
        assert actual == members[n]['sha256']
        bindings.append(row)
        if actual != digest:
            assert not n.endswith('.py')
            prior = attempt + '/source_snapshot/' + n
            prior_raw = (OWNER / prior).read_bytes()
            assert sha(prior_raw) == digest == members[prior]['sha256']
            dest = HERE / 'evidence/final_attempt_prose' / n
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(prior_raw)
            patch = ''.join(difflib.unified_diff(prior_raw.decode().splitlines(True), (HERE / 'source' / n).read_text().splitlines(True), fromfile='admission/' + n, tofile='final/' + n))
            dest.with_suffix(dest.suffix + '.patch').write_text(patch)
            supplements.append({'owner_path': prior, 'snapshot': str(dest.relative_to(HERE)), 'sha256': digest})
    py = [r for r in bindings if r['path'].endswith('.py')]
    assert len(py) == 13 and all(r['match'] for r in py)
    receipt = json.loads((HERE / 'source' / attempt / 'test_result.json').read_text())
    assert receipt['tests_run'] == 51 and receipt['errors'] == 1 and receipt['success'] is False
    console = (HERE / 'source' / attempt / 'console.log').read_text()
    ok_lines = [line for line in console.splitlines() if line.endswith(' ... ok')]
    assert len(ok_lines) == 50
    test_methods = {}
    for n in ('test_io_bounds.py','test_object_pool.py','test_journal_v2.py','test_boundaries.py','test_tracebench.py'):
        tree = ast.parse((HERE / 'source/tests' / n).read_text())
        test_methods[n] = [node.name for cls in tree.body if isinstance(cls, ast.ClassDef)
                           for node in cls.body if isinstance(node, ast.FunctionDef) and node.name.startswith('test_')]
    results = json.loads((HERE / 'source/RESULTS.json').read_text())
    assert results['completed_traces'] == 5 and results['planned_traces'] == 6 and not results['full_cohort_verified']
    report = {'review_id':'R04-E04-THEORY-FINAL-01','at_utc':datetime.now(timezone.utc).isoformat(),
        'status':'pass_metadata_and_source_identity_only','control_sha256':control_hash,
        'E04_manifest_sha256':sha(raw),'base_members_metadata':3392,'all_payloads_rehashed':False,
        'selected_text_files_reverified':len(intake['selected_text_files']),
        'E03_review_manifest_sha256':sha((OLD / 'MANIFEST_v1.json').read_bytes()),
        'baseline_comparisons':comparisons,'exact_three_edit_engine_transform':True,
        'identical_call_expression_multiset_occurrences':ast_counts,
        'AST_limit':'Source expressions/counts only; manually reviewed branch and failure semantics separately.',
        'final_attempt':attempt,'admission_source_bindings':bindings,'matching_Python_files':len(py),
        'post_attempt_prose_changes':[r['path'] for r in bindings if not r['match']], 'supplements':supplements,
        'owner_receipt':{'functional_ok_lines':len(ok_lines),'test_methods':test_methods,'suite_tests_run':51,
                         'suite_errors':1,'entire_suite_passed':False,'completed_traces':5,'planned_traces':6,'full_cohort_passed':False},
        'new_tests_or_scalar_history_runs':0,'new_learner_imports_or_numeric_calls':0,
        'new_array_model_data_prediction_payload_reads':0,'new_training':0,
        'wall_seconds':time.perf_counter()-start}
    guard()
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','selected_text_files_reverified','matching_Python_files','post_attempt_prose_changes','identical_call_expression_multiset_occurrences','wall_seconds')},indent=2))


if __name__ == '__main__':
    main()
