"""Text/hash/AST audit only. Never imports or executes the inspected source."""
import ast
import datetime
import difflib
import hashlib
import json
from pathlib import Path
import time

started = time.perf_counter()
root = Path.cwd()
review = root / 'theory_line_20261011/round4/adapter_e05_cache_review'
new = review / 'source'
old = root / 'theory_line_20261011/round4/adapter_e04_final_review/source'
live = root / 'experiment_line_20261011/round4/adapter_io_v3'
control = root / 'research/continuous_20261012/CONTROL.json'
assert json.loads(control.read_text())['mode'] == 'active'
assert not any(p.exists() for p in [root/'STOP', root/'STOP.json', control.parent/'STOP', control.parent/'STOP.json'])

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def tree(p):
    return ast.parse(p.read_text())

def rep(node):
    return ast.dump(node, include_attributes=False)

manifest = json.loads((new/'MANIFEST_v1.json').read_text())
assert sha(new/'MANIFEST_v1.json') == '9259c3d6ecd0c4dcaabece7a635498b3648cee31ddebc4e42cf4a5334d1a20d6'
intake = json.loads((review/'INTAKE.json').read_text())
for f in intake['selected_text_members']:
    for base in [new, live]:
        p = base/f['path']
        assert p.stat().st_size == f['bytes'] and sha(p) == f['sha256'], str(p)
freeze = json.loads((new/'SOURCE_FREEZE.json').read_text())
assert sha(new/'SOURCE_FREEZE.json') == '96a3b10aa12f5fdc49346080be2dbddd1aa1abeb3245b58e4577d801f9b299cd'
assert all(sha(new/k) == v for k, v in freeze['source_sha256'].items())
patches = {}
for name in ['object_pool.py', 'durability.py', 'engine.py', 'io_bounds.py', 'run_checks.py']:
    expected = list(difflib.unified_diff((old/name).read_text().splitlines(True), (new/name).read_text().splitlines(True)))
    supplied = (new/'diffs'/f'{name}.patch').read_text().splitlines(True)
    assert expected[2:] == supplied[2:], name
    patches[name] = True

def class_methods(base, file, cls):
    node = next(n for n in tree(base/file).body if isinstance(n, ast.ClassDef) and n.name == cls)
    return {n.name: rep(n) for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}

changes = {}
for file, cls, expected_changed, expected_added in [
    ('object_pool.py', 'ObjectPool', ['__init__', '_validate_ref', 'reset_io', 'validate_references'], ['clear_metadata_cache', 'summarize_bytes']),
    ('durability.py', 'Journal', ['_verify_bundle'], []),
]:
    a, b = class_methods(old, file, cls), class_methods(new, file, cls)
    changed = sorted(k for k in a.keys() & b.keys() if a[k] != b[k])
    added, removed = sorted(b.keys()-a.keys()), sorted(a.keys()-b.keys())
    assert changed == expected_changed and added == expected_added and removed == []
    changes[cls] = {'changed': changed, 'added': added, 'removed': removed}

# Restore only the one changed method: the entire Journal module must match.
a, b = tree(old/'durability.py'), tree(new/'durability.py')
ca = next(n for n in a.body if isinstance(n, ast.ClassDef) and n.name == 'Journal')
cb = next(n for n in b.body if isinstance(n, ast.ClassDef) and n.name == 'Journal')
old_method = next(n for n in ca.body if isinstance(n, ast.FunctionDef) and n.name == '_verify_bundle')
cb.body = [old_method if isinstance(n, ast.FunctionDef) and n.name == '_verify_bundle' else n for n in cb.body]
assert rep(a) == rep(b)

# All old top-level pool definitions except ObjectPool retain exact ASTs.
def definitions(base):
    return {n.name: rep(n) for n in tree(base/'object_pool.py').body if isinstance(n, (ast.ClassDef, ast.FunctionDef))}
a, b = definitions(old), definitions(new)
assert all(a[k] == b[k] for k in a if k != 'ObjectPool')
assert sorted(b.keys()-a.keys()) == ['SnapshotSummary', 'TypedRef']
assert (old/'engine.py').read_text().replace('R04-E04-synthetic-only', 'R04-E05-synthetic-only') == (new/'engine.py').read_text()
identical = {name: sha(old/name) == sha(new/name) for name in ['costs.py', 'numerics.py', 'synthetic.py']}
assert all(identical.values())

def calls(base, prefix):
    return sorted(rep(n) for n in ast.walk(tree(base/'engine.py')) if isinstance(n, ast.Call) and ast.unparse(n.func).startswith(prefix+'.'))
call_counts = {}
for prefix in ['num', 'self.cost']:
    a, b = calls(old, prefix), calls(new, prefix)
    assert a == b
    call_counts[prefix] = len(a)
tests = {name: [{'name': n.name, 'line': n.lineno} for n in ast.walk(tree(new/'tests'/name)) if isinstance(n, ast.FunctionDef) and n.name.startswith('test_')]
         for name in ['test_metadata_cache_v3.py', 'test_tracebench_v3.py']}
assert len(tests['test_metadata_cache_v3.py']) == 17 and len(tests['test_tracebench_v3.py']) == 1
result = {'task_id': 'R04-E05-CACHE-THEORY-01', 'at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'status': 'pass_source_identity_and_AST_only', 'selected_text_members_reverified': len(intake['selected_text_members']),
          'source_freeze_members_verified': len(freeze['source_sha256']), 'provided_patch_bodies_match_E04_to_E05': patches,
          'changed_methods': changes, 'other_old_pool_definitions_AST_identical': True,
          'entire_Journal_module_identical_except_verify_bundle': True, 'engine_only_task_label': True,
          'byte_identical': identical, 'same_call_expressions': call_counts, 'test_source_methods': tests,
          'new_test_or_numeric_runs': 0, 'target_imports': 0, 'payload_reads': 0,
          'limitations': 'AST/text equivalence is not execution, performance evidence or complete-program proof.',
          'wall_seconds': time.perf_counter()-started}
(review/'SOURCE_DELTA_AUDIT.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result, indent=2))
