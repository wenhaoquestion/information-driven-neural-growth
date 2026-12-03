"""SOURCE-ONLY AST/literal sizing; never imports the adapter or NumPy.

This is not a diagnostic/test or an execution admission. It records conservative
payload allocations for the fixed built-in-scalar fault matrix. The runtime
owner must implement/freeze the listed caps and fill the final source inventory.
"""
import ast
import hashlib
import json
from pathlib import Path
import time

START = time.perf_counter()
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROJECT = ROOT.parents[2]
R1 = ROOT.with_name('adapter_io_v3_r1')
K = 1024
H = 'a' * 64
NUMBER = 10**32 - 1  # Bounds each nonnegative counter/time token by 32 bytes.
PATH_BYTES = 2048  # Includes JSON quotes; enforced for both JSON styles.


def encoded(value, pretty=False, ascii=True):
    return json.dumps(value, sort_keys=True, indent=2 if pretty else None,
                      separators=None if pretty else (',', ':'),
                      ensure_ascii=ascii, allow_nan=False).encode()


def path(i=0):
    return ('p' * (PATH_BYTES - 2 - len(str(i)))) + str(i)


def scalar(node):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.BinOp):
        a, b = scalar(node.left), scalar(node.right)
        if isinstance(node.op, ast.Mult):
            return a * b
        if isinstance(node.op, ast.Pow):
            return a ** b
        if isinstance(node.op, ast.Sub):
            return a - b
    raise ValueError('not an allowed literal integer expression')


def parse(name):
    return ast.parse((R1 / name).read_text())


def assignment(tree, name):
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(x, ast.Name) and x.id == name for x in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError(name)


control = json.loads((PROJECT / 'research/continuous_20261012/CONTROL.json').read_bytes())
if control['mode'] != 'active' or control['round'] != 'round04' or (PROJECT / 'research/continuous_20261012/STOP.json').exists():
    raise RuntimeError('source preparation is not active')
test_tree = parse('tests/test_outcome_policy.py')
jcases = assignment(test_tree, 'JOURNAL_CASES')
mcases = assignment(test_tree, 'MOCK_CASES')
methods = [n.name for c in test_tree.body if isinstance(c, ast.ClassDef)
           for n in c.body if isinstance(n, ast.FunctionDef) and n.name.startswith('test_')]
if (len(methods), len(jcases), len(mcases)) != (19, 12, 15):
    raise RuntimeError('fixed source inventory changed')
pool_tree = parse('object_pool.py')
limits = {n.target.id: scalar(n.value) for c in pool_tree.body
          if isinstance(c, ast.ClassDef) and c.name == 'Limits'
          for n in c.body if isinstance(n, ast.AnnAssign)}
pool_keys = assignment(pool_tree, '_COUNTERS')
io = {x: NUMBER for x in ('read_bytes', 'hashed_bytes', 'written_bytes',
      'serialization_seconds', 'validation_seconds', 'fsync_calls', 'opens', 'stats', 'directory_scans')}
io.update({'pool_' + x: NUMBER for x in pool_keys})
name = max((a + '.' + b for a, b, _ in jcases), key=len)
identity = dict(schema=2, root=path(1), sources={path(2): H},
                config={'engineering_serializer_fixture': name}, cap=20,
                storage_limit=K*K, deadline_seconds=30, control_dir=path(3),
                metadata_limit=512*K, index_limit=8*K*K, max_calls=6400,
                max_stages=32, snapshot_limits=limits)
cohort = dict(identity=identity, created_epoch=NUMBER, deadline_epoch=NUMBER)
binding = dict(trial_name=name, claim_sha256=H, identity=dict(root=path(1),
               sources={path(2): H}, config=identity['config'], limits_identity=identity),
               identity_sha256=H)
