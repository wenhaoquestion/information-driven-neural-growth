"""Independent read-only engineering evidence audit; no learner/NumPy imports.

This module never executes a child, publishes a certificate, resumes a Journal
or calls normal scientific load. The outside supervisor owns process evidence,
single-use authority and the final durable certificate commit. Full scientific
acceptance intentionally remains unavailable in this source revision.
"""
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import time


class EvidenceRejected(RuntimeError):
    pass


SCHEMA = 'R04-E05-R1-evidence-v1'
PLAN_SCHEMA = 'R04-E05-R3-engineering-plan-v1'
MAX_JSON_BYTES = 2 * 1024 ** 2
MAX_FILES = 440
MAX_ENCODED_PATH = 2048


def _require(condition, message):
    if not condition:
        raise EvidenceRejected(message)


def _pairs(items):
    result = {}
    for key, value in items:
        _require(key not in result, 'duplicate JSON key')
        result[key] = value
    return result


def _constant(value):
    raise EvidenceRejected('nonfinite JSON constant: ' + value)


def _integer(value, name):
    _require(type(value) is int and value >= 0, name + ' must be a nonnegative integer')
    return value


def _number(value, name):
    _require(type(value) in (int, float) and math.isfinite(value) and value >= 0,
             name + ' must be finite and nonnegative')
    return value


def _path(root, relative):
    _require(isinstance(relative, str) and relative and not Path(relative).is_absolute(),
             'expected a nonempty root-relative evidence path')
    _require('..' not in Path(relative).parts, 'evidence path traversal')
    result = Path(root).absolute() / relative
    for parent in (result, *result.parents):
        _require(not parent.is_symlink(), 'evidence symlink')
        if parent == Path(root).absolute():
            return result
    raise EvidenceRejected('evidence path outside root')


def _fresh(path, files, counters, limit=MAX_JSON_BYTES):
    """Read bounded opaque bytes; typed model arrays are never decoded here."""
    path = Path(path).absolute()
    _require(not path.is_symlink(), 'evidence symlink')
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0)
    fd = os.open(path, flags)
    primary = None
    try:
        info = os.fstat(fd)
        _require(stat.S_ISREG(info.st_mode) and info.st_size <= limit,
                 'nonregular or oversized evidence file')
        pieces = []
        size = 0
        while True:
            raw = os.read(fd, min(65536, limit + 1 - size))
            if not raw:
                break
            pieces.append(raw)
            size += len(raw)
            _require(size <= limit, 'evidence grew beyond admitted bound')
        _require(size == info.st_size, 'evidence changed during read')
        raw = b''.join(pieces)
    except BaseException as exc:
        primary = exc
        raise
    finally:
        try:
            os.close(fd)
        except BaseException as exc:
            if primary is None:
                raise
            if hasattr(primary, 'add_note'):
                primary.add_note('secondary evidence close failure: ' + str(exc))
    digest = hashlib.sha256(raw).hexdigest()
    name = str(path)
    _require(len(json.dumps(name, ensure_ascii=False).encode('utf-8')) <= MAX_ENCODED_PATH,
             'evidence path exceeds finite byte schedule')
    _require(name in files or len(files) < MAX_FILES, 'evidence map exceeds finite entry cap')
    _require(name not in files or files[name] == digest, 'evidence changed between fresh reads')
    files[name] = digest
    counters['fresh_read_bytes'] += len(raw)
    counters['fresh_hashed_bytes'] += len(raw)
    counters['fresh_file_reads'] += 1
    return raw


def _json(path, files, counters):
    return json.loads(_fresh(path, files, counters), object_pairs_hook=_pairs,
                      parse_constant=_constant)


