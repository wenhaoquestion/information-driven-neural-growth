"""Source-level accounting only: no learner, arrays, data or test access."""
from pathlib import Path
import hashlib
import json
import time

start = time.perf_counter()
root = Path(__file__).resolve().parents[3]
base = root / 'experiment_line_20261011/round4'
control = root / 'research/continuous_20261012'
assert not (control / 'STOP.json').exists()
assert json.loads((control / 'CONTROL.json').read_text())['mode'] == 'active'
hashes = {}

def read(p):
    data = p.read_bytes()
    hashes[str(p.relative_to(root))] = hashlib.sha256(data).hexdigest()
    return json.loads(data)

lock = read(base / 'EVALUATION_LOCK.json')
oracle = read(root / 'theory_line_20261011/round4/pilot_review/mechanism_ledger_audit.json')
for p in [base / 'code/kernel.py', root / 'experiment_line_20261011/round2/code/controller.py', root / 'experiment_line_20261011/round2/stage_a/code/cached_rank.py']:
    hashes[str(p.relative_to(root))] = hashlib.sha256(p.read_bytes()).hexdigest()

def locked(p):
    obj = read(p)
    assert hashes[str(p.relative_to(root))] == lock['files'][str(p.relative_to(base))]
    return obj

def forward(h):
    return 2*662*(36*h+h*6)+662*(5*h+5*6)

def loss(h):
    return forward(h)+662*(4*6+3)

rows = []
for row in oracle['rows']:
    seed = row['seed']
    d = locked(base / f'results/pilot_dynamic/screened_h8_lr0.003_constant_s{seed}.json')['result']
    s = locked(root / row['same_width_scratch_file'])['result']
    initial_all = initial_edits = continuation_mid_edits = expected_validation = 0
    for event in d['events']:
        mid = event['screen']['midpoint']
        initial = sum(loss(c['width'])+663 for c in mid)
        initial_all += initial
        expected_validation += sum(loss(c['width']) for c in mid + event['candidates'])
        if event['action'] != 'continue':
            initial_edits += initial
            continuation_mid_edits += loss(mid[0]['width'])+663
    assert expected_validation == d['cost']['work']['validation']
    duplicate_d = sum(forward(h['width']) for h in d['history'])
    duplicate_s = sum(forward(h['width']) for h in s['history'])
    saved_d = initial_edits + continuation_mid_edits + duplicate_d
    revised_d = row['perfect_continuation_event_oracle_work'] - saved_d
    revised_s = row['scratch_complete_work'] - duplicate_s
    rows.append(dict(seed=seed,unused_initial_all_events=initial_all,
                     unused_initial_retained_edit_events=initial_edits,
                     unused_continue_midpoint_retained_edit_events=continuation_mid_edits,
                     checkpoint_duplicate_dynamic=duplicate_d,
                     checkpoint_duplicate_scratch=duplicate_s,
                     optimistic_dynamic_after_three_removals=revised_d,
                     matched_scratch_after_shared_removal=revised_s,
                     revised_optimistic_shortfall=revised_d-1.15*revised_s))
means={k:sum(r[k] for r in rows)/len(rows) for k in rows[0] if k!='seed'}
means['revised_optimistic_ratio']=means['optimistic_dynamic_after_three_removals']/means['matched_scratch_after_shared_removal']
out=dict(scope='Restricted perfect-continuation oracle plus three source-level removals; not an executed learner, real detector or demonstrated trajectory equivalence.',
         assumptions=['Candidate initial CE/loss vectors are diagnostic only in kernel/selector.',
                      'Continue midpoint losses are unused in ranking and overwritten before final selection.',
                      'Checkpoint accuracy reuses logits from the CE forward; identical optimization applied to scratch.',
                      'All actual past costs remain charged. Hypothetical variant removes these diagnostics and changes recorded instrumentation.',
                      'No evidence about real detector errors, missed edits, alternate paths or preserved future quality is inferred.'],
         input_sha256=hashes,rows=rows,means=means,
         recorded_script_seconds=time.perf_counter()-start,training_seconds=0,
         prior_failed_setup='One preliminary read used the wrong scalar-report directory and exited before any numerical calculation; unmetered shell overhead only.')
target=Path(__file__).with_name('HB04_REDUNDANT_GATE_COST.json')
target.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(means,indent=2))