fmt = dict(version=2, directory=path(), limits=limits, domain='R04-E04-TYPED-ARRAY-v2-NUL')
mock_spec = dict(attempt_id='x'*128, mode='engineering', sources={path(1): H}, config={},
                aggregate_root=path(2), plan_path=path(3), plan_sha256=H,
                resource_limits={'seconds': 30, 'aggregate_bytes': 16*K*K, 'threads': 1},
                resource_receipt_path=path(4), output_root=path(5),
                source_freeze_path=path(6), source_freeze_sha256=H,
                command=['engineering-mock-command'], mock_process_fixture=True,
                validator={'path': path(7), 'sha256': H, 'entrypoint': 'mock_evidence_validator'})
mock_evidence = dict(schema='R04-E05-R1-evidence-v1', accepted=True, kind='engineering',
                    attempt_claim_sha256=H, plan_sha256=H,
                    evidence_files={path(i): H for i in range(10)}, validated_trial_roots=[],
                    mock_process_fixture=True, scientific_acceptance=False,
                    resource_summary={'engineering_mock_assertion_only': True})
mock_cert = dict(schema='R04-E05-R1-certificate-v1', claim_sha256=H, kind='engineering',
                 mock_process_fixture=True, fresh_reconciliation=True,
                 approval={'path': path(11), 'sha256': H}, evidence=mock_evidence,
                 published_by_pid=NUMBER, published_at_ns=NUMBER)
templates = {
    'journal_cohort': (len(encoded(cohort)), 8*K),
    'journal_binding': (len(encoded(binding, ascii=False)), 16*K),
    'pool_format_empty': (len(encoded(fmt, ascii=False)), 4*K),
    'mock_claim': (len(encoded(dict(schema='R04-E05-R1-attempt-v1',
                   reserved_by_pid=NUMBER, reserved_at_ns=NUMBER,
                   spec=mock_spec, spec_sha256=H), ascii=False)), 24*K),
    'mock_certificate_with_reconciliation': (len(encoded(mock_cert, ascii=False)), 32*K),
    'one_io_map': (len(encoded(io)), 4*K),
    # 440 distinct paths; each pair including separator <=2048+68 bytes.
    'real_certificate_map_and_nonmap_allowance': (2 + 440*(PATH_BYTES+68) + 32*K, K*K),
}
for label, (upper, allocation) in templates.items():
    if upper > allocation:
        raise RuntimeError(label + ' exceeds proposed envelope')

rows = []


def add(group, item, count, cap, reason):
    rows.append(dict(group=group, item=item, count=count, max_payload_bytes=cap,
                     allocated_bytes=count*cap, derivation=reason))


# Retained path multiplicities, not generic 1MiB per-cohort refusal ceilings.
add('journal', 'cohort.json', 11, 8*K, 'Three bounded paths; exact identity template.')
add('journal', 'registry.json', 11, K, 'Zero or one entry.')
add('journal', 'stage_registry.json', 11, K, 'Zero or one fit entry.')
add('journal', 'objects/FORMAT.json', 11, 4*K, 'One bounded path and frozen 19-field Limits.')
add('journal', 'empty lock/pack/admissions', 33, 0, 'No array object is encoded by any fixture.')
add('journal', 'before/output/partial JSON snapshots', 10, 512, '5 before +4 output +1 partial; fixed scalar trees.')
add('journal', 'call intent.json', 5, 2*K, 'At most one call per constructed relevant fixture.')
add('journal', 'call receipt.json', 4, 8*K, 'Two 38-counter maps plus fixed scalar/hash fields.')
add('journal', 'call failure.json', 1, 8*K, 'Reentrant callback failure; one map and bounded known error.')
add('journal', 'stage intent.json', 5, 2*K, 'Five fit beginnings.')
add('journal', 'stage receipt.json', 3, K, 'Closed stage for stage/complete/live cases.')
add('journal', 'completion.json', 2, 4*K, 'One receipt hash, one required call, one IO map.')
add('journal', 'plan.json', 1, K, 'Lock-exit fixture enrolls one fixture boolean.')
add('trial', 'trial.json', 12, K, 'One claim/name/fixture record per fixed trial.')
add('trial', 'journal.json', 11, 16*K, 'Full nested identity has five path appearances.')
add('trial', 'poison.json', 11, 16*K, 'At most2048 error characters; UTF8<=8192 bytes, other fields<=1KiB.')
add('trial', 'control/CONTROL.json', 12, 128, 'Two fixed strings, pretty JSON.')
add('trial', 'source.py', 12, len(b'# outcome fixture source A\n'), 'Exact26-byte fixture source; same-size mutation.')
add('trial', 'control/RETAINED_STOP.json', 1, 128, 'One STOP moved without duplication.')
add('mock', 'plan.json', 15, 512, 'One literal test/case identity.')
add('mock', 'resource.json and freeze.json', 30, 128, 'One fixed boolean.')
add('mock', 'global attempt ID', 15, 4*K, 'One bounded path plus128-character ID and hash.')
add('mock', 'claim.json', 15, 24*K, 'Seven bounded path appearances; exact spec template.')
add('mock', 'start.json', 14, K, 'Reserve-after-claim is the sole case without start.')
add('mock', 'child_started.json', 10, K, 'Ten ready mocks, never actual processes.')
add('mock', 'child_report.json', 10, 2*K, 'No trials; fixed result booleans.')
add('mock', 'exit.json', 11, 2*K, 'Ten ready mocks plus nonzero child case.')
add('mock', 'complete certificate payload or full retained temp', 9, 32*K,
    '6 original committed +2 full temp +1 fresh reconciliation certificate.')