def _tree_hashes(root, files, counters, byte_limit):
    """Fresh census and byte hashes, not a claim of exact OS syscall counts."""
    pending = [Path(root).absolute()]
    physical = count = 0
    while pending:
        directory = pending.pop()
        _require(not directory.is_symlink(), 'evidence directory symlink')
        with os.scandir(directory) as entries:
            for entry in entries:
                info = entry.stat(follow_symlinks=False)
                _require(not stat.S_ISLNK(info.st_mode), 'evidence tree symlink')
                if stat.S_ISDIR(info.st_mode):
                    pending.append(Path(entry.path))
                else:
                    _require(stat.S_ISREG(info.st_mode), 'nonregular evidence artifact')
                    count += 1
                    physical += info.st_size
                    _require(count <= MAX_FILES and physical <= byte_limit,
                             'evidence tree exceeds admitted resource bound')
                    _fresh(entry.path, files, counters, limit=byte_limit)
    return {'files': count, 'physical_bytes': physical}


def _supervisor_evidence(attempt_root, supervisor, plan, files, counters):
    """The caller must be the pinned attempts.Supervisor, not child context."""
    root = Path(attempt_root).absolute()
    _require(isinstance(supervisor, dict), 'missing independent supervisor context')
    claim = _json(root / 'claim.json', files, counters)
    _require(claim == supervisor['claim'], 'supervisor claim differs from disk')
    claim_hash = files[str(root / 'claim.json')]
    _require(claim_hash == supervisor['claim_sha256'], 'claim digest mismatch')
    spec = claim['spec']
    _require(spec == supervisor['spec'], 'spec differs from claim')
    id_path = _path(Path(spec['aggregate_root']).absolute(),
                    'outer_attempt_ids/' + hashlib.sha256(spec['attempt_id'].encode()).hexdigest() + '.json')
    id_claim = _json(id_path, files, counters)
    spec_digest = hashlib.sha256(json.dumps(spec, sort_keys=True, separators=(',', ':'),
                                           ensure_ascii=False, allow_nan=False).encode('utf-8')).hexdigest()
    _require(id_claim == {'schema': 'R04-E05-R1-attempt-v1', 'attempt_id': spec['attempt_id'],
                         'root': str(root), 'spec_sha256': spec_digest} and
             claim.get('spec_sha256') == spec_digest,
             'irreversible global attempt-ID claim differs from root/spec')
    plan_path = Path(spec['plan_path']).absolute()
    frozen_plan = _json(plan_path, files, counters)
    _require(frozen_plan == plan and files[str(plan_path)] == spec['plan_sha256'],
             'plan is not the exact frozen supervisor plan')
    _require(plan.get('schema') == PLAN_SCHEMA and plan.get('kind') == 'engineering',
             'wrong engineering evidence plan')

    process = _json(root / 'exit.json', files, counters)
    report = _json(root / 'child_report.json', files, counters)
    _require(process == supervisor['process_receipt'] and
             files[str(root / 'exit.json')] == supervisor['process_receipt_sha256'],
             'exit evidence differs from actual owned-Popen observation')
    _require(report == supervisor['child_report'] and
             files[str(root / 'child_report.json')] == supervisor['child_report_sha256'],
             'child report differs from attempts-verified inventory')
    _require(process.get('claim_sha256') == claim_hash and
             type(process.get('exit_code')) is int and process['exit_code'] == 0 and
             process.get('reaped') is True and process.get('unresolved_process') is False and
             process.get('mock_process_fixture') is False,
             'owned child did not exit zero and reap without unresolved process')
    _require(report.get('schema') == 'R04-E05-R1-child-report-v1' and
             report.get('claim_sha256') == claim_hash and report.get('success') is True and
             report.get('scientific_poison') is False and report.get('mock_process_fixture') is False,
             'failed or poisoned child report')
    for key in ('start_sha256', 'child_pid', 'parent_pid'):
        _require(process.get(key) == report.get(key), 'process/report identity mismatch')
    _require(isinstance(spec.get('sources'), dict) and spec['sources'], 'missing frozen sources')
    for name, digest in spec['sources'].items():
        _fresh(Path(name).absolute(), files, counters)
        _require(files[str(Path(name).absolute())] == digest, 'source digest mismatch')
    freeze_path = Path(spec['source_freeze_path']).absolute()
    _fresh(freeze_path, files, counters)
    _require(files[str(freeze_path)] == spec['source_freeze_sha256'], 'source freeze digest mismatch')
    runtime_path = Path(spec['aggregate_root']).absolute() / 'RUNTIME_BINDING.json'
    _fresh(runtime_path, files, counters, limit=16384)
    _require(files[str(runtime_path)] == spec.get('runtime_binding_sha256') ==
             plan.get('runtime_binding_sha256'), 'runtime binding digest mismatch')
    return root, spec, report, claim_hash


