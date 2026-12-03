"""Source-bound finite CACHE01 byte preflight; no learner or numerical imports.

This checks the finite engineering fixture schedule before either interpreter
launch. It is not execution permission or a time/physical-volume guarantee.
The full incremental envelope is added to live bytes at every invocation;
already-created output is deliberately not subtracted from the forecast.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import stat

from io_bounds import (AggregateQuotaExceeded, COUNTER_ALLOWANCE,
                       COUNTER_METADATA_MAX, NEW_BYTES, PROTECTED_BYTES,
                       PROTECTED_SLOTS, REAL_ATTEMPT_RELATIVE, _close_preserving)

PACKAGE_MAX = 2 * 1024 ** 2
PACKAGE_FILES_MAX = 64
SNAPSHOT_MAX = 1024 ** 2
SOURCE_MEMBERS_MAX = 40
SOURCE_FILE_MAX = 256 * 1024
ENCODED_PATH_MAX = 2048
CERTIFICATE_MAP_MAX = 440
SCHEDULE_RELATIVE = 'resource/BYTE_SCHEDULE.json'
SCHEDULE_SCHEMA = 'R04-E05-CACHE01-finite-byte-schedule-v1'
_SHA = re.compile(r'[0-9a-f]{64}\Z')
_INPUT_CONDITIONS = {
    'copied_admission_bytes_max': SOURCE_FILE_MAX,
    'counter_serialized_bytes_max': COUNTER_METADATA_MAX,
    'current_package_bytes_max': PACKAGE_MAX,
    'initial_package_files_max': PACKAGE_FILES_MAX,
    'evidence_map_entries_max': CERTIFICATE_MAP_MAX,
    'extra_diagnostic_runs': 0,
    'json_encoded_path_bytes_max': ENCODED_PATH_MAX,
    'runtime_integer_or_float_token_bytes_max': 32,
    'source_file_bytes_max': SOURCE_FILE_MAX,
    'source_files_max': SOURCE_MEMBERS_MAX,
    'source_snapshot_bytes_max': SNAPSHOT_MAX,
}


def _nat(value, name):
    if type(value) is not int or value < 0:
        raise AggregateQuotaExceeded('invalid finite byte integer: ' + name)
    return value


def _path(path, root):
    path = Path(path).absolute()
    if '..' in path.parts or path == root or root not in path.parents:
        raise AggregateQuotaExceeded('finite byte input outside aggregate root')
    for ancestor in (path, *path.parents):
        if ancestor == root:
            break
        if ancestor.is_symlink():
            raise AggregateQuotaExceeded('finite byte input symlink')
    _path_bound(path)
    return path


def _path_bound(path):
    # Both serializers occur in the frozen source. Include quotes/escapes.
    maximum = max(len(json.dumps(str(path), ensure_ascii=mode).encode('utf-8'))
                  for mode in (False, True))
    if maximum > ENCODED_PATH_MAX:
        raise AggregateQuotaExceeded('encoded absolute JSON path exceeds 2048 bytes')
    return maximum


def _read(path, root, maximum=SOURCE_FILE_MAX):
    path = _path(path, root)
    fd = os.open(path, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    primary = None
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_size > maximum:
            raise AggregateQuotaExceeded('finite byte source type/size bound')
        chunks = []
        count = 0
        while True:
            chunk = os.read(fd, min(65536, maximum + 1 - count))
            if not chunk:
                break
            chunks.append(chunk)
            count += len(chunk)
            if count > maximum:
                raise AggregateQuotaExceeded('finite byte input grew beyond bound')
        if count != st.st_size:
            raise AggregateQuotaExceeded('finite byte input changed while reading')
        return b''.join(chunks)
    except BaseException as exc:
        primary = exc
        raise
    finally:
        _close_preserving(fd, primary)


def _schedule(root):
    raw = _read(root / SCHEDULE_RELATIVE, root)
    schedule = json.loads(raw)
    if (not isinstance(schedule, dict) or schedule.get('schema') != SCHEDULE_SCHEMA or
            schedule.get('ceiling_bytes') != NEW_BYTES or
            schedule.get('input_conditions') != _INPUT_CONDITIONS):
        raise AggregateQuotaExceeded('finite byte schedule/input identity')
    rows = schedule.get('row_allocations')
    if not isinstance(rows, list) or not rows or len(rows) > 80:
        raise AggregateQuotaExceeded('finite byte schedule row bound')
    group_bytes = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get('group'), str):
            raise AggregateQuotaExceeded('finite byte allocation schema')
        expected = _nat(row['count'], 'count') * _nat(row['max_payload_bytes'], 'payload')
        if _nat(row['allocated_bytes'], 'allocation') != expected:
            raise AggregateQuotaExceeded('finite byte allocation arithmetic')
        group_bytes[row['group']] = group_bytes.get(row['group'], 0) + expected
    total = sum(group_bytes.values())
    if (schedule.get('group_bytes') != group_bytes or
            schedule.get('total_conservative_bytes') != total or
            schedule.get('remaining_bytes') != NEW_BYTES - total or total > NEW_BYTES or
            schedule.get('original_package_allocation_bytes') != PACKAGE_MAX or
            schedule.get('incremental_bound_bytes') != total - PACKAGE_MAX or
            schedule.get('protected_limit_bytes') != PROTECTED_BYTES or
            group_bytes.get('protected') != PROTECTED_BYTES or
            group_bytes.get('counter') != COUNTER_ALLOWANCE):
        raise AggregateQuotaExceeded('finite byte schedule totals/ceilings')
    expected_slots = {}
    for slot, relative, cap in PROTECTED_SLOTS:
        scope = 'outside_launch' if relative.startswith('outside_launch/') else 'real_attempt'
        mode = ('append_total' if slot in ('out_events', 'out_console') else
                'fixed_preallocation' if slot == 'out_failure' else 'one_publication')
        expected_slots[slot] = dict(scope=scope, relative_path=Path(relative).name,
                                    cap_bytes=cap, mode=mode)
    slot_sum = sum(cap for _, _, cap in PROTECTED_SLOTS)
    if (schedule.get('protected_slots') != expected_slots or
            schedule.get('protected_slot_sum_bytes') != slot_sum or
            schedule.get('protected_unassigned_bytes') != PROTECTED_BYTES - slot_sum):
        raise AggregateQuotaExceeded('finite byte protected namespace mismatch')
    return schedule, hashlib.sha256(raw).hexdigest()


def finite_preflight(root, sources, *, stage, budget):
    """Fresh checked sources + live inventory + fixed conservative forecast.

    sources is the reviewed absolute-path-to-SHA256 map. The caller must compare
    byte_schedule_sha256 to its actual coordinator lease before launch. No new
    capability or lease is created here. The protected counter is never reset.
    """
    if stage not in ('outside', 'parent', 'worker'):
        raise AggregateQuotaExceeded('unknown finite preflight stage')
    root = Path(root).absolute()
    if root.is_symlink() or root.resolve() != root or budget.root != root or budget.limit != NEW_BYTES:
        raise AggregateQuotaExceeded('finite preflight aggregate identity')
    if not isinstance(sources, dict) or not 0 < len(sources) <= SOURCE_MEMBERS_MAX:
        raise AggregateQuotaExceeded('finite source member bound')
    schedule, schedule_hash = _schedule(root)
    max_path = _path_bound(root / ('x' * 512))
    # The extra suffix bounds the fixed generated fixture/call/temp path grammar;
    # explicit snapshot/source paths are checked independently below.
    total_source = 0
    for name, digest in sources.items():
        if not isinstance(name, str) or not isinstance(digest, str) or not _SHA.fullmatch(digest):
            raise AggregateQuotaExceeded('finite source hash identity')
        path = _path(name, root)
        if str(path) != name or path.suffix not in ('.py', '.md'):
            raise AggregateQuotaExceeded('finite source path identity')
        raw = _read(path, root)
        if hashlib.sha256(raw).hexdigest() != digest:
            raise AggregateQuotaExceeded('finite source changed before launch')
        total_source += len(raw)
        max_path = max(max_path, _path_bound(path), _path_bound(
            root / REAL_ATTEMPT_RELATIVE / 'source_snapshot' / path.relative_to(root)))
    plan_raw = _read(root / 'FAULT_PLAN.json', root)
    snapshot_bytes = total_source + len(plan_raw)
    if snapshot_bytes > SNAPSHOT_MAX:
        raise AggregateQuotaExceeded('finite source snapshot exceeds 1 MiB')
    plan = json.loads(plan_raw)
    case_inventory = plan.get('case_inventory', {}) if isinstance(plan, dict) else {}
    if (not isinstance(plan, dict) or
            plan.get('schema') != 'R04-E05-CACHE01-engineering-plan-v1' or
            plan.get('task') != 'R04-E05-CACHE01' or
            plan.get('cache_negative_matrix') != 'E05-CR-01-v1' or
            len(plan.get('expected_test_ids', [])) != 7 or
            not isinstance(case_inventory, dict) or len(case_inventory) != 7 or
            any(not isinstance(cases, list) for cases in case_inventory.values()) or
            sum(len(cases) for cases in case_inventory.values()) != 27 or
            len(plan.get('pool_fixtures', [])) != 6 or len(plan.get('fixtures', [])) != 3 or
            len(plan.get('assertion_paths', [])) != 7 or
            plan.get('mock_supervisor_cases') != [] or
            not isinstance(plan.get('case_matrix_sha256'), str) or
            not _SHA.fullmatch(plan['case_matrix_sha256'])):
        raise AggregateQuotaExceeded('finite cache matrix identity/count')
    for _, relative, _ in PROTECTED_SLOTS:
        max_path = max(max_path, _path_bound(root / relative))
    reconciliation = budget.reconcile()
    counter, physical = reconciliation['counter'], reconciliation['physical']
    original_bytes = counter['initial_inventory']['bytes']
    original_files = counter['initial_inventory']['files']
    if original_bytes > PACKAGE_MAX or original_files > PACKAGE_FILES_MAX:
        raise AggregateQuotaExceeded('initial CACHE01 package exceeds 2 MiB or 64 files')
    current_bytes = physical['bytes']
    full_increment = schedule['incremental_bound_bytes']
    projected = current_bytes + full_increment
    if projected > NEW_BYTES:
        raise AggregateQuotaExceeded('live inventory plus full finite incremental bound exceeds 16 MiB')
    occupied = (counter['retained'] + counter['reserved'] + COUNTER_ALLOWANCE +
                counter['remaining_protection'])
    if occupied > NEW_BYTES:
        raise AggregateQuotaExceeded('persistent aggregate protection bound')
    report = dict(schema='R04-E05-CACHE01-finite-preflight-v1', stage=stage,
        byte_schedule_sha256=schedule_hash,
        source_members=len(sources), source_bytes=total_source,
        source_snapshot_bytes=snapshot_bytes, original_package_bytes=original_bytes,
        original_package_files=original_files, initial_package_files_max=PACKAGE_FILES_MAX,
        live_inventory_bytes=current_bytes, full_incremental_bound_bytes=full_increment,
        projected_bytes=projected, ceiling_bytes=NEW_BYTES,
        source_snapshot_max_bytes=SNAPSHOT_MAX, max_encoded_path_bytes=max_path,
        certificate_map_entries_max=CERTIFICATE_MAP_MAX,
        retained=counter['retained'], reserved=counter['reserved'],
        remaining_protection=counter['remaining_protection'],
        protected_debit_bytes=sum(counter['protected_debits'].values()),
        occupied_with_protection=occupied,
        estimate_deliberately_recounts_already_created_artifacts=True,
        execution_authorized=False, physical_volume_bound=False)
    if len(json.dumps(report, sort_keys=True, allow_nan=False).encode()) > 4096:
        raise AggregateQuotaExceeded('finite preflight report metadata bound')
    return report
