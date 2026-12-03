"""Scalar I/O bounds and cooperating-writer aggregate admission. No NumPy import.

Counter state is private launcher instrumentation, not a journal integrity
cache. Journal guards still freshly validate bytes. An incomplete write keeps
its entire reservation charged; this never assumes a failed write cost zero.
"""
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import stat
import tempfile

MIB = 1024 ** 2
NEW_SECONDS = 75.0
NEW_BYTES = 16 * MIB
PRIOR_E03_SECONDS = 577.320322292071
PRIOR_E04_SECONDS = 82.65840783398016
COUNTER_ALLOWANCE = 8192
COUNTER_FILENAME = '.aggregate_counter.json'
COUNTER_LOCK = '.aggregate_counter.lock'
COUNTER_SCHEMA = 'R04-E05-TRACE01-aggregate-v1'
COUNTER_METADATA_MAX = 4096
ORDINARY_WRITE_MAX = 256 * 1024
PROTECTED_BYTES = 2 * MIB
# The namespace and cumulative reservation caps are source-bound. Callers cannot
# mark an arbitrary write protected, and nested mock certificates never match.
REAL_ATTEMPT_RELATIVE = 'check_runs/R04_E05_TRACE01'
PROTECTED_SLOTS = (
    ('cert', REAL_ATTEMPT_RELATIVE + '/certificate.json', 1048576),
    ('pre_resource', REAL_ATTEMPT_RELATIVE + '/resource_receipt_before_certification.json', 65536),
    ('parent_outcome', REAL_ATTEMPT_RELATIVE + '/parent_outcome.json', 65536),
    ('deadline_breach', REAL_ATTEMPT_RELATIVE + '/deadline_breach.json', 8192),
    ('actual_exit', REAL_ATTEMPT_RELATIVE + '/exit.json', 4096),
    ('child_report', REAL_ATTEMPT_RELATIVE + '/child_report.json', 131072),
    ('test_result', REAL_ATTEMPT_RELATIVE + '/test_result.json', 65536),
    ('assertions', REAL_ATTEMPT_RELATIVE + '/outcome_fixture_assertions.json', 131072),
    ('out_claim', 'outside_launch/claim.json', 16384),
    ('out_events', 'outside_launch/events.jsonl', 16384),
    ('out_console', 'outside_launch/parent_console.log', 65536),
    ('out_outcome', 'outside_launch/outcome.json', 16384),
    ('out_failure', 'outside_launch/failure.slot', 16384),
)
TRACE_LENGTHS = (32,)
TRACE_MODES = ('unchanged', 'all_new')


class AggregateQuotaExceeded(RuntimeError):
    pass


def _note_secondary(primary, secondary, operation):
    """Keep the original traceback when closing an FD also fails."""
    if hasattr(primary, 'add_note'):
        primary.add_note(operation + ': ' + type(secondary).__name__ + ': ' + str(secondary))


def _close_preserving(fd, primary=None):
    try:
        os.close(fd)
    except BaseException as exc:
        if primary is None:
            raise
        _note_secondary(primary, exc, 'secondary descriptor close failure')


def fsync_directory(path):
    """Sync one containing directory; success includes descriptor close.

    This is cooperative local filesystem durability, not an availability or
    exactly-once acknowledgement guarantee. Any raised error is unresolved.
    """
    path = Path(path).absolute()
    if path.is_symlink():
        raise AggregateQuotaExceeded('directory synchronization through symlink')
    fd = os.open(path, os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0) |
                 getattr(os, 'O_NOFOLLOW', 0))
    primary = None
    try:
        if not stat.S_ISDIR(os.fstat(fd).st_mode):
            raise AggregateQuotaExceeded('directory synchronization requires a directory')
        os.fsync(fd)
    except BaseException as exc:
        primary = exc
        raise
    finally:
        _close_preserving(fd, primary)


def durable_makedirs(path):
    """Create a directory chain and sync every new directory and its parent.

    The supervisor uses this for attempt/source directories before child start.
    Existing requested directories and their parents are synced as well. No
    cleanup/resume is attempted if creation or synchronization fails.
    """
    path = Path(path).absolute()
    if '..' in path.parts:
        raise AggregateQuotaExceeded('noncanonical directory path')
    chain = list(reversed((path, *path.parents)))
    for directory in chain:
        if directory.is_symlink():
            raise AggregateQuotaExceeded('directory ancestor symlink')
        if directory.exists():
            if not directory.is_dir():
                raise AggregateQuotaExceeded('directory ancestor is not a directory')
            continue
        directory.mkdir()
        fsync_directory(directory)
        fsync_directory(directory.parent)
    fsync_directory(path)
    if path.parent != path:
        fsync_directory(path.parent)
    return path