def _protected_remainder(counter):
    caps = dict(cert=1048576, pre_resource=65536, parent_outcome=65536,
        deadline_breach=8192, actual_exit=4096, child_report=131072,
        test_result=65536, assertions=131072, out_claim=16384,
        out_events=16384, out_console=65536, out_outcome=16384, out_failure=16384)
    debits = counter.get('protected_debits')
    _require(counter.get('schema') == 'R04-E05-R3-aggregate-v1' and
             counter.get('protected_initial_bytes') == 2097152 and
             isinstance(debits, dict) and set(debits) == set(caps),
             'persistent closure protection identity mismatch')
    spent = 0
    for name, cap in caps.items():
        amount = _integer(debits[name], 'protected slot debit')
        _require(amount <= cap, 'protected slot overdraw')
        spent += amount
    remaining = _integer(counter['remaining_protection'], 'remaining protection')
    _require(spent + remaining == 2097152, 'closure protection was reset or overdrawn')
    return remaining


def _resource_evidence(spec, files, counters, claim_hash, process_hash):
    limits = spec['resource_limits']
    seconds = _number(limits['seconds'], 'admitted seconds')
    ceiling = _integer(limits['aggregate_bytes'], 'aggregate bytes')
    _require(seconds > 0 and ceiling > 0 and limits['threads'] == 1,
             'missing bounded one-worker resource admission')
    outside_claim = Path(spec['aggregate_root']).absolute() / 'outside_launch/claim.json'
    _fresh(outside_claim, files, counters)
    _require(files[str(outside_claim)] == spec.get('outside_launch_sha256'),
             'outside launch identity changed')
    schedule = Path(spec['aggregate_root']).absolute() / 'resource/BYTE_SCHEDULE.json'
    _fresh(schedule, files, counters)
    _require(files[str(schedule)] == spec.get('byte_schedule_sha256'), 'finite schedule changed')
    receipt = _json(Path(spec['resource_receipt_path']).absolute(), files, counters)
    _require(receipt.get('schema') == 'R04-E05-R3-resource-v1' and
             receipt.get('attempt_claim_sha256') == claim_hash and
             receipt.get('process_receipt_sha256') == process_hash and
             receipt.get('plan_sha256') == spec['plan_sha256'] and
             _number(receipt['reserved_seconds'], 'reserved seconds') == seconds and
             _number(receipt['charged_seconds'], 'charged seconds') == seconds,
             'external audit requires full admitted reservation charged')
    _require(_number(receipt['measured_seconds_before_certification'], 'observed seconds') <= seconds and
             receipt.get('resource_error') is None and receipt.get('child_reaped') is True and
             type(receipt.get('exit_code')) is int and receipt['exit_code'] == 0 and
             receipt.get('threads') == 1,
             'failed, incomplete or over-limit resource evidence')
    _require(receipt.get('aggregate_bytes_limit') == ceiling and
             receipt.get('counter_publication_unresolved') is False and
             receipt.get('outside_seconds') == limits.get('outside_seconds') == 45.0 and
             receipt.get('outside_launch_sha256') == spec.get('outside_launch_sha256') and
             receipt.get('byte_schedule_sha256') == spec.get('byte_schedule_sha256') and
             receipt.get('runtime_binding_sha256') == spec.get('runtime_binding_sha256') and
             isinstance(receipt.get('finite_preflight'), dict) and
             receipt['finite_preflight'].get('byte_schedule_sha256') == spec['byte_schedule_sha256'] and
             limits.get('protected_bytes') == 2097152 and
             receipt.get('source_freeze_sha256') == spec['source_freeze_sha256'] and
             receipt.get('prior_E03_seconds') == 577.320322292071 and
             receipt.get('prior_E04_seconds') == 82.65840783398016,
             'unresolved or mismatched aggregate accounting')
    reconciliation = receipt['budget_reconciliation']
    counter = reconciliation['counter']
    retained = _integer(counter['retained'], 'retained bytes')
    reserved = _integer(counter['reserved'], 'pending reserved bytes')
    allowance = 8192  # Source-bound AggregateBudget.COUNTER_ALLOWANCE, not free space.
    _require(counter['limit'] == ceiling and
             reconciliation.get('outstanding_reservations_are_conservative') is True and
             _integer(reconciliation['physical']['bytes'], 'physical bytes') <= retained + reserved,
             'physical inventory is not covered by conservative counter')
    protected = _protected_remainder(counter)
    _require(retained + reserved + allowance + protected <= ceiling, 'aggregate reservation exceeds limit')
    deadline = _number(receipt['deadline_epoch'], 'external publication deadline')
    _require(time.time() < deadline, 'external evidence audit deadline expired')
    # The external supervisor still enforces time/space through certificate
    # publication; this audit cannot certify future completion or acknowledgement.
    return dict(admitted_seconds=seconds, charged_seconds=seconds,
                admitted_bytes=ceiling, retained_bytes=retained,
                reserved_bytes=reserved, counter_allowance_bytes=allowance,
                threads=1, deadline_epoch=deadline, certificate_commit_still_required=True)


