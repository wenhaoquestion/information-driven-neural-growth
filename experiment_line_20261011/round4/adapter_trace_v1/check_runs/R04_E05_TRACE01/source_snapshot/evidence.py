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
import struct
import time


class EvidenceRejected(RuntimeError):
    pass


SCHEMA = 'R04-E05-R1-evidence-v1'
PLAN_SCHEMA = 'R04-E05-TRACE01-engineering-plan-v1'
MAX_JSON_BYTES = 2 * 1024 ** 2
MAX_FILES = 440
MAX_PHYSICAL_FILES = 450
MAX_ENCODED_PATH = 1024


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
    _require(spec.get('case_matrix_sha256') == plan.get('case_matrix_sha256'),
             'spec matrix differs from frozen plan')
    return root, spec, report, claim_hash


def _protected_remainder(counter):
    caps = dict(cert=1048576, pre_resource=65536, parent_outcome=65536,
        deadline_breach=8192, actual_exit=4096, child_report=131072,
        test_result=65536, assertions=131072, out_claim=16384,
        out_events=16384, out_console=65536, out_outcome=16384, out_failure=16384)
    debits = counter.get('protected_debits')
    _require(counter.get('schema') == 'R04-E05-TRACE01-aggregate-v1' and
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
    _require(receipt.get('schema') == 'R04-E05-TRACE01-resource-v1' and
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
             receipt.get('outside_seconds') == limits.get('outside_seconds') == 90.0 and
             receipt.get('outside_launch_sha256') == spec.get('outside_launch_sha256') and
             receipt.get('byte_schedule_sha256') == spec.get('byte_schedule_sha256') and
             receipt.get('runtime_binding_sha256') == spec.get('runtime_binding_sha256') and
             receipt.get('case_matrix_sha256') == spec.get('case_matrix_sha256') and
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
    _require(counter.get('schema') == 'R04-E05-TRACE01-aggregate-v1' and counter.get('limit') == ceiling,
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
                    _require(count <= MAX_PHYSICAL_FILES and physical + 8192 <= ceiling,
                             'fresh aggregate physical quota exceeded')
    _require(physical <= retained + reserved, 'fresh aggregate has unaccounted growth')
    return dict(counter_sha256=mutable[str(counter_path)], retained_bytes=retained,
                reserved_bytes=reserved, physical_bytes=physical, files=count,
                mutable_counter_not_permanent_certificate_evidence=True)


# Finite two-trace audit. No Journal/NumPy imports, model deserialization,
# execution capability, or scientific grant is constructed here.
def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False).encode('utf-8')


def _journal_json(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=True, allow_nan=False).encode('utf-8')


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _names(path):
    _require(path.is_dir() and not path.is_symlink(), 'missing/linked evidence directory')
    return {entry.name for entry in path.iterdir()}


def _journal_record(path, files, counters):
    raw = _fresh(path, files, counters)
    value = json.loads(raw, object_pairs_hook=_pairs, parse_constant=_constant)
    _require(raw == _journal_json(value), 'noncanonical Journal record')
    return value, raw


def _trace_model(mode):
    _require(mode in ('unchanged', 'all_new'), 'unplanned trace mode')
    n, a = 32, 18
    changed = 0 if mode == 'unchanged' else a
    unique = a + n * changed
    entry = a * (n - 1) + changed * n * (n - 1) // 2
    return dict(length=n, mode=mode, initial_objects=a, new_objects_per_call=changed,
        unique_objects=unique, entry_guard_object_hash_visits=entry,
        old_array_appearances_per_call=3 * a, old_retained_array_appearances=3 * a * n,
        old_two_full_guard_historical_array_visits=3 * a * n * n)


def _expected_state(step, mode, objects):
    """Known synthetic integer-valued payloads, compared as opaque typed bytes.

    Struct creates reference bytes for this finite diagnostic only. No bytes
    read from disk are converted to model arrays or floating-point values.
    """
    delta = step if mode == 'all_new' else 0
    def array(serial, shape, integer):
        size = math.prod(shape)
        code, dtype = ('q', '<i8') if integer else ('d', '<f8')
        raw = b''.join(struct.pack('<' + code, serial * 100000 + i + delta) for i in range(size))
        header = dict(dtype=dtype, shape=list(shape), order='C', nbytes=len(raw))
        encoded = _canonical(header)
        identifier = _sha(b'R04-E04-TYPED-ARRAY-v2\0' + struct.pack('>Q', len(encoded)) + encoded + raw)
        objects[identifier] = (header, raw)
        return {'t': 'array', 'ref': {k: header[k] for k in ('dtype', 'shape', 'nbytes')} | {'id': identifier}}
    def dictionary(value):
        return {'t': 'dict', 'v': [[key, value[key]] for key in sorted(value)]}
    serial, state = 1, {}
    for group in ('p', 'm', 'v', 'age'):
        members = {}
        for name, shape in (('w', (5, 4)), ('b', (4,)), ('v', (4, 6)), ('bo', (6,))):
            members[name] = array(serial, shape, group == 'age')
            serial += 1
        state[group] = dictionary(members)
    state['ids'] = array(17, (4,), True)
    state['born'] = array(18, (4,), True)
    state['step'] = {'t': 'atom', 'v': step}
    state['next_id'] = {'t': 'atom', 'v': 1800004}
    return dictionary(state)


def _trace_pool(directory, limits, expected_objects, files, counters):
    _require(_names(directory) == {'FORMAT.json', 'admissions.jsonl', 'objects.pack'}, 'unexpected pool members')
    fmt_raw = _fresh(directory / 'FORMAT.json', files, counters, 16384)
    fmt = json.loads(fmt_raw, object_pairs_hook=_pairs, parse_constant=_constant)
    _require(fmt == dict(version=2, directory=str(directory), limits=limits,
                        domain='R04-E04-TYPED-ARRAY-v2-NUL') and fmt_raw == _canonical(fmt), 'pool format differs')
    log = _fresh(directory / 'admissions.jsonl', files, counters, 1024 * 1024)
    pack = _fresh(directory / 'objects.pack', files, counters, 65536)
    lines = log.splitlines(keepends=True)
    _require(len(lines) == 2 * len(expected_objects), 'open/missing/excess pool admission')
    chain, offset, seen = _sha(fmt_raw), 0, set()
    for index in range(len(expected_objects)):
        opened_raw, closed_raw = lines[2 * index:2 * index + 2]
        opened = json.loads(opened_raw, object_pairs_hook=_pairs, parse_constant=_constant)
        closed = json.loads(closed_raw, object_pairs_hook=_pairs, parse_constant=_constant)
        identifier = opened['id']
        _require(identifier in expected_objects and identifier not in seen, 'unknown/duplicate typed object')
        header, wanted = expected_objects[identifier]
        raw = pack[offset:offset + header['nbytes']]
        encoded = _canonical(header)
        _require(raw == wanted and identifier == _sha(b'R04-E04-TYPED-ARRAY-v2\0' +
                 struct.pack('>Q', len(encoded)) + encoded + raw), 'fresh typed bytes differ')
        _require(opened == dict(version=2, event='open', seq=index + 1, id=identifier,
                 offset=offset, header=header, previous_record_sha256=chain) and
                 opened_raw == _canonical(opened) + b'\n', 'open admission chain differs')
        chain = _sha(opened_raw)
        _require(closed == dict(version=2, event='close', seq=index + 1, id=identifier,
                 open_record_sha256=chain, previous_record_sha256=chain) and
                 closed_raw == _canonical(closed) + b'\n', 'close admission chain differs')
        chain, offset = _sha(closed_raw), offset + len(raw)
        seen.add(identifier)
    _require(seen == set(expected_objects) and offset == len(pack), 'pool has orphan or unreferenced tail')
    return {'objects': len(seen), 'pack_bytes': len(pack), 'admission_lines': len(lines)}


def _counter_map(value, label):
    _require(type(value) is dict and value, label + ' missing')
    for key, number in value.items():
        _number(number, label + '.' + key)
    return value


def _trace_counters(row, assertion, expected):
    mode = expected['mode']
    unique = expected['unique_objects']
    combined = expected['entry_guard_object_hash_visits'] + 2 * unique
    boundaries = assertion['boundaries']
    _require(row['timer_boundaries'] == boundaries, 'counter boundaries differ')
    initial = _counter_map(boundaries['initial_pool_io'], 'initial pool')
    entry = _counter_map(boundaries['entry_pool_io'], 'entry pool')
    initial_io = _counter_map(boundaries['initial_io'], 'initial Journal')
    after = _counter_map(row['after_calls_io'], 'after calls')
    final = _counter_map(row['final_io'], 'timed final')
    post = _counter_map(row['post_timer_load_io'], 'post timer live load')
    pool = _counter_map(row['pool_io'], 'timed pool')
    _require(initial['strict_guards'] == 1 and entry['strict_guards'] == 2 and
             initial['unique_objects_hashed'] == entry['unique_objects_hashed'] == 0 and
             initial_io['pool_unique_objects_hashed'] == 0 and
             row['initial_entry_unique_counter'] == assertion['initial_entry_unique_counter'] == 0,
             'initial empty pool/guard counters differ')
    _require(after['pool_strict_guards'] == 34 and final['pool_strict_guards'] == 38 and
             post['pool_strict_guards'] == 39 and
             after['pool_unique_objects_hashed'] == combined and
             final['pool_unique_objects_hashed'] == combined + 4 * unique and
             post['pool_unique_objects_hashed'] == combined + 5 * unique and
             pool['unique_objects_hashed'] == final['pool_unique_objects_hashed'] and
             pool['new_objects'] == unique and pool['snapshot_schema_walks'] == 64 and
             after['pool_snapshot_schema_walks'] == 64 and
             pool['metadata_cache_entries'] == 64 and pool['metadata_cache_ref_slots'] == 1728,
             'source-derived guard/schema/reference counters differ')
    _require(all(final['pool_' + key] == value for key, value in pool.items()), 'timed pool/Journal counters disagree')
    guards = boundaries['explicit_guards']
    _require(len(guards) == 2, 'two explicit guard observations required')
    for index, event in enumerate(guards):
        before = _counter_map(event['before'], 'guard before')
        later = _counter_map(event['after'], 'guard after')
        _require(later['strict_guards'] - before['strict_guards'] == 1 and
                 later['unique_objects_hashed'] - before['unique_objects_hashed'] == unique and
                 later['snapshot_schema_walks'] == before['snapshot_schema_walks'] == 64,
                 'explicit guard did not hash every object freshly')
        if index == 0:
            _require(all(after['pool_' + key] == value for key, value in before.items()), 'first guard boundary differs')
        else:
            _require(before == guards[index - 1]['after'], 'unrecorded explicit guard transition')
    mechanism = row['metadata_cache_mechanism']
    _require(mechanism['v2_guard_schema_walks_source_model'] == 2112 and
             mechanism['v3_guard_schema_walks_observed'] == 64 and
             mechanism['minimum_reduction_factor'] == 2 and
             mechanism['meets_frozen_mechanism_target'] is True and 2 * 64 <= 2112 and
             mechanism['combined_entry_and_tail_object_verifications_expected'] == combined and
             mechanism['v2_elapsed_seconds_rounded'] == {'unchanged': 2.269, 'all_new': 4.334}[mode],
             'frozen mechanism target or historical context differs')
    atomic = row['journal_atomic_writes']
    _require(atomic['attempts'] == atomic['completed'] == 232 and
             sum(v['attempts'] for v in atomic['by_artifact_name'].values()) == 232 and
             sum(v['completed'] for v in atomic['by_artifact_name'].values()) == 232 and
             sum(v['payload_bytes'] for v in atomic['by_artifact_name'].values()) == atomic['payload_bytes'],
             'timed Journal atomic publication inventory differs')
    api = row['python_api_invocations']
    names = ['os.' + n for n in ('open', 'stat', 'lstat', 'fstat', 'scandir', 'fsync', 'replace', 'read', 'write')]
    _require(set(api) == set(names + ['io.open', 'builtins.open']), 'Python API counter scope differs')
    for value in api.values():
        _integer(value, 'Python API count')
    _require(_number(row['elapsed_seconds'], 'trace elapsed') <= 75,
             'trace timed interval exceeds admitted inner attempt')


def _trace_evidence(output, attempt, fixture, trial, claim_hash, files, counters):
    directory = _path(output, fixture['root'])
    mode, label, name = fixture['mode'], fixture['label'], fixture['trial_name']
    _require(fixture['length'] == 32 and label == '32_' + mode and name == 'tracebench_v3.' + label,
             'trace identity differs')
    expected = _trace_model(mode)
    _require(fixture['expected'] == expected and trial.get('fixture') is True and
             trial.get('root') == str(directory) and trial.get('poisoned') is False and
             trial.get('failure') is None, 'trace failed, poisoned, or differently configured')
    slug = _sha(name.encode())[:24]
    record_dir = attempt / 'trials' / slug
    _require(_names(record_dir) == {'trial.json', 'journal.json'}, 'trace has poison/orphan trial record')
    trial_record = _json(record_dir / 'trial.json', files, counters)
    _require(trial_record == dict(schema='R04-E05-R1-attempt-v1', name=name, fixture=True,
             root=str(directory.parent), claim_sha256=claim_hash), 'trial admission differs')
    binding = _json(record_dir / 'journal.json', files, counters)
    identity = binding['identity']
    _require(binding['trial_name'] == name and binding['claim_sha256'] == claim_hash and
             binding['identity_sha256'] == trial['identity_sha256'] == _sha(_canonical(identity)),
             'trace ownership binding differs')
    sources = {str(_path(output, key)): value for key, value in fixture['sources'].items()}
    limits = identity['limits_identity']
    _require(identity['root'] == str(directory) and identity['sources'] == sources and
             identity['config'] == fixture['config'] and limits['root'] == str(directory) and
             limits['sources'] == sources and limits['config'] == fixture['config'], 'trace identity differs')
    kwargs = fixture['journal_kwargs']
    _require(all(limits[key] == kwargs[key] for key in ('cap', 'storage_limit', 'deadline_seconds',
             'metadata_limit', 'max_calls', 'max_stages', 'index_limit', 'snapshot_limits')) and
             limits['control_dir'] == str(_path(output, kwargs['control_dir'])), 'trace resource identity differs')
    for path, digest in sources.items():
        _require(_sha(_fresh(path, files, counters)) == digest, 'trace source changed')
    control = _json(_path(output, kwargs['control_dir']) / 'CONTROL.json', files, counters)
    _require(control == {'mode': 'active', 'round': 'round04'}, 'trace control differs')
    _require(_json(directory.parent / 'ADMISSION.json', files, counters) == expected, 'trace admission model differs')
    _require(_names(directory) == {'.journal.lock', 'cohort.json', 'registry.json', 'stage_registry.json',
             'completion.json', 'calls', 'stages', 'objects'}, 'orphan/failure/missing trace root artifact')
    cohort, cohort_raw = _journal_record(directory / 'cohort.json', files, counters)
    _require(cohort['identity'] == limits and cohort['deadline_epoch'] == cohort['created_epoch'] + 25,
             'trace cohort/deadline differs')
    cohort_hash = _sha(cohort_raw)
    objects, states = {}, []
    for step in range(33):
        states.append(_expected_state(step, mode, objects))
    pool = _trace_pool(directory / 'objects', limits['snapshot_limits'], objects, files, counters)
    _require(pool['objects'] == expected['unique_objects'] and
             pool['pack_bytes'] == 1792 * (1 if mode == 'unchanged' else 33), 'pool formula differs')
    registry, registry_raw = _journal_record(directory / 'registry.json', files, counters)
    call_names = [f'trace/{i:03d}' for i in range(32)]
    call_dirs = [f'{i + 1:08d}_' + _sha(name.encode())[:16] for i, name in enumerate(call_names)]
    _require(_names(directory / 'calls') == set(call_dirs) and registry['schema'] == 2 and
             len(registry['entries']) == 32, 'not the complete exact32call trace')
    previous, receipts = cohort_hash, {}
    for index, (call_name, call_dir) in enumerate(zip(call_names, call_dirs)):
        call = directory / 'calls' / call_dir
        _require(_names(call) == {'intent.json', 'receipt.json', 'before.json', 'output.json'},
                 'trace call failure/orphan/missing artifact')
        intent, intent_raw = _journal_record(call / 'intent.json', files, counters)
        receipt, receipt_raw = _journal_record(call / 'receipt.json', files, counters)
        core = intent['core']
        request = {'index': index, 'mode': mode}
        _require(core['schema'] == 2 and core['sequence'] == index + 1 and core['name'] == call_name and
                 core['stage'] == 'trace' and core['request'] == request and
                 core['request_sha256'] == _sha(_journal_json(request)) and core['reserved'] == 0 and
                 core['committed_before'] == 0 and core['cohort_sha256'] == cohort_hash and
                 core['plan_sha256'] is None and core['sources_sha256'] == _sha(_journal_json(sources)) and
                 core['config_sha256'] == _sha(_journal_json(fixture['config'])) and
                 core['previous_closed_intent_sha256'] == previous and
                 intent['core_sha256'] == _sha(_journal_json(core)) and intent['phase'] == 'closed' and
                 intent['completed_lower_bound'] == 0 and intent['receipt_sha256'] == _sha(receipt_raw),
                 'trace call source/request/closed chain differs')
        _require(registry['entries'][index] == dict(sequence=index + 1, name=call_name,
                 core_sha256=intent['core_sha256']) and receipt['schema'] == 2 and
                 receipt['core_sha256'] == intent['core_sha256'] and receipt['name'] == call_name and
                 receipt['sequence'] == index + 1 and receipt['actual_charge'] ==
                 receipt['completed_before'] == receipt['completed_after'] == 0,
                 'trace call receipt/accounting differs')
        expected_envelopes = {'before': {'version': 2, 'tree': states[index]},
            'output': {'version': 2, 'tree': {'t': 'dict', 'v': [
                ['state', states[index + 1]], ['value', states[index + 1]]]}}}
        for stem, digest in (('before', core['before']['json']), ('output', receipt['output']['json'])):
            snapshot, raw = _journal_record(call / (stem + '.json'), files, counters)
            _require(_sha(raw) == digest and raw == _journal_json(expected_envelopes[stem]) and
                     snapshot == expected_envelopes[stem],
                     'trace exact state/value type, shape, bytes, scalar or snapshot hash differs')
        _counter_map(receipt['io_observed_through_before_receipt'], 'receipt IO')
        # Deltas may legitimately include negative gauges (cache occupancy etc.).
        _require(type(receipt['io_call_delta_through_before_receipt']) is dict,
                 'missing original receipt timer/counter boundary')
        previous, receipts[call_name] = _sha(intent_raw), _sha(receipt_raw)
    stage_dir = '00000001_' + _sha(b'trace')[:16]
    _require(_names(directory / 'stages') == {stage_dir}, 'trace stage inventory differs')
    stage = directory / 'stages' / stage_dir
    _require(_names(stage) == {'intent.json', 'receipt.json'}, 'trace stage unresolved or failed')
    intent, _ = _journal_record(stage / 'intent.json', files, counters)
    receipt, raw = _journal_record(stage / 'receipt.json', files, counters)
    core = intent['core']
    request = {'synthetic_trace': True, 'length': 32, 'mode': mode}
    _require(core == dict(schema=2, sequence=1, name='trace', request=request,
             request_sha256=_sha(_journal_json(request)), cohort_sha256=cohort_hash,
             plan_sha256=None, sources_sha256=_sha(_journal_json(sources)),
             config_sha256=_sha(_journal_json(fixture['config'])), committed_before=0,
             first_call_sequence=1, previous_closed_stage_sha256=cohort_hash) and
             intent == dict(core=core, core_sha256=_sha(_journal_json(core)), phase='closed',
                            receipt_sha256=_sha(raw)), 'trace stage identity differs')
    _require(receipt == dict(schema=2, name='trace', core_sha256=intent['core_sha256'],
             terminal_call='trace/031', terminal_receipt_sha256=receipts['trace/031'],
             call_names=call_names, actual_charge=0, completed_before=0, completed_after=0),
             'trace closedstage receipt differs')
    stage_registry, stage_raw = _journal_record(directory / 'stage_registry.json', files, counters)
    _require(stage_registry == dict(schema=2, entries=[dict(sequence=1, name='trace',
             core_sha256=intent['core_sha256'])]), 'stage registry differs')
    completion, _ = _journal_record(directory / 'completion.json', files, counters)
    wanted = dict(schema=2, cohort_sha256=cohort_hash, plan_sha256=None,
        last_closed_intent_sha256=previous, registry_sha256=_sha(registry_raw),
        stage_registry_sha256=_sha(stage_raw), receipts=receipts,
        required_calls=['trace/031'], total=0)
    _require(all(completion.get(key) == value for key, value in wanted.items()) and
             set(completion) == set(wanted) | {'io_observed_before_completion'},
             'trace completion is not exact full closed prefix')
    _counter_map(completion['io_observed_before_completion'], 'before completion IO')
    row = _json(_path(output, fixture['result_path']), files, counters)
    assertion = _json(_path(output, fixture['assertion_path']), files, counters)
    combined = expected['entry_guard_object_hash_visits'] + 2 * expected['unique_objects']
    asserted = dict(matrix='E05-TR-01-v1', label=label, trial_name=name, root=str(directory),
        calls_completed=32, stage_closed=True, cohort_complete=True,
        exact_final_state_and_value=True, final_step=32, final_next_id=1800004,
        unique_objects=expected['unique_objects'], pack_bytes=pool['pack_bytes'],
        combined_guard_object_visits=combined, schema_walks=64, schema_walk_target_met=True,
        initial_entry_unique_counter=0, post_timer_live_load=True, scientific_release=False)
    _require(all(assertion.get(key) == value for key, value in asserted.items()) and
             set(assertion) == set(asserted) | {'boundaries'}, 'trace assertions incomplete or disagree')
    _require(row['label'] == label and row['trial_name'] == name and row['root'] == str(directory) and
             row['expected'] == expected and row['array_bytes_per_state'] == 1792 and
             row['final_state_and_value_exact'] is True and row['stage_count'] == row['closed_stages'] ==
             row['completion_records'] == 1 and row['failure_records'] == row['failure_retained_bytes'] == 0 and
             row['full_pipeline'] is False and row['model_quality_evidence'] is False,
             'trace result identity/completion differs')
    expected_sizes = {p.name: p.stat().st_size for p in (directory / 'objects').iterdir()}
    _require(row['pool_file_sizes'] == expected_sizes, 'retained pool size report differs')
    metadata_sizes = {}
    for path in directory.rglob('*'):
        if path.is_file() and 'objects' not in path.relative_to(directory).parts:
            category = 'call_records' if 'calls' in path.relative_to(directory).parts else (
                'stage_records' if 'stages' in path.relative_to(directory).parts else path.name)
            metadata_sizes[category] = metadata_sizes.get(category, 0) + path.stat().st_size
    _require(row['retained_metadata_bytes_by_kind'] == metadata_sizes, 'metadata size report differs')
    # The original inventory is taken before the two per-trace publications.
    # Reconstruct that exact local prefix; pair reports live outside this root.
    prefix_bytes = prefix_files = prefix_scans = 0
    pending = [directory.parent]
    while pending:
        parent = pending.pop()
        prefix_scans += 1
        for entry in parent.iterdir():
            _require(not entry.is_symlink(), 'linked trace inventory artifact')
            if entry.is_dir():
                pending.append(entry)
            elif entry.is_file():
                if parent == directory.parent and entry.name in ('ASSERTIONS.json', 'RESULT.json'):
                    continue
                prefix_bytes += entry.stat().st_size
                prefix_files += 1
            else:
                raise EvidenceRejected('nonregular trace inventory artifact')
    _require(row['physical_inventory'] == dict(bytes=prefix_bytes, files=prefix_files,
             symlinks_not_followed=0, directory_scans=prefix_scans, file_stats=prefix_files),
             'reported fixture prefix inventory differs')
    _require(row['old_source_model'] == dict(raw_array_bytes_retained=3 * 32 * 1792,
             two_full_guard_historical_array_bytes=3 * 1792 * 32 * 32,
             npz_member_allowance_upper=3 * 18 * 1024 * 32,
             npz_archive_allowance_upper=2 * 4096 * 32, historical_snapshot_opens=4 * 32 * 32,
             metadata_registry_and_sources='additional, not included in raw-array subtotal'),
             'historical contextual source model differs')
    _trace_counters(row, assertion, expected)
    return row, str(directory)


def validate_engineering_evidence(*, attempt_root, supervisor, audit_grant, plan):
    """Both full traces and exact retained-byte comparisons; release zero roots."""
    files = {}
    counters = dict(fresh_read_bytes=0, fresh_hashed_bytes=0, fresh_file_reads=0)
    root, spec, report, claim_hash = _supervisor_evidence(attempt_root, supervisor, plan, files, counters)
    _require(spec['config'].get('trace_matrix') == plan.get('trace_matrix') == 'E05-TR-01-v1',
             'trace matrix admission differs')
    resources = _resource_evidence(spec, files, counters, claim_hash, supervisor['process_receipt_sha256'])
    _require(resources['admitted_seconds'] == 75 and resources['admitted_bytes'] == 16777216,
             'not the frozen trace reservation')
    output = Path(spec['output_root']).absolute()
    aggregate = Path(spec['aggregate_root']).absolute()
    _require(output != aggregate and aggregate in output.parents and aggregate in root.parents,
             'attempt/output outside aggregate')
    matrix_path = _path(aggregate, plan['case_matrix_path'])
    matrix = _json(matrix_path, files, counters)
    _require(files[str(matrix_path)] == plan['case_matrix_sha256'] and
             matrix['trace_matrix'] == plan['trace_matrix'] and matrix['method_count'] == 1 and
             matrix['trace_count'] == 2 and matrix['calls_per_trace'] == 32 and
             matrix['fixtures'] == plan['fixtures'], 'trace matrix binding differs')
    test_ids = ['test_tracebench_v3.TraceBenchTests.test_predeclared_two_32_call_traces']
    _require(plan['expected_test_ids'] == test_ids and len(plan['fixtures']) == 2 and
             [f['label'] for f in plan['fixtures']] == ['32_unchanged', '32_all_new'],
             'not exact declared pair')
    result = _json(_path(output, plan['result_path']), files, counters)
    _require(result.get('test_ids') == test_ids and result.get('tests_run') == 1 and
             result.get('errors') == result.get('failures') == result.get('skipped') == 0 and
             result.get('success') is True and result.get('engineering_assertions_only') is True and
             result.get('full_training_pipeline_executed') is False and
             report['result'].get('result_path') == plan['result_path'], 'failed/incomplete trace test result')
    design = _json(output / 'tracebench_v3/DESIGN.json', files, counters)
    _require(design['lengths'] == [32] and design['modes'] == ['unchanged', 'all_new'] and
             design['geometry'] == dict(d=5, h=4, c=6, arrays=18) and
             design['v2_results_sha256'] == plan['v2_results_sha256'] and
             design['minimum_schema_walk_reduction_factor'] == 2, 'trace design changed')
    trials = {row['name']: row for row in report['trials']}
    _require(len(trials) == len(report['trials']) == 2 and
             set(trials) == {f['trial_name'] for f in plan['fixtures']}, 'trace trial inventory differs')
    rows, quarantined = [], []
    for fixture in plan['fixtures']:
        row, quarantine = _trace_evidence(output, root, fixture, trials[fixture['trial_name']],
                                          claim_hash, files, counters)
        rows.append(row)
        quarantined.append(quarantine)
    pair = _json(output / 'tracebench_v3/TRACE_RESULTS.json', files, counters)
    _require(pair['complete_traces'] == pair['planned_traces'] == 2 and pair['results'] == rows and
             pair['pair_success'] is True and pair['scientific_release'] is False,
             'both traces must complete and meet target; first trace alone never passes')
    trees = [root] if root == output or root in output.parents else ([output] if output in root.parents else [root, output])
    inventories = {str(item): _tree_hashes(item, files, counters, resources['admitted_bytes']) for item in trees}
    fresh = _fresh_aggregate(spec, counters)
    _require(sum(item['physical_bytes'] for item in inventories.values()) <= fresh['retained_bytes'] + fresh['reserved_bytes'] and
             time.time() < resources['deadline_epoch'], 'evidence audit exceeded reservation')
    return dict(schema=SCHEMA, accepted=True, kind='engineering', attempt_claim_sha256=claim_hash,
        plan_sha256=spec['plan_sha256'], evidence_files=files, validated_trial_roots=[],
        quarantined_roots=quarantined, expected_quarantined_fixture_trials=sorted(trials),
        resource_summary=dict(resources, retained_tree_inventories=inventories,
                              final_fresh_aggregate=fresh, audit_read_hash_counters=counters),
        mock_process_fixture=False, scientific_acceptance=False, child_success_alone_never_sufficient=True,
        scope='exact two32call engineering traces with fresh typedbyte audit; zero scientific result release',
        ephemeral_counter_scope='source-bound child counters; not independent OS syscall or elapsed-time reconstruction')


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
    raise EvidenceRejected('Scientific acceptance is unimplemented and unadmitted: ' +
                           '; '.join(SCIENTIFIC_UNIMPLEMENTED_OBLIGATIONS))
