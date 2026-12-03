"""Synthetic scalar-only interface counterexample, never a learner/data audit."""
import ast
import hashlib
import json
import math
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SOURCE = ROOT / 'experiment_line_20261011/round4/cost_contract/contract.py'
LEGACY = ROOT / 'experiment_line_20261011/round2/code/controller.py'

def main():
    start = time.perf_counter()
    control = ROOT / 'research/continuous_20261012/CONTROL.json'
    assert json.loads(control.read_text())['mode'] == 'active'
    assert not control.with_name('STOP.json').exists()
    data = SOURCE.read_bytes()
    source_hash = hashlib.sha256(data).hexdigest()
    assert source_hash == 'd178f0c6130414cc4de4f6b9688db17d0b9130e26f13b4780d0d072e62079144'
    legacy_hash = hashlib.sha256(LEGACY.read_bytes()).hexdigest()
    assert legacy_hash == 'd84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe'
    node = next(n for n in ast.parse(data).body
                if isinstance(n, ast.FunctionDef) and n.name == 'accept_challenger')
    # Execute only the audited scalar helper AST. Do not import the package,
    # its numerical dependencies, a simulator, the original learner or arrays.
    ns = {'math': math}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(SOURCE), 'exec'), ns)
    c0 = c1 = 0.1
    q0, q1 = 0.08, 0.10400000000000001
    g0, g1 = c0 - q0, c1 - q1
    paired_mean = (g0 + g1) / 2
    continuation_ce, challenger_ce = (c0 + c1) / 2, (q0 + q1) / 2
    mean_difference = continuation_ce - challenger_ce
    # ddof=1 SD, then divide by sqrt(2). This models the two-scalar
    # inherited reduction order; it is not a 662-row gate evaluation.
    paired_se = math.sqrt((g0 - paired_mean)**2 + (g1 - paired_mean)**2) / math.sqrt(2)
    threshold = .002 + .5 * paired_se
    score_better = ((challenger_ce + .001 * 12, 12, 1)
                    < (continuation_ce + .001 * 8, 8, 0))
    inherited_style_accept = paired_mean > threshold and score_better
    scalar_helper_accept = ns['accept_challenger'](
        'grow', 8, 12, continuation_ce, challenger_ce, paired_se)
    assert inherited_style_accept is False
    assert scalar_helper_accept is True
    assert score_better and paired_mean != mean_difference
    result = {
        'status': 'paired_gain_interface_mismatch_confirmed',
        'source_sha256': source_hash, 'legacy_source_sha256': legacy_hash,
        'helper_source_lines': [node.lineno, node.end_lineno],
        'synthetic_scalar_fixture': {'c0': c0, 'c1': c1, 'q0': q0, 'q1': q1},
        'paired_mean_gain': paired_mean, 'difference_of_mean_ce': mean_difference,
        'paired_ddof1_se': paired_se, 'strict_growth_threshold': threshold,
        'score_prefers_challenger': score_better,
        'inherited_reduction_style_accepts': inherited_style_accept,
        'current_scalar_helper_accepts': scalar_helper_accept,
        'scope': 'Two-scalar synthetic counterexample to treating the two reductions as interchangeable in floating arithmetic. Not a numerical learner, a 662-row gate reconstruction, or evidence of frequency/occurrence on this dataset. Canonical paired statistics must be explicit in the future interface.',
        'prior_discovery_attempt': 'One untimed standard-library scalar tool probe found this fixture at its first comparison. Its exact values are retained here; no unsuccessful learner or data trial occurred. This instrumented check is the second scalar invocation and executes only the source helper.',
        'arrays_loaded': 0, 'raw_data_reads': 0, 'model_forward_calls': 0,
        'training_calls': 0, 'numeric_threads': 1,
        'measured_wall_seconds': time.perf_counter() - start,
    }
    with (OUT / 'PAIRED_SELECTION_PROBE.json').open('x') as f:
        json.dump(result, f, indent=2)
        f.write('\n')
    print(json.dumps(result))

if __name__ == '__main__':
    main()