def _fresh_aggregate(spec, counters):
    """Recheck mutable resource instrumentation without permanently binding it.

    Certificate writes legitimately change this counter. Its point-in-time hash
    is reported separately; it is never part of immutable evidence_files.
    The supervisor must continue quota enforcement through its final commit.
    """
    root = Path(spec['aggregate_root']).absolute()
    mutable = {}
    counter_path = _path(root, '.aggregate_counter.json')
    counter = _json(counter_path, mutable, counters)
    ceiling = spec['resource_limits']['aggregate_bytes']
    _require(counter.get('schema') == 'R04-E05-R3-aggregate-v1' and counter.get('limit') == ceiling,
             'fresh aggregate counter identity mismatch')
    retained = _integer(counter['retained'], 'fresh retained bytes')
    reserved = _integer(counter['reserved'], 'fresh pending reserved bytes')
    protected = _protected_remainder(counter)
    _require(retained + reserved + 8192 + protected <= ceiling, 'fresh aggregate reservations exceed quota')
    physical = count = 0
    pending = [root]
    while pending:
        directory = pending.pop()
        _require(not directory.is_symlink(), 'aggregate directory symlink')
        with os.scandir(directory) as entries:
            for entry in entries:
                info = entry.stat(follow_symlinks=False)
                if stat.S_ISDIR(info.st_mode):
                    pending.append(Path(entry.path))
                else:
                    # Match AggregateBudget's size-only handling of deliberate
                    # corruption links. Never follow their targets.
                    _require(stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode),
                             'nonregular aggregate artifact')
                    if directory == root and entry.name in (
                            '.aggregate_counter.json', '.aggregate_counter.lock'):
                        continue
                    count += 1
                    physical += info.st_size
                    _require(count <= MAX_FILES and physical + 8192 <= ceiling,
                             'fresh aggregate physical quota exceeded')
    _require(physical <= retained + reserved, 'fresh aggregate has unaccounted growth')
    return dict(counter_sha256=mutable[str(counter_path)], retained_bytes=retained,
                reserved_bytes=reserved, physical_bytes=physical, files=count,
                mutable_counter_not_permanent_certificate_evidence=True)