add('mock', 'one-byte certificate partial', 1, 1, 'Injected write failure retains one byte.')
add('mock', 'fixture reconciliation approval and claim', 2, 8*K, 'At most one bounded approval path per record.')
add('uncertainty', 'failed closed-intent reservations', 2, 2*K,
    'Call and stage replace mutate target then raise before accounting settlement.')
add('uncertainty', 'unsettled mock certificate reservations', 7, 32*K,
    '6 initial faults plus fresh reconciliation after-replace; physical files counted above too.')
add('ordinary_parent', 'coordinator_admission.json', 1, 256*K, 'Existing input cap; exact copied lease.')
add('ordinary_parent', 'actual claim.json', 1, 128*K, '40 source entries plus bounded command/spec paths.')
add('ordinary_parent', 'actual ID/start/child_started', 3, 4*K, 'Exit and child/result/assertions records use protected slots.')
add('ordinary_parent', 'child console.log', 1, K*K, 'Existing capped stream; no retry.')
add('package', 'current R2 inventory P', 1, 2*K*K,
    'Prelaunch exact inventory must fit; includes this schedule, snapshot metadata and all prior new files.')
add('package', 'exact source snapshot S', 1, K*K,
    'Preflight selected py/md plus FAULT_PLAN; <=40 source files, each<=256KiB.')
add('peak', 'concurrent ordinary new temp/append allowance', 2, 256*K,
    'One worker atomic write plus one parent bounded stream/preparation write; old files already counted.')
add('peak', 'unexpected one-off failure/quarantine growth', 1, 256*K,
    'One failfast prefix may add a failure/partial/poison set instead of planned success; no further work.')
add('protected', 'persistent protected allowance', 1, 2*K*K,
    'All closure slot writes and reserved unspent capacity; exact suballocation in document.')
add('uncertainty', 'ambiguous real certificate retained reservation', 1, K*K,
    'Conservatively additional to its physical protected payload; no assumed settlement/retry.')
add('counter', 'counter old/new/temp allowance', 1, 8*K,
    'Persisted counter must be<=4096 bytes; at most old+new; lock zero bytes.')
groups = {}
for row in rows:
    groups[row['group']] = groups.get(row['group'], 0) + row['allocated_bytes']
