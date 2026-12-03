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
PLAN_SCHEMA = 'R04-E05-CACHE01-engineering-plan-v1'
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
    _require(spec.get('case_matrix_sha256') == plan.get('case_matrix_sha256'),
             'spec matrix differs from frozen plan')
    return root, spec, report, claim_hash


def _protected_remainder(counter):
    caps = dict(cert=1048576, pre_resource=65536, parent_outcome=65536,
        deadline_breach=8192, actual_exit=4096, child_report=131072,
        test_result=65536, assertions=131072, out_claim=16384,
        out_events=16384, out_console=65536, out_outcome=16384, out_failure=16384)
    debits = counter.get('protected_debits')
    _require(counter.get('schema') == 'R04-E05-CACHE01-aggregate-v1' and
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
    _require(receipt.get('schema') == 'R04-E05-CACHE01-resource-v1' and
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
             receipt.get('outside_seconds') == limits.get('outside_seconds') == 60.0 and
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
    _require(counter.get('schema') == 'R04-E05-CACHE01-aggregate-v1' and counter.get('limit') == ceiling,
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


# This is a finite evidence adapter for the frozen matrix, not a second
# Journal implementation. It never imports runtime modules or decodes arrays.
def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False).encode('utf-8')


def _journal_json(value):
    # durability._json escapes non-ASCII; attempts/pool canonical JSON does not.
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=True, allow_nan=False).encode('utf-8')


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _names(path):
    _require(path.is_dir() and not path.is_symlink(), 'missing or linked fixture directory')
    return {entry.name for entry in path.iterdir()}


def _pool_bytes(directory, expected_limits, closed, opened, files, counters):
    """Recompute typed object IDs over opaque bytes, including an open span."""
    _require(_names(directory) == {'FORMAT.json', 'admissions.jsonl', 'objects.pack'},
             'unexpected direct pool artifact')
    fmt_raw = _fresh(directory / 'FORMAT.json', files, counters, 16384)
    fmt = json.loads(fmt_raw, object_pairs_hook=_pairs, parse_constant=_constant)
    _require(fmt == dict(version=2, directory=str(directory), limits=expected_limits,
                        domain='R04-E04-TYPED-ARRAY-v2-NUL'), 'pool format identity differs')
    _require(fmt_raw == _canonical(fmt), 'pool format not canonical')
    log = _fresh(directory / 'admissions.jsonl', files, counters, 65536)
    pack = _fresh(directory / 'objects.pack', files, counters, 4096)
    lines = log.splitlines(keepends=True)
    _require(len(lines) == 2 * closed + opened and len(pack) == 16 * (closed + opened),
             'pool admission/span count differs from finite fixture')
    chain = _sha(fmt_raw)
    identifiers = []
    entries = {}
    for index in range(closed + opened):
        line = lines[2 * index]
        _require(line.endswith(b'\n'), 'torn fixture admission')
        record = json.loads(line, object_pairs_hook=_pairs, parse_constant=_constant)
        _require(_canonical(record) + b'\n' == line, 'noncanonical fixture admission')
        header = {'dtype': '<f8', 'shape': [2], 'nbytes': 16, 'order': 'C'}
        raw = pack[index * 16:(index + 1) * 16]
        expected_payload = bytes.fromhex('0000000000000000000000000000f03f' if index == 0
                                         else '00000000000008400000000000001040')
        _require(raw == expected_payload, 'unexpected opaque two-element fixture payload')
        encoded = _canonical(header)
        identifier = _sha(b'R04-E04-TYPED-ARRAY-v2\0' + struct.pack('>Q', len(encoded)) + encoded + raw)
        _require(record == dict(version=2, event='open', seq=index + 1, id=identifier,
            offset=16 * index, header=header, previous_record_sha256=chain),
            'typed object hash/open chain differs')
        _require(identifier not in identifiers, 'duplicate fixture object ID')
        identifiers.append(identifier)
        chain = _sha(line)
        if index < closed:
            line = lines[2 * index + 1]
            record = json.loads(line, object_pairs_hook=_pairs, parse_constant=_constant)
            _require(record == dict(version=2, event='close', seq=index + 1, id=identifier,
                open_record_sha256=chain, previous_record_sha256=chain) and
                _canonical(record) + b'\n' == line, 'closed admission differs')
            chain = _sha(line)
            entries[identifier] = {'id': identifier, 'dtype': '<f8', 'shape': [2], 'nbytes': 16}
    return entries


def _refs(envelope):
    """Only the finite array/container metadata vocabulary used by this matrix."""
    _require(type(envelope) is dict and set(envelope) == {'version', 'tree'} and
             type(envelope['version']) is int and envelope['version'] == 2, 'wrong fixture envelope')
    refs = []
    def walk(node, depth=0):
        _require(depth <= 16 and type(node) is dict, 'fixture metadata depth/type')
        kind = node.get('t')
        if kind == 'array':
            _require(set(node) == {'t', 'ref'}, 'array fixture fields differ')
            ref = node['ref']
            _require(type(ref) is dict and set(ref) == {'id', 'dtype', 'shape', 'nbytes'} and
                     type(ref['id']) is str and len(ref['id']) == 64 and
                     all(c in '0123456789abcdef' for c in ref['id']) and
                     ref['dtype'] == '<f8' and ref['shape'] == [2] and ref['nbytes'] == 16,
                     'retained summary reference is not the finite fixture type')
            refs.append(ref)
        else:
            _require(kind in ('dict', 'list', 'tuple') and set(node) == {'t', 'v'} and
                     type(node['v']) is list, 'unexpected fixture metadata kind')
            if kind == 'dict':
                _require(node['v'] == sorted(node['v'], key=lambda p: p[0]), 'unsorted metadata keys')
                for key, child in node['v']:
                    _require(type(key) is str, 'non-string fixture key')
                    walk(child, depth + 1)
            else:
                for child in node['v']:
                    walk(child, depth + 1)
    walk(envelope['tree'])
    return refs


def _warm_evidence(saved, fixture):
    events, envelopes = saved['warm_observations'], saved['envelopes']
    _require(len(events) == fixture['warm_observations'], 'warm observation count differs')
    previous = None
    for event in events:
        digest = event['digest']
        raw = _canonical(envelopes[digest])
        _require(_sha(raw) == digest and len(raw) == event['length'] and
                 event['same_summary_object'] is True, 'warm metadata digest/identity assertion differs')
        _refs(envelopes[digest])
        before, first, second = event['before'], event['first'], event['second']
        _require(set(before) == set(first) == set(second), 'cache counter keys differ')
        for phase in (before, first, second):
            for value in phase.values():
                _integer(value, 'cache counter')
        if previous is not None:
            _require(before == previous, 'unrecorded cache counter transition')
        _require(first['snapshot_metadata_hash_bytes'] - before['snapshot_metadata_hash_bytes'] == len(raw) and
                 second['snapshot_metadata_hash_bytes'] - first['snapshot_metadata_hash_bytes'] == len(raw) and
                 second['metadata_cache_hits'] == first['metadata_cache_hits'] + 1,
                 'warm summary did not freshly hash and hit')
        for key in ('metadata_cache_parses', 'snapshot_schema_walks', 'metadata_cache_evictions',
                    'metadata_cache_entries', 'metadata_cache_ref_slots'):
            _require(second[key] == first[key], 'warm hit changed parsed schema/cache occupancy')
        previous = second
    _require(set(envelopes) == {e['digest'] for e in events}, 'orphan/missing envelope evidence')
    _require(all(saved['pool_io'][key] == value for key, value in previous.items()),
             'terminal counters differ from retained warm history')
    if fixture['method'] == 'test_lru_eviction_due_to_cumulative_reference_slots':
        _require([e['first']['metadata_cache_parses'] for e in events] == [1, 2, 3, 3, 4] and
                 [e['first']['metadata_cache_evictions'] for e in events] == [0, 0, 1, 1, 2] and
                 [e['first']['metadata_cache_ref_slots'] for e in events] == [2, 3, 3, 3, 3] and
                 [e['first']['metadata_cache_entries'] for e in events] == [1, 2, 2, 2, 2] and
                 [len(_refs(envelopes[e['digest']])) for e in events] == [2, 1, 2, 1, 2],
                 'LRU slot-pressure history differs')
    return events, envelopes


def _pool_evidence(output, fixture, saved, files, counters):
    directory = _path(output, fixture['root'])
    _require(saved['pool_limits'] == fixture['expected_pool_limits'], 'pool limits differ from frozen plan')
    entries = _pool_bytes(directory, saved['pool_limits'], fixture['closed_objects'],
                          fixture['open_objects'], files, counters)
    events, envelopes = _warm_evidence(saved, fixture)
    method = fixture['method']
    refs = [_refs(envelopes[event['digest']]) for event in events]
    initial = refs[0][0]
    _require(initial == entries.get(initial['id']), 'initial typed reference differs from fresh object')
    if 'dangling' in method:
        changed = dict(initial, id=('0' if initial['id'][0] != '0' else '1') + initial['id'][1:])
        _require(refs[-1] == [changed] and changed['id'] not in entries, 'dangling fixture was not absent')
    elif 'new_orphan' in method:
        _require(len(entries) == 2 and {r['id'] for r in refs[-1]} < set(entries),
                 'new admitted object was not orphaned by old summary')
    elif 'reference_quota' in method:
        _require(saved['pool_limits']['max_guard_references'] == 2 and
                 refs[-1] == [initial] * 3, 'guard quota fixture lost logical duplicate occurrences')
    elif 'outstanding_admission' in method:
        _require(fixture['open_objects'] == 1 and refs[-1] == [initial], 'open admission fixture differs')
    else:
        _require(all(ref == entries.get(ref['id']) for group in refs for ref in group),
                 'known good cached references differ from freshly hashed pool')
    return str(directory)


def _stage_evidence(output, attempt, fixture, saved_row, trial, claim_hash, files, counters):
    directory = _path(output, fixture['root'])
    name, member = fixture['trial_name'], fixture['member']
    error = fixture['expected_error']
    _require(trial.get('fixture') is True and trial.get('root') == str(directory) and
             trial.get('poisoned') is True and trial.get('failure') ==
             {'type': error['error_class'], 'message': error['error']}, 'stage primary poison provenance differs')
    _require(saved_row['root'] == str(directory) and saved_row['trial_name'] == name and
             saved_row['first_operation'] == 'same_live_journal.guard' and
             saved_row['callback_invocations'] == 0 and saved_row['poisoned'] is True and
             saved_row['same_size_mtime'] is True, 'stage rejection was not a live fresh-byte check')
    positive = saved_row['positive_guard']
    _require(positive['after']['metadata_cache_hits'] > positive['before']['metadata_cache_hits'] and
             positive['after']['metadata_cache_parses'] == positive['before']['metadata_cache_parses'],
             'stage intact warm-guard positive control differs')
    slug = _sha(name.encode())[:24]
    record_dir = attempt / 'trials' / slug
    binding = _json(record_dir / 'journal.json', files, counters)
    poison = _json(record_dir / 'poison.json', files, counters)
    _require(binding['trial_name'] == name and binding['claim_sha256'] == claim_hash and
             binding['identity_sha256'] == trial['identity_sha256'] == _sha(_canonical(binding['identity'])) and
             poison == dict(claim_sha256=claim_hash, trial_name=name, failure=trial['failure']),
             'durable ownership/first poison differs')
    identity = binding['identity']
    sources = {str(_path(output, key)): digest for key, digest in fixture['sources'].items()}
    _require(identity['root'] == str(directory) and identity['sources'] == sources and
             identity['config'] == fixture['config'], 'stage sources/config differ')
    for path, digest in sources.items():
        _require(_sha(_fresh(path, files, counters)) == digest, 'stage source changed')
    limits = identity['limits_identity']
    expected_kwargs = fixture['journal_kwargs']
    _require(limits['root'] == str(directory) and limits['sources'] == sources and
             limits['config'] == fixture['config'] and
             all(limits[key] == expected_kwargs[key] for key in ('cap', 'storage_limit', 'deadline_seconds')) and
             limits['control_dir'] == str(_path(output, expected_kwargs['control_dir'])),
             'stage constructor configuration differs from frozen plan')
    cohort_raw = _fresh(directory / 'cohort.json', files, counters)
    cohort = json.loads(cohort_raw, object_pairs_hook=_pairs)
    _require(cohort['identity'] == identity['limits_identity'], 'cohort differs from outer bound identity')
    stage_name = '00000001_' + _sha(b'warm')[:16]
    target_relative = member if member == 'stage_registry.json' else 'stages/' + stage_name + '/' + member
    _require(saved_row['mutation_path'] == target_relative, 'stage mutation path differs')
    target = _path(directory, target_relative)
    original_path = directory.parent / ('retained_original_' + member)
    _require(saved_row['retained_original'] == str(original_path), 'original byte path differs')
    original = _fresh(original_path, files, counters)
    changed = _fresh(target, files, counters)
    _require(original.replace(b'"warm"', b'"warn"', 1) == changed and original != changed and
             len(original) == len(changed) == saved_row['original_size'] and
             target.stat().st_mtime_ns == saved_row['original_mtime_ns'] and
             _sha(original) == saved_row['original_sha256'] and _sha(changed) == saved_row['mutated_sha256'],
             'not the exact retained same-stat stage byte mutation')
    # Reconstruct the original three small metadata records in memory only.
    # No write, Journal construction, array load, or repair occurs.
    def prior(relative):
        raw = original if relative == target_relative else _fresh(_path(directory, relative), files, counters)
        return json.loads(raw, object_pairs_hook=_pairs), raw
    stage_intent, _ = prior('stages/' + stage_name + '/intent.json')
    stage_receipt, receipt_raw = prior('stages/' + stage_name + '/receipt.json')
    registry, _ = prior('stage_registry.json')
    core = stage_intent['core']
    core_hash = _sha(_journal_json(core))
    _require(core['name'] == 'warm' and core['sequence'] == 1 and core['committed_before'] == 0 and
             core['first_call_sequence'] == 1 and core['cohort_sha256'] == _sha(cohort_raw) and
             core['previous_closed_stage_sha256'] == _sha(cohort_raw) and core['plan_sha256'] is None and
             core['sources_sha256'] == _sha(_journal_json(sources)) and
             core['config_sha256'] == _sha(_journal_json(fixture['config'])) and
             core['request'] == {} and core['request_sha256'] == _sha(_journal_json({})) and
             stage_intent['core_sha256'] == core_hash and stage_intent['phase'] == 'closed' and
             stage_intent['receipt_sha256'] == _sha(receipt_raw) and
             registry['entries'] == [dict(sequence=1, name='warm', core_sha256=core_hash)] and
             stage_receipt['core_sha256'] == core_hash and stage_receipt['name'] == 'warm' and
             stage_receipt['call_names'] == ['warm/terminal'] and stage_receipt['terminal_call'] == 'warm/terminal' and
             stage_receipt['actual_charge'] == 1 and
             stage_receipt['completed_before'] == 0 and stage_receipt['completed_after'] == 1,
             'retained original stage did not have the planned closed chain')
    call_name = '00000001_' + _sha(b'warm/terminal')[:16]
    _require(_names(directory / 'calls') == {call_name} and _names(directory / 'stages') == {stage_name},
             'unexpected stage/call count')
    call = directory / 'calls' / call_name
    intent = _json(call / 'intent.json', files, counters)
    receipt_raw = _fresh(call / 'receipt.json', files, counters)
    receipt = json.loads(receipt_raw, object_pairs_hook=_pairs)
    call_core = intent['core']
    _require(_names(call) == {'intent.json', 'receipt.json', 'before.json', 'output.json'} and
             intent['phase'] == 'closed' and intent['core_sha256'] == _sha(_journal_json(call_core)) and
             intent['receipt_sha256'] == _sha(receipt_raw) == stage_receipt['terminal_receipt_sha256'] and
             call_core['name'] == 'warm/terminal' and call_core['stage'] == 'warm' and
             call_core['sequence'] == 1 and call_core['committed_before'] == 0 and
             call_core['cohort_sha256'] == call_core['previous_closed_intent_sha256'] == _sha(cohort_raw) and
             call_core['sources_sha256'] == _sha(_journal_json(sources)) and
             call_core['config_sha256'] == _sha(_journal_json(fixture['config'])) and
             call_core['plan_sha256'] is None and call_core['request'] == {} and
             call_core['request_sha256'] == _sha(_journal_json({})) and
             intent['completed_lower_bound'] == 1 and receipt['name'] == 'warm/terminal' and
             receipt['sequence'] == 1 and receipt['completed_before'] == 0 and receipt['completed_after'] == 1 and
             call_core['reserved'] == receipt['actual_charge'] == 1 and
             receipt['core_sha256'] == intent['core_sha256'], 'planned terminal call differs')
    registry = _json(directory / 'registry.json', files, counters)
    _require(registry['entries'] == [dict(sequence=1, name='warm/terminal', core_sha256=intent['core_sha256'])],
             'terminal call registry differs')
    empty = {'t': 'dict', 'v': []}
    expected_snapshots = {'before': {'version': 2, 'tree': empty},
        'output': {'version': 2, 'tree': {'t': 'dict', 'v': [['state', empty],
            ['value', {'t': 'dict', 'v': [['value', {'t': 'atom', 'v': 1}]]}]]}}}
    for key, digest in [('before', call_core['before']['json']), ('output', receipt['output']['json'])]:
        raw = _fresh(call / (key + '.json'), files, counters)
        _require(_sha(raw) == digest and json.loads(raw, object_pairs_hook=_pairs) == expected_snapshots[key],
                 'terminal scalar snapshot bytes/content changed')
    _pool_bytes(directory / 'objects', cohort['identity']['snapshot_limits'], 0, 0, files, counters)
    return str(directory)


def validate_engineering_evidence(*, attempt_root, supervisor, audit_grant, plan):
    """Finite cache assertions and opaque-byte audit; grant releases zero roots."""
    files = {}
    counters = dict(fresh_read_bytes=0, fresh_hashed_bytes=0, fresh_file_reads=0)
    root, spec, report, claim_hash = _supervisor_evidence(attempt_root, supervisor, plan, files, counters)
    _require(spec['config'].get('cache_negative_matrix') == plan.get('cache_negative_matrix') ==
             'E05-CR-01-v1', 'cache matrix admission differs')
    resources = _resource_evidence(spec, files, counters, claim_hash, supervisor['process_receipt_sha256'])
    _require(resources['admitted_seconds'] == 45 and resources['admitted_bytes'] == 16777216,
             'not the finite cache reservation')
    output = Path(spec['output_root']).absolute()
    aggregate = Path(spec['aggregate_root']).absolute()
    _require(output != aggregate and aggregate in output.parents and aggregate in root.parents,
             'attempt/output outside aggregate')
    matrix_path = _path(aggregate, plan['case_matrix_path'])
    matrix = _json(matrix_path, files, counters)
    _require(files[str(matrix_path)] == plan['case_matrix_sha256'] and
             matrix['cache_negative_matrix'] == plan['cache_negative_matrix'] and
             matrix['method_count'] == 7 and matrix['case_count'] == 27, 'case matrix binding differs')
    inventory = plan['case_inventory']
    _require(len(inventory) == 7 and sum(map(len, inventory.values())) == 27 and
             plan['expected_test_ids'] == ['test_cache_negative.CacheNegativeTests.' + m for m in sorted(inventory)],
             'matrix method/case count differs')
    expected = {(r['method'], r['case']): r['expected'] for r in matrix['cases']}
    _require(len(expected) == 27 and set(expected) == {(m, c) for m, cases in inventory.items() for c in cases},
             'matrix row identities differ from plan')
    result = _json(_path(output, plan['result_path']), files, counters)
    _require(result.get('test_ids') == plan['expected_test_ids'] and result.get('tests_run') == 7 and
             result.get('errors') == 0 and result.get('failures') == 0 and result.get('skipped') == 0 and
             result.get('success') is True and result.get('engineering_assertions_only') is True and
             result.get('full_training_pipeline_executed') is False and
             report['result'].get('result_path') == plan['result_path'], 'failed/incomplete cache test result')
    saved = {}
    _require(plan['assertion_paths'] == ['cache_negative/' + m + '/ASSERTIONS.json' for m in sorted(inventory)],
             'assertion path inventory differs')
    for method, relative in zip(sorted(inventory), plan['assertion_paths']):
        document = _json(_path(output, relative), files, counters)
        _require(document.get('matrix') == 'E05-CR-01-v1' and
                 document.get('test') == 'test_cache_negative.CacheNegativeTests.' + method and
                 document.get('engineering_assertions_only') is True and document.get('scientific_use') is False and
                 [r['case'] for r in document['rows']] == inventory[method], 'assertion identities differ')
        for row in document['rows']:
            expected_row = expected[(method, row['case'])]
            _require(all(row.get(k) == v for k, v in expected_row.items()), 'asserted rejection differs from exact case')
            if 'error' in expected_row:
                _require(row.get('rejected') is True and row.get('warmed') is True, 'case did not assert warm rejection')
        saved[method] = document
    _require(len(plan['pool_fixtures']) == 6 and len(plan['fixtures']) == 3,
             'finite pool/stage fixture count differs')
    quarantined = [_pool_evidence(output, f, saved[f['method']], files, counters) for f in plan['pool_fixtures']]
    trials = {row['name']: row for row in report['trials']}
    _require(len(trials) == len(report['trials']) == 3 and
             set(trials) == {f['trial_name'] for f in plan['fixtures']}, 'stage trial inventory differs')
    for fixture in plan['fixtures']:
        row = next(r for r in saved[fixture['method']]['rows'] if r['case'] == fixture['case'])
        quarantined.append(_stage_evidence(output, root, fixture, row, trials[fixture['trial_name']],
                                           claim_hash, files, counters))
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
        scope='27 source-bound engineering assertions plus fresh finite byte audit; no result release',
        ephemeral_cache_events='retained counters and source-bound child assertions; not durable process reconstruction')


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