def _assertion_inventory(plan, output_root, files, counters):
    """Check every frozen assertion identity; mocked certificates prove no exit."""
    saved = _json(_path(output_root, plan['assertions_path']), files, counters)
    _require(saved.get('engineering_assertions_only') is True and
             saved.get('scientific_fixture_data_used') is False, 'assertion evidence scope mismatch')
    rows = saved['rows']
    fixtures = plan['fixtures']
    _require(len(rows) == len(fixtures) and len({r['trial_name'] for r in rows}) == len(rows) and
             {r['trial_name'] for r in rows} == {f['trial_name'] for f in fixtures},
             'assertion fixture inventory differs from frozen plan')
    actual = {r['trial_name']: r for r in rows}
    for fixture in fixtures:
        name = fixture['trial_name']
        relative = fixture['root']
        if relative is None:
            relative = 'fixtures/' + hashlib.sha256(name.encode()).hexdigest()[:24] + '/cohort'
        if 'expected_assertion' in fixture:
            detail = fixture['expected_assertion']
        else:
            _require('expected_calls' in fixture and 'expected_stages' in fixture,
                     'unverifiable assertion fields require explicit frozen expected_assertion')
            detail = dict(calls=[r['name'] for r in fixture['expected_calls']],
                          stages=fixture['expected_stages'],
                          charge=sum(r['charge'] for r in fixture['expected_calls']))
        expected = dict(trial_name=name, root=str(_path(output_root, relative)),
                        outcome=fixture['outcome'], calls=detail['calls'], stages=detail['stages'],
                        charge=detail['charge'], engineering_assertions_only=True,
                        scientific_data_use=False)
        _require(actual[name] == expected and actual[name]['engineering_assertions_only'] is True and
                 actual[name]['scientific_data_use'] is False, 'fixture assertion row differs from plan')
    quarantined = saved['expected_quarantined']
    _require(len(quarantined) == len(set(quarantined)) and set(quarantined) ==
             {f['trial_name'] for f in fixtures if f['outcome'] != 'complete'},
             'quarantined assertion set differs from complete frozen inventory')
    mock_rows = saved['mock_supervisor_rows']
    expected_mocks = plan['mock_supervisor_cases']
    _require(len(mock_rows) == len(expected_mocks) and
             len({r['name'] for r in mock_rows}) == len(mock_rows) and
             {r['name'] for r in mock_rows} == {r['name'] for r in expected_mocks},
             'mock supervisor assertion inventory differs from plan')
    by_name = {r['name']: r for r in mock_rows}
    for fixture in expected_mocks:
        expected = dict(fixture, outer_root=str(_path(output_root, fixture['outer_root'])), asserted=True)
        row = by_name[fixture['name']]
        _require(row == expected and row.get('asserted') is True and
                 row.get('mock_process_fixture') is True and row.get('scientific_acceptance') is False and
                 row.get('validated_trial_roots') == [], 'mock assertion failed or claims result authority')