total = sum(row['allocated_bytes'] for row in rows)
protected_slots = {
    'cert': ('real_attempt', 'certificate.json', K*K, 'one_publication'),
    'pre_resource': ('real_attempt', 'resource_receipt_before_certification.json', 64*K, 'one_publication'),
    'parent_outcome': ('real_attempt', 'parent_outcome.json', 64*K, 'one_publication'),
    'deadline_breach': ('real_attempt', 'deadline_breach.json', 8*K, 'one_publication'),
    'actual_exit': ('real_attempt', 'exit.json', 4*K, 'one_publication'),
    'child_report': ('real_attempt', 'child_report.json', 128*K, 'one_publication'),
    'test_result': ('real_attempt', 'test_result.json', 64*K, 'one_publication'),
    'assertions': ('real_attempt', 'outcome_fixture_assertions.json', 128*K, 'one_publication'),
    'out_claim': ('outside_launch', 'claim.json', 16*K, 'one_publication'),
    'out_events': ('outside_launch', 'events.jsonl', 16*K, 'append_total'),
    'out_console': ('outside_launch', 'parent_console.log', 64*K, 'append_total'),
    'out_outcome': ('outside_launch', 'outcome.json', 16*K, 'one_publication'),
    'out_failure': ('outside_launch', 'failure.slot', 16*K, 'fixed_preallocation'),
}
protected_slots = {key: dict(scope=row[0], relative_path=row[1], cap_bytes=row[2], mode=row[3])
                   for key, row in protected_slots.items()}

source_refs = {}
for filename in ('tests/test_outcome_policy.py','attempts.py','durability.py','object_pool.py',
                 'io_bounds.py','evidence.py','run_checks.py'):
    raw = (R1 / filename).read_bytes()
    tree = ast.parse(raw)
    nodes = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            nodes.setdefault(n.name, []).append([n.lineno, n.end_lineno])
    source_refs[str((R1 / filename).relative_to(PROJECT))] = dict(
        sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), definitions=nodes)
artifact = dict(schema='R04-E05-R2-finite-byte-schedule-v1', source_only=True,
    execution_admitted=False, target_imported=False, scientific_execution=False,
    scope=dict(test_methods=len(methods), journal_cases=len(jcases), mock_cases=len(mcases),
               constructed_journals=11, call_directories=5, array_objects=0,
               retained_fixture_paths=299, old_sources_immutable=True),
    input_conditions=dict(json_encoded_path_bytes_max=PATH_BYTES,
        initial_package_files_max=64,
        source_files_max=40, evidence_map_entries_max=440, source_file_bytes_max=256*K,
        current_package_bytes_max=2*K*K, source_snapshot_bytes_max=K*K,
        counter_serialized_bytes_max=4096, runtime_integer_or_float_token_bytes_max=32,
        copied_admission_bytes_max=256*K, extra_diagnostic_runs=0),
    row_allocations=rows, group_bytes=groups,
    total_conservative_bytes=total, ceiling_bytes=16*K*K,
    remaining_bytes=16*K*K-total,
    protected_slots=protected_slots, protected_limit_bytes=2*K*K,
    protected_slot_sum_bytes=sum(row['cap_bytes'] for row in protected_slots.values()),
    protected_unassigned_bytes=2*K*K-sum(row['cap_bytes'] for row in protected_slots.values()),
    original_package_allocation_bytes=2*K*K,
    incremental_bound_bytes=total-2*K*K,
    template_serialization_bounds={k:dict(serialized_upper_bytes=v[0],allocated_bytes=v[1])
                                   for k,v in templates.items()},
    source_refs=source_refs,
    historical_costs=dict(E03_seconds_unchanged=577.320322292071,
                          E04_seconds_unchanged=82.65840783398016),
    limitations=['Proposed caps require runtime/preflight enforcement before lease.',
                 'No time bound, physical-volume bound or OS cleanup guarantee inferred.',
                 'R2 source inventory and changed-source hashes must be frozen later.',
                 'Source preparation/review elapsed and IO overhead unknown, not zero.'])
if total > 16*K*K:
    raise RuntimeError('proposed exact allocation exceeds16MiB')
artifact['source_analysis_script_seconds_before_write'] = time.perf_counter()-START
(HERE / 'BYTE_SCHEDULE.json').write_bytes(json.dumps(artifact, indent=2, sort_keys=True).encode()+b'\n')
print(json.dumps(dict(groups=groups,total_bytes=total,remaining_bytes=16*K*K-total,
                     templates=artifact['template_serialization_bounds'])))