def _durable_replace(path, payload):
    """Retain a failed temporary; never hide a primary write/fsync error."""
    path = Path(path)
    durable_makedirs(path.parent)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix='.' + path.name + '.')
    primary = None
    try:
        view = memoryview(payload)
        while view:
            written = os.write(fd, view)
            if written <= 0:
                raise OSError('short atomic write; reservation retained')
            view = view[written:]
        os.fsync(fd)
    except BaseException as exc:
        primary = exc
        raise
    finally:
        _close_preserving(fd, primary)
    os.replace(temporary, path)
    fsync_directory(path.parent)


def _integer(x, name):
    if isinstance(x, bool) or not isinstance(x, int) or x < 0:
        raise ValueError(name + ' must be a nonnegative integer')
    return x


def inventory(root, *, exclude_counter=True):
    """One fresh physical size inventory; no recursive source filtering bug."""
    root = Path(root).resolve()
    total = files = scans = stats = links = 0
    stack = [root]
    while stack:
        path = stack.pop()
        scans += 1
        with os.scandir(path) as entries:
            for entry in entries:
                if entry.is_symlink():
                    # Preserve corruption fixtures without following their targets.
                    # Writes still reject symlink paths in _key.
                    total += entry.stat(follow_symlinks=False).st_size
                    stats += 1
                    files += 1
                    links += 1
                    continue
                if entry.is_dir(follow_symlinks=False):
                    stack.append(Path(entry.path))
                elif entry.is_file(follow_symlinks=False):
                    if exclude_counter and path == root and entry.name in (COUNTER_FILENAME, COUNTER_LOCK):
                        continue
                    total += entry.stat(follow_symlinks=False).st_size
                    stats += 1
                    files += 1
                else:
                    raise AggregateQuotaExceeded('nonregular aggregate artifact')
    return dict(bytes=total, files=files, symlinks_not_followed=links, directory_scans=scans, file_stats=stats)


