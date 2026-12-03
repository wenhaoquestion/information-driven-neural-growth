"""Source/hash bookkeeping only; no project imports, arrays or Journal generation."""
from pathlib import Path
import datetime
import hashlib
import json
import time

started = time.monotonic()
root = Path(__file__).resolve().parents[3]
out = Path(__file__).resolve().parent
coord = root / 'research/continuous_20261012'
control = json.loads((coord / 'CONTROL.json').read_text())
assert control['mode'] == 'active' and not (coord / 'STOP.json').exists()

def pin(path, expected=None, expected_bytes=None):
    path = Path(path)
    if not path.is_absolute():
        path = root / path
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    ok = (expected is None or sha == expected) and (expected_bytes is None or len(raw) == expected_bytes)
    assert ok, str(path)
    return dict(path=str(path.relative_to(root)), bytes=len(raw), sha256=sha,
                expected_sha256=expected, expected_bytes=expected_bytes, match=ok)

previous = root / 'theory_line_20261011/round4/e07_feasibility_v1/SOURCE_PINS.json'
baseline = json.loads(previous.read_text())
checks = [pin(x['path'], x['sha256'], x['bytes']) for x in baseline['checks'] + baseline['protocol_sources']]
protocols = [pin(coord / f) for f in ['AUTHORIZATION.md', 'COLLABORATION_PROTOCOL_EN.md', 'CONTROL.json',
    'messages/coordinator/R04-T-EVIDENCE-LINEAGE01.sent_prompt.txt']]
acceptance = pin(coord / 'reviews/E07_FEASIBILITY_COORDINATOR_ACCEPTANCE.json',
    '6aa3d463cae9335b6f41f808e71cb1de460714a3767d4c47611d60ecd44ddcc6')
e08 = root / 'experiment_line_20261011/round4/adapter_witness_bridge_v2'
manifest_pin = pin(e08 / 'MANIFEST.json', 'c26bdc0fb0e3a587d3a0d2c1934283c3597d61079ca3d999f9298d2cfbf2f03a')
manifest = json.loads((e08 / 'MANIFEST.json').read_text())
members = {x['path']: x for x in manifest['files']}
relevant = ['SOURCE_FREEZE.json', 'HANDOFF.json', 'SOURCE_DELTA.md', 'journal_bridge.py',
            'config_guard.py', 'STAGE2_PLAN.json']
e08_checks = [manifest_pin] + [pin(e08 / f, members[f]['sha256'], members[f]['bytes']) for f in relevant]
freeze = json.loads((e08 / 'SOURCE_FREEZE.json').read_text())
unchanged = []
for x in checks:
    if Path(x['path']).name in {'engine.py', 'numerics.py', 'journal_reader.py', 'durability.py', 'object_pool.py'}:
        absolute = str(root / x['path'])
        assert freeze['sources'][absolute] == x['sha256']
        unchanged.append(dict(path=x['path'], sha256=x['sha256'], e08_same_pin=True))
result = dict(schema='evidence-lineage-source-pins-v1',
    at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    baseline_pin_file=pin(previous), checks=checks, expected_baseline_count=31,
    all_expected_pins_match=len(checks) == 31, protocol_sources=protocols,
    acceptance=acceptance, e08_relevant_checks=e08_checks, e08_unchanged_core=unchanged,
    control_mode=control['mode'], live_stop=False,
    target_imports=0, target_execution=0, payload_reads=0,
    helper_elapsed_seconds=time.monotonic()-started)
assert result['all_expected_pins_match']
(out / 'SOURCE_PINS.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(dict(baseline_checks=len(checks), e08_relevant_checks=len(e08_checks),
    unchanged_core=len(unchanged), all_match=True, helper_elapsed_seconds=result['helper_elapsed_seconds'])))