def validate_engineering_evidence(*, attempt_root, supervisor, audit_grant, plan, journal_factory):
    """Audit exact frozen diagnostic counts/fixtures; never scientific success.

    journal_factory is the pinned Journal.open_audit, with AuditGrant checked by
    Journal itself. Plan fields are explicit; missing obligations fail closed.
    The supervisor rehashes returned evidence before/after external publication.
    """
    files = {}
    counters = dict(fresh_read_bytes=0, fresh_hashed_bytes=0, fresh_file_reads=0)
    root, spec, report, claim_hash = _supervisor_evidence(
        attempt_root, supervisor, plan, files, counters)
    resources = _resource_evidence(spec, files, counters, claim_hash,
                                   supervisor['process_receipt_sha256'])
    output_root = Path(spec['output_root']).absolute()
    aggregate_root = Path(spec['aggregate_root']).absolute()
    _require(output_root != aggregate_root and aggregate_root in output_root.parents and
             aggregate_root in root.parents, 'output/attempt must lie within admitted aggregate root')
    result = _json(_path(output_root, plan['result_path']), files, counters)
    wanted_ids = plan['expected_test_ids']
    _require(isinstance(wanted_ids, list) and wanted_ids and
             len(set(wanted_ids)) == len(wanted_ids) and
             all(isinstance(name, str) and name for name in wanted_ids),
             'nonempty exact planned test identities required')
    _require(result.get('test_ids') == wanted_ids and
             _integer(result['tests_run'], 'tests run') == len(wanted_ids) and
             result.get('errors') == 0 and result.get('failures') == 0 and
             result.get('skipped') == 0 and result.get('success') is True and
             result.get('engineering_assertions_only') is True and
             result.get('full_training_pipeline_executed') is False,
             'test identities/counts/scope incomplete or failed')
    _require(report['result'].get('result_path') == plan['result_path'],
             'worker result does not name the frozen result artifact')
    _assertion_inventory(plan, output_root, files, counters)
    fixtures = plan['fixtures']
    trials = report['trials']
    _require(isinstance(fixtures, list) and fixtures, 'missing expected retained fixture plan')
    _require(len({f['trial_name'] for f in fixtures}) == len(fixtures), 'duplicate fixture plan')
    _require(len({t['name'] for t in trials}) == len(trials) and
             {f['trial_name'] for f in fixtures} == {t['name'] for t in trials},
             'missing, duplicate, or unplanned fixture trial')
    by_name = {t['name']: t for t in trials}
    validated = []
    quarantined = []
    for fixture in fixtures:
        trial = by_name[fixture['trial_name']]
        _require(trial.get('fixture') is True, 'engineering plan contains a scientific trial')
        outcome = fixture['outcome']
        if outcome == 'pre_journal_failure':
            _require(fixture['root'] is None and trial.get('root') is None and
                     trial.get('poisoned') is True and isinstance(trial.get('failure'), dict),
                     'expected pre-Journal fixture failure missing')
            quarantined.append(trial['name'])
            continue
        _require(outcome in ('complete', 'audit_reject', 'quarantined_audit_valid'),
                 'unsupported fixture outcome')
        trial_root = _path(output_root, fixture['root'])
        _require(trial.get('root') == str(trial_root), 'fixture root differs from retained trial')
        sources = {str(_path(output_root, name)): digest for name, digest in fixture['sources'].items()}
        kwargs = dict(fixture['journal_kwargs'])
        _require(set(kwargs).issubset({'control_dir', 'cap', 'storage_limit', 'deadline_seconds',
            'snapshot_limits', 'metadata_limit', 'max_calls', 'max_stages'}), 'unreviewed audit constructor option')
        if 'control_dir' in kwargs:
            kwargs['control_dir'] = _path(output_root, kwargs['control_dir'])
        if outcome == 'audit_reject':
            _require(trial.get('poisoned') is True and isinstance(trial.get('failure'), dict),
                     'expected failed fixture was not quarantined')
            try:
                audit = journal_factory(trial_root, sources=sources, config=fixture['config'],
                                        authority=audit_grant, **kwargs)
                audit.audit_snapshot()
            except Exception as exc:
                _require(type(exc).__name__ == fixture['audit_error_class'] and
                         isinstance(fixture['audit_error_contains'], str) and
                         bool(fixture['audit_error_contains']) and
                         fixture['audit_error_contains'] in str(exc),
                         'fixture audit failed for an unplanned reason')
            else:
                raise EvidenceRejected('failed fixture unexpectedly validates')
            quarantined.append(trial['name'])
            continue
        if outcome == 'quarantined_audit_valid':
            _require(trial.get('poisoned') is True and isinstance(trial.get('failure'), dict),
                     'valid-looking failed fixture lacks required quarantine')
        else:
            _require(trial.get('poisoned') is False and trial.get('failure') is None,
                     'complete fixture has failed evidence')
        audit = journal_factory(trial_root, sources=sources, config=fixture['config'],
                                authority=audit_grant, **kwargs)
        snapshot = audit.audit_snapshot()  # Fresh all-retained-byte guard, no array decode.
        expected_calls = fixture['expected_calls']
        expected_complete = True if outcome == 'complete' else fixture['expected_complete']
        _require(type(expected_complete) is bool and snapshot.get('complete') is expected_complete and
                 [r['name'] for r in snapshot['records']] == [r['name'] for r in expected_calls],
                 'fixture calls/completion differ from plan')
        for actual, expected in zip(snapshot['records'], expected_calls):
            _require(_integer(actual['receipt']['actual_charge'], 'actual call work') ==
                     _integer(expected['charge'], 'planned call work'), 'fixture work mismatch')
        _require(snapshot['total'] == sum(r['charge'] for r in expected_calls),
                 'fixture work sum mismatch')
        _require(list(snapshot['stages']) == fixture['expected_stages'], 'fixture stage plan incomplete')
        if expected_complete:
            _require(snapshot['completion']['required_calls'] == fixture['expected_required_calls'],
                     'fixture terminal plan incomplete')
        if outcome == 'complete':
            validated.append(str(trial_root))
        else:
            quarantined.append(trial['name'])
    # Inventory each distinct retained tree once, even when one contains the
    # other. Sibling output roots remain bound by the frozen spec/aggregate.
    if root == output_root or root in output_root.parents:
        roots = [root]
    elif output_root in root.parents:
        roots = [output_root]
    else:
        roots = [root, output_root]
    inventories = {str(item): _tree_hashes(item, files, counters, resources['admitted_bytes'])
                   for item in roots}
    fresh_aggregate = _fresh_aggregate(spec, counters)
    _require(sum(row['physical_bytes'] for row in inventories.values()) <=
             fresh_aggregate['retained_bytes'] + fresh_aggregate['reserved_bytes'],
             'retained attempt is larger than current conservative aggregate account')
    _require(time.time() < resources['deadline_epoch'], 'external evidence audit exhausted reservation')
    return dict(schema=SCHEMA, accepted=True, kind='engineering',
                attempt_claim_sha256=claim_hash, plan_sha256=spec['plan_sha256'],
                evidence_files=files, validated_trial_roots=validated,
                resource_summary=dict(resources, retained_tree_inventories=inventories,
                                      final_fresh_aggregate=fresh_aggregate,
                                      audit_read_hash_counters=counters),
                expected_quarantined_fixture_trials=quarantined,
                mock_process_fixture=False, scientific_acceptance=False,
                child_success_alone_never_sufficient=True)


SCIENTIFIC_UNIMPLEMENTED_OBLIGATIONS = (
    'source-bound complete cohort payload topology and storage/time admission',
    'exact frozen seed/arm/call/stage inventory without adverse-outcome filtering',
    'all 120 epochs, all 25 checkpoints and full discarded tails per fit',
    'earliest minimum gate-CE checkpoint, full restored state and exact work sums',
    'every selected candidate/scratch unit ID, immediate deletion, recovery epochs 120/121',
    'fresh all-byte/source/resource checks and externally observed exit-zero/reap without poison',
    'separate successful durable external certificate commit and detached read-only release',
)


def validate_scientific_evidence(*, attempt_root, supervisor, audit_grant, plan, journal_factory):
    """No fallback to engineering evidence or child assertions is permitted."""
    raise EvidenceRejected('Scientific acceptance is unimplemented and unadmitted: ' +
                           '; '.join(SCIENTIFIC_UNIMPLEMENTED_OBLIGATIONS))