class AggregateBudget:
    """Exact reservations for cooperative append/atomic writes across roots.

    before_write reserves complete additional peak allocation. after_write
    releases that reservation and applies the actual retained-size delta. The
    latter may be negative on atomic replacement. Calls pair by canonical path
    within one writer instance; distinct processes synchronize a small counter.
    Source/receipt/console writes and Journal writes use the same root/counter.
    All writes must cooperate; size-neutral corruption fixtures need no debit.
    A persistent two-MiB closure hold is included in every admission check.
    Exact protected paths transfer their complete peak reservation out of that
    hold atomically with the ordinary reservation. Slot debits never refund,
    even after settlement, failure, deletion or a fresh Budget construction.
    """
    def __init__(self, root, limit=NEW_BYTES):
        self.root = Path(root).resolve()
        self.limit = _integer(limit, 'limit')
        if self.limit != NEW_BYTES:
            raise ValueError('TRACE01 diagnostic aggregate limit is fixed at 16 MiB')
        self.path = self.root / COUNTER_FILENAME
        self.lock = self.root / COUNTER_LOCK
        self._pending = {}
        self._uncertain = None
        durable_makedirs(self.root)
        with self._locked():
            self._reject_counter_temporaries()
            if not self.path.exists():
                observed = inventory(self.root)
                initial = dict(schema=COUNTER_SCHEMA, limit=self.limit,
                    retained=observed['bytes'], reserved=0,
                    peak=observed['bytes'] + COUNTER_ALLOWANCE,
                    reserve_calls=0, commit_calls=0, admitted_write_bytes=0,
                    initial_inventory=observed, protected_initial_bytes=PROTECTED_BYTES,
                    remaining_protection=PROTECTED_BYTES,
                    protected_debits={slot: 0 for slot, _, _ in PROTECTED_SLOTS})
                self._check(initial)
                self._save(initial)
            current = self._load()
            if current['limit'] != self.limit:
                raise AggregateQuotaExceeded('aggregate limit identity mismatch')
            self._check(current)

    @classmethod
    def from_environment(cls):
        root = os.environ.get('ADAPTER_AGGREGATE_ROOT')
        return cls(root) if root else None

    @contextmanager
    def _locked(self):
        if self._uncertain is not None:
            raise AggregateQuotaExceeded('aggregate publication unresolved; external audit required')
        if self.lock.is_symlink() or self.path.is_symlink():
            raise AggregateQuotaExceeded('aggregate counter symlink')
        fd = os.open(self.lock, os.O_CREAT | os.O_RDWR | getattr(os, 'O_NOFOLLOW', 0), 0o600)
        primary = None
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            os.fsync(fd)
            fsync_directory(self.root)
            yield
        except BaseException as exc:
            primary = exc
            self._uncertain = type(exc).__name__ + ': ' + str(exc)
            raise
        finally:
            try:
                _close_preserving(fd, primary)
            except BaseException as exc:
                self._uncertain = type(exc).__name__ + ': ' + str(exc)
                raise

    def _reject_counter_temporaries(self):
        # _durable_replace holds the same flock until replace/directory sync
        # finishes. A visible counter temporary under this lock is therefore
        # unresolved prior publication, even for a newly constructed Budget.
        # Its old+one-temp bytes use the sole 8192-byte counter allowance.
        prefix = '.' + COUNTER_FILENAME + '.'
        with os.scandir(self.root) as entries:
            if any(entry.name.startswith(prefix) for entry in entries):
                raise AggregateQuotaExceeded('retained counter temporary; external audit required')

    def _load(self):
        self._reject_counter_temporaries()
        data = self.path.read_bytes()
        if len(data) > COUNTER_METADATA_MAX:
            raise AggregateQuotaExceeded('counter metadata quota')
        value = json.loads(data)
        keys = {'schema', 'limit', 'retained', 'reserved', 'peak', 'reserve_calls',
                'commit_calls', 'admitted_write_bytes', 'initial_inventory',
                'protected_initial_bytes', 'remaining_protection', 'protected_debits'}
        if not isinstance(value, dict) or set(value) != keys:
            raise AggregateQuotaExceeded('counter field identity')
        for key in ('limit', 'retained', 'reserved', 'peak', 'reserve_calls',
                    'commit_calls', 'admitted_write_bytes', 'protected_initial_bytes',
                    'remaining_protection'):
            _integer(value[key], key)
        if value['schema'] != COUNTER_SCHEMA or value['limit'] != self.limit:
            raise AggregateQuotaExceeded('counter schema/limit identity')
        initial = value['initial_inventory']
        if not isinstance(initial, dict) or set(initial) != {
                'bytes', 'files', 'symlinks_not_followed', 'directory_scans', 'file_stats'}:
            raise AggregateQuotaExceeded('counter initial inventory identity')
        for key, item in initial.items():
            _integer(item, 'initial_inventory.' + key)
        debits = value['protected_debits']
        if not isinstance(debits, dict) or set(debits) != {s for s, _, _ in PROTECTED_SLOTS}:
            raise AggregateQuotaExceeded('protected slot identity')
        for slot, _, cap in PROTECTED_SLOTS:
            if _integer(debits[slot], slot) > cap:
                raise AggregateQuotaExceeded('protected slot debit exceeds fixed cap')
        if (value['protected_initial_bytes'] != PROTECTED_BYTES or
                sum(debits.values()) + value['remaining_protection'] != PROTECTED_BYTES):
            raise AggregateQuotaExceeded('protected capacity conservation failure')
        self._check(value)
        return value

    def _save(self, value):
        payload = json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
        if len(payload) > COUNTER_METADATA_MAX:
            raise AggregateQuotaExceeded('counter metadata quota')
        # Old and new metadata together fit the fixed reserved allowance.
        _durable_replace(self.path, payload)

    def _check(self, value):
        occupied = (value['retained'] + value['reserved'] + COUNTER_ALLOWANCE +
                    value['remaining_protection'])
        if occupied > self.limit:
            raise AggregateQuotaExceeded(
                'aggregate retained + reserved + counter + protected capacity exceeds ceiling')

    def _protected_slot(self, key):
        relative = Path(key).relative_to(self.root).as_posix()
        for slot, fixed_path, cap in PROTECTED_SLOTS:
            if relative == fixed_path:
                return slot, cap
        return None

    def _key(self, path):
        path = Path(path).absolute()
        if '..' in path.parts or path == self.root or self.root not in path.parents:
            raise AggregateQuotaExceeded('write outside aggregate root')
        for parent in (path, *path.parents):
            if parent == self.root:
                break
            if parent.is_symlink():
                raise AggregateQuotaExceeded('aggregate path symlink')
        return str(path)

    def before_write(self, path, additional_bytes):
        key = self._key(path)
        extra = _integer(additional_bytes, 'additional_bytes')
        if key in self._pending:
            raise AggregateQuotaExceeded('same writer has unresolved path reservation')
        # Retain local evidence even if counter replacement/dir-sync is ambiguous.
        # A fresh Budget is not a recovery authority; the outer attempt remains
        # single-use and conservatively charged under the coordinator policy.
        self._pending[key] = extra
        with self._locked():
            value = self._load()
            protected = self._protected_slot(key)
            if protected is not None:
                slot, cap = protected
                if slot not in ('out_events', 'out_console'):
                    if value['protected_debits'][slot] != 0 or extra == 0:
                        raise AggregateQuotaExceeded('protected publication is single-use')
                if slot == 'out_failure' and extra != cap:
                    raise AggregateQuotaExceeded('outside failure slot must be preallocated at exactly 16 KiB')
                if value['protected_debits'][slot] + extra > cap:
                    raise AggregateQuotaExceeded('protected slot cumulative reservation cap')
                if extra > value['remaining_protection']:
                    raise AggregateQuotaExceeded('protected capacity exhausted')
                # One persisted transaction transfers protection to reservation.
                # No release-before-reserve gap and no later refund are allowed.
                value['protected_debits'][slot] += extra
                value['remaining_protection'] -= extra
            elif extra > ORDINARY_WRITE_MAX:
                raise AggregateQuotaExceeded('ordinary write exceeds finite 256 KiB reservation bound')
            value['reserved'] += extra
            value['reserve_calls'] += 1
            value['admitted_write_bytes'] += extra
            value['peak'] = max(value['peak'], value['retained'] + value['reserved'] + COUNTER_ALLOWANCE)
            self._check(value)
            self._save(value)

    def after_write(self, path, actual_delta_bytes):
        key = self._key(path)
        if isinstance(actual_delta_bytes, bool) or not isinstance(actual_delta_bytes, int):
            raise ValueError('actual_delta_bytes must be an integer')
        extra = self._pending[key]
        if actual_delta_bytes > extra:
            raise AggregateQuotaExceeded('actual delta exceeds prior reservation')
        with self._locked():
            value = self._load()
            value['reserved'] -= extra
            value['retained'] += actual_delta_bytes
            value['commit_calls'] += 1
            if value['reserved'] < 0 or value['retained'] < 0:
                raise AggregateQuotaExceeded('invalid reservation settlement')
            self._check(value)
            self._save(value)
        del self._pending[key]

    def write_bytes(self, path, payload):
        path = Path(path)
        if not isinstance(payload, bytes):
            raise TypeError('payload must be bytes')
        self._key(path)
        old = path.stat().st_size if path.exists() else 0
        self.before_write(path, len(payload))
        try:
            _durable_replace(path, payload)
            self.after_write(path, len(payload) - old)
        except BaseException as exc:
            self._uncertain = type(exc).__name__ + ': ' + str(exc)
            raise

    def append_bytes(self, path, payload):
        path = Path(path)
        if not isinstance(payload, bytes):
            raise TypeError('payload must be bytes')
        self.before_write(path, len(payload))
        try:
            durable_makedirs(path.parent)
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND |
                         getattr(os, 'O_NOFOLLOW', 0), 0o600)
            primary = None
            try:
                view = memoryview(payload)
                while view:
                    written = os.write(fd, view)
                    if written <= 0:
                        raise OSError('short aggregate append; reservation retained')
                    view = view[written:]
                os.fsync(fd)
            except BaseException as exc:
                primary = exc
                raise
            finally:
                _close_preserving(fd, primary)
            fsync_directory(path.parent)
            self.after_write(path, len(payload))
        except BaseException as exc:
            self._uncertain = type(exc).__name__ + ': ' + str(exc)
            raise

    def write_json(self, path, value):
        self.write_bytes(path, json.dumps(value, indent=2, sort_keys=True, allow_nan=False).encode())

    def snapshot(self):
        with self._locked():
            return self._load()

    def reconcile(self):
        """Report physical versus conservative accounting; never erase reserve."""
        with self._locked():
            value = self._load()
            observed = inventory(self.root)
            if observed['bytes'] > value['retained'] + value['reserved']:
                raise AggregateQuotaExceeded('unaccounted artifact growth')
            if observed['bytes'] + COUNTER_ALLOWANCE > self.limit:
                raise AggregateQuotaExceeded('physical aggregate ceiling exceeded')
            self._check(value)
            return dict(counter=value, physical=observed,
                        outstanding_reservations_are_conservative=True,
                        protected_debits_are_cumulative_and_never_refunded=True)


