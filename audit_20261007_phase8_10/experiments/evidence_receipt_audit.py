"""Read-only audit of archived receipts and saved arithmetic; never imports old scripts.

This is NOT an independent rerun of the scientific computations. It checks
hash consistency, result/log agreement, counts, and arithmetic on saved costs.
"""
from pathlib import Path
from fractions import Fraction as F
from itertools import product, combinations
from math import comb, isclose
import datetime
import hashlib
import json

BASE = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    return json.loads(p.read_text())
def jsonlines(p):
    out = []
    for line in p.read_text().splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out
def approx(a, b):
    assert isclose(a, b, rel_tol=1e-12, abs_tol=1e-14), (a, b)

out = {
    'audit_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'mode': 'receipt and saved-arithmetic audit; no scientific script reexecution',
    'script_sha256': sha(Path(__file__)),
}
root8 = BASE / 'phase8_research_work/research/experiments'
manifest = read(root8 / 'logs/SHA256SUMS.json')
assert all(sha(root8 / k) == v for k, v in manifest.items())
out['phase8_manifest_entries_matched'] = len(manifest)
env = {}
for p in sorted((root8 / 'logs').glob('environment_*.json')):
    d = read(p)
    assert all(sha(root8 / 'code' / k) == v for k, v in d['source_sha256'].items())
    env[p.name] = len(d['source_sha256'])
out['phase8_execution_source_hashes_matched'] = env

# Enumerate partitions independently of archived implementation, then recompute
# deterministic ratios and two-dimensional hull minima from SAVED costs only.
def parts(n, k):
    return [tuple(tuple(i for i, label in enumerate(a) if label == j) for j in range(k))
            for a in product(range(k), repeat=n)
            if a[0] == 0 and set(a) == set(range(k))
            and all(a[i] <= 1 + max(a[:i]) for i in range(1, n))]
p2, p3 = parts(4, 2), parts(4, 3)
hier = [(i, j) for i, coarse in enumerate(p2) for j, fine in enumerate(p3)
        if all(any(set(c) <= set(d) for d in coarse) for c in fine)]
assert (len(p2), len(p3), len(hier)) == (7, 6, 18)
enums = [read(root8 / 'raw/correctness.json')['reference_hinge']['enumeration']]
for filename in ['finite_degree.json', 'endpoint_polynomial.json', 'weighted_endpoint_hinge.json']:
    enums.extend(row.get('enumeration', row) for row in read(root8 / 'raw' / filename))
for row in enums:
    cell = {tuple(map(int, k.split(','))): v for k, v in row['cells'].items()}
    ds = [[sum(cell[c] for c in part) for part in ps] for ps in (p2, p3)]
    for a, b in zip(ds, (row['d2'], row['d3'])):
        for x, y in zip(a, b):
            approx(x, y)
    o2, o3 = map(min, ds)
    approx(o2, row['opt2']); approx(o3, row['opt3'])
    vectors = [(ds[0][i] / o2, ds[1][j] / o3) for i, j in hier]
    det = min(max(v) for v in vectors)
    approx(det, row['rho_det'])
    lower = det
    for a, b in combinations(vectors, 2):
        den = a[0] - b[0] - a[1] + b[1]
        if den:
            t = (b[1] - b[0]) / den
            if 0 <= t <= 1:
                lower = min(lower, max(t * a[k] + (1 - t) * b[k] for k in (0, 1)))
    approx(lower, row['stochastic_convex_lower'])
out['phase8_saved_enumerations_arithmetically_checked'] = len(enums)
summary = read(root8 / 'results/summary.json')
assert summary['row_counts'] == {
    'endpoint_polynomial': 7, 'interior_degree_width': 28,
    'weighted_hinge': 72, 'spacing_weight': 24,
}
receipt = jsonlines(root8 / 'logs/reproduce_final.stdout.log')[-1]
assert receipt['row_counts'] == summary['row_counts']
assert receipt['stage_seconds'] == summary['completed_stage_seconds']
out['phase8_saved_stage_seconds_sum'] = sum(receipt['stage_seconds'].values())

mapping = {
    9: [
        ('weighted_reduction_exact.json', 'check_weighted_reduction.py', 'weighted_reduction.stdout.log'),
        ('coordinate_obstruction.json', 'check_coordinate_obstruction.py', 'coordinate_obstruction.stdout.log'),
        ('coordinate_independent_mp.json', 'independent_coordinate_check.py', 'coordinate_independent_mp.stdout.log'),
        ('indicator_bridge_exact.json', 'check_indicator_bridge.py', 'indicator_bridge.stdout.log'),
    ],
    10: [
        ('top_capacity_reduction_exact.json', 'check_top_capacity_reduction.py', 'top_capacity_reduction.stdout.log'),
        ('strict_quartet_relief_exact.json', 'find_strict_quartet_relief.py', 'strict_quartet_relief.stdout.log'),
        ('tiny_mass_padding_exact.json', 'check_tiny_mass_padding.py', 'tiny_mass_padding.stdout.log'),
    ],
}
receipts = []
for phase, entries in mapping.items():
    root = BASE / f'phase{phase}_research_work/research/experiments'
    for data, script, log in entries:
        d = read(root / 'results' / data)
        script_hash = d.get('code_sha256', d.get('source_sha256'))
        assert sha(root / 'code' / script) == script_hash
        lines = jsonlines(root / 'logs' / log)
        assert lines
        last = lines[-1]
        common = set(d) & set(last)
        assert common
        # Some stdout summaries encode the length of rows, not the row list.
        assert all(last[k] == (len(d[k]) if isinstance(d[k], list) and isinstance(last[k], int) else d[k])
                   for k in common), (phase, data, common)
        receipts.append({'phase': phase, 'script': script, 'sha256': script_hash,
                         'result': data, 'log': log, 'common_fields_reconciled': sorted(common)})
out['phase9_phase10_receipts'] = receipts

top = read(BASE / 'phase10_research_work/research/experiments/results/top_capacity_reduction_exact.json')
assert len(top['rows']) == top['instances'] == 300
assert sum(F(r['price']) > 1 for r in top['rows']) == top['instances_with_price_above_one'] == 49
assert max(F(r['price']) for r in top['rows']) == F(top['maximum_observed_price']) == F(20000, 10001)
assert 60 * sum(3 * comb(n, 3) + 6 * comb(n, 4) for n in range(4, 9)) == top['all_hierarchy_pairs_evaluated'] == 67860
out['phase10_count_reconciliation'] = {'instances': 300, 'price_above_one': 49, 'covered_candidates': 67860}
prior = BASE / 'phase9_research_work/research/prior_art'
asym = read(prior / 'exact_asymmetry_check.json')
assert sha(prior / 'check_exact_asymmetry.py') == asym['script_sha256']
assert sha(prior / 'exact_polynomial_asymmetry.tex') == asym['theorem_sha256']
assert len(asym['rows']) == asym['instances'] == 34
out['asymmetry_note_receipt'] = {
    'script_sha256': asym['script_sha256'], 'theorem_sha256': asym['theorem_sha256'],
    'rows': len(asym['rows']),
    'full_manuscript_file_same_hash': sha(BASE / 'phase9_research_work/manuscript/exact_polynomial_asymmetry.tex') == asym['theorem_sha256'],
    'difference_review': 'Final manuscript changes comments, citations, heading and interpretation text; displayed mathematics unchanged.',
    'stdout_log': 'No dedicated execution stdout log located alongside this auxiliary result.',
}
out['status'] = 'pass'
target = HERE / 'evidence_receipt_audit.json'
target.write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out, indent=2))
