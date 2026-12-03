"""Read-only byte audit of one completed synthetic fit in an interrupted cohort.

Does not instantiate Journal, load NumPy, return a usable model, resume a stage,
or certify the incomplete cohort. No dataset/model/prediction outside this
explicit generated-fixture run is read.
"""
import hashlib
import json
from pathlib import Path
import time
import zipfile

ROOT = Path(__file__).resolve().parent
ATTEMPT = ROOT / 'check_runs/attempt_1791876517136295000'


def decode(node):
    t = node['t']
    if t == 'dict': return {k: decode(v) for k, v in node['v']}
    if t in ('list', 'tuple'): return [decode(v) for v in node['v']]
    if t == 'atom': return node['v']
    if t in ('array', 'scalar'): return {'array_reference': node}
    raise ValueError('Unexpected tag in valid-fit byte audit: ' + t)


def full_state_bytes(state, archive):
    result = {}
    for group in ('p', 'm', 'v', 'age'):
        for key in ('w', 'b', 'v', 'c'):
            ref = state[group][key]['array_reference']
            result[group + '/' + key] = archive.read(ref['key'] + '.npy')
    for key in ('ids', 'born'):
        ref = state[key]['array_reference']; result[key] = archive.read(ref['key'] + '.npy')
    result['scalars'] = json.dumps([state['step'], state['next_id']]).encode()
    return result


def main():
    start = time.perf_counter()
    cohort = next(ATTEMPT.glob('test_01*/cohort'))
    matched = {}
    for directory in (cohort / 'calls').iterdir():
        intent = json.loads((directory / 'intent.json').read_text())
        core = intent['core']
        if not core['name'].startswith('fit/candidate/17/'):
            continue
        receipt = json.loads((directory / 'receipt.json').read_text())
        assert intent['phase'] == 'closed'
        assert hashlib.sha256((directory / 'receipt.json').read_bytes()).hexdigest() == intent['receipt_sha256']
        for ext in ('json', 'npz'):
            assert hashlib.sha256((directory / ('output.' + ext)).read_bytes()).hexdigest() == receipt['output'][ext]
        matched[core['name']] = (directory, decode(json.loads((directory / 'output.json').read_text())['tree'])['value'])
    directory, fit = matched['fit/candidate/17/complete']
    history = fit['history']; best = min(history, key=lambda row: row['ce'])
    assert [row['epoch'] for row in history] == list(range(0, 121, 5))
    assert fit['selected_epoch'] == best['epoch'] and fit['terminal_epoch'] == 120
    assert fit['terminal_step'] == 120 and fit['selected_state']['step'] == best['epoch']
    candidates = [(d, v) for d, v in matched.values() if isinstance(v, dict) and 'record' in v and 'checkpoint' in v]
    checkpoint_dir, checkpoint = next((d, v) for d, v in candidates if v['record']['epoch'] == best['epoch'])
    with zipfile.ZipFile(directory / 'output.npz') as a, zipfile.ZipFile(checkpoint_dir / 'output.npz') as b:
        assert full_state_bytes(fit['selected_state'], a) == full_state_bytes(checkpoint['checkpoint'], b)
    assert len(fit['events']) == 6 and all(not event['admitted'] for event in fit['events'])
    result = {'status': 'pass', 'scope': 'completed synthetic candidate receipt only; containing cohort remains blocked',
              'source_attempt': ATTEMPT.name, 'checked_candidate_call_receipts': len(matched),
              'checkpoints': len(history), 'selected_epoch': fit['selected_epoch'], 'terminal_epoch': 120,
              'selected_full_state_all18arrays_and2scalars_equal_checkpoint_bytes': True,
              'six_budget_refusals_kept_full_tail': True, 'complete_cohort': False, 'work': fit['work'],
              'elapsed_seconds': time.perf_counter() - start}
    (ROOT / 'RETAINED_CANDIDATE_BYTE_AUDIT.json').write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == '__main__': main()