def full_state_bytes(d=36, h=48, c=6):
    """18 arrays: four p/m/v/age blocks plus IDs/birth; two scalar ints."""
    p = (d + c + 1) * h + c
    return 32 * p + 16 * h + 16


def trace_object_model(length, mode, arrays=18):
    """Unique versions including the initial state, before/after aliases dedup."""
    if length not in TRACE_LENGTHS or mode not in TRACE_MODES:
        raise ValueError('trace is outside predeclared diagnostic design')
    changed = {'unchanged': 0, 'one_array': 1, 'all_new': arrays}[mode]
    unique = arrays + length * changed
    # The first Journal.call enters an empty pool. Its before snapshot then
    # stores the initial arrays. Later entries freshly visit every prefix.
    object_hash_visits = arrays * (length - 1) + changed * length * (length - 1) // 2
    return dict(length=length, mode=mode, initial_objects=arrays,
                new_objects_per_call=changed, unique_objects=unique,
                entry_guard_object_hash_visits=object_hash_visits,
                old_array_appearances_per_call=3 * arrays,
                old_retained_array_appearances=3 * arrays * length,
                old_two_full_guard_historical_array_visits=3 * arrays * length * length)


def future_call_envelope():
    """Complete single-root count; external certification is separate I/O."""
    fits = 4 * (772 + 322 + 268)
    utilities = 8 * 108
    subtotal = fits + utilities
    total = subtotal + 1  # journal.call(cohort/fitting_complete, 0, ...)
    return dict(screened_per_fit=772, candidate_per_fit=322, scratch_per_fit=268,
                utility_per_model=108, fit_calls=fits, utility_calls=utilities,
                fit_utility_subtotal_calls=subtotal, cohort_terminal_calls=1,
                total_calls=total, reserved_records=6400,
                stage_control_record_slack=6400 - total,
                external_certificate_in_numerical_proxy=False)


def future_storage_envelope():
    """Loose ceilings, never a claim that default quotas admit a whole cohort.

    Generic metadata uses each enforced 512-KiB record maximum. The all-new
    sensitivity instead allows16 full-state appearances plus8 bounded output
    arrays per call. Actual lineage deduplicates many appearances; no savings
    are assumed here. 1024 bytes/object bounds two canonical main-shape
    admission records, including10-digit offsets and7-digit sequence IDs.
    """
    calls = 6400
    record = 512 * 1024
    success_metadata = calls * 4 * record  # before,output,intent,receipt
    shared_and_failure = (32 * 2 * record + 3 * 8 * MIB + 8 * MIB +
                          2 * record + 2 * record + 8 * MIB)
    # stages, registry/stage_registry/completion, largest atomic temporary,
    # failure/partial, cohort/plan, and8MiB bounded packaging/control reserve.
    objects_per_call = 16 * 18 + 8
    objects = calls * objects_per_call
    raw_per_call = 16 * (full_state_bytes() - 16) + 8 * 3102 * 8
    raw = calls * raw_per_call
    admission = objects * 1024
    return dict(call_envelope=future_call_envelope(),
        enforced_generic_success_metadata_bytes=success_metadata,
        shared_temporary_failure_packaging_bytes=shared_and_failure,
        default_pool_pack_and_log_ceiling_bytes=112 * MIB,
        generic_default_format_ceiling_bytes=success_metadata + shared_and_failure + 112 * MIB,
        generic_ceiling_is_not_completion_admission=True,
        all_new_conditional_unique_objects=objects,
        all_new_conditional_raw_pool_bytes=raw,
        all_new_conditional_admission_bytes=admission,
        all_new_conditional_total_bytes=success_metadata + shared_and_failure + raw + admission,
        default_objects=8192, default_pack_bytes=96 * MIB,
        default_log_bytes=16 * MIB, default_guard_references=1048576,
        requires_tighter_lineage_bound_or_separate_resource_decision=True,
        future_resource_grant=False)


def main_shape_admission_pair_bytes():
    """Canonical maximum-field-width model; not a valid tensor to deserialize."""
    bounds = future_storage_envelope()
    seq = bounds['all_new_conditional_unique_objects']
    marker = 'f' * 64
    header = dict(dtype='<f8', nbytes=8 * 3102, order='C', shape=[3102, 3102])
    opened = dict(version=2, event='open', seq=seq, id=marker,
                  offset=bounds['all_new_conditional_raw_pool_bytes'],
                  header=header, previous_record_sha256=marker)
    closed = dict(version=2, event='close', seq=seq, id=marker,
                  open_record_sha256=marker, previous_record_sha256=marker)
    return sum(len(json.dumps(x, sort_keys=True, separators=(',', ':')).encode()) + 1
               for x in (opened, closed))
